import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from base64 import b64encode

import yaml


ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = yaml.safe_load((ROOT / '.github/workflows/build.yml').read_text())


def step(job, name):
    return next(item for item in WORKFLOW['jobs'][job]['steps'] if item['name'] == name)


def shell(script, directory, **variables):
    shutil.copytree(ROOT / 'resources/scripts/ci', Path(directory) / 'resources/scripts/ci',
                    dirs_exist_ok=True)
    return subprocess.run(
        ['bash', '-e', '-o', 'pipefail', '-c', script],
        cwd=directory,
        env={**os.environ, **variables},
        capture_output=True,
        text=True,
    )


class BuildPipelineTests(unittest.TestCase):
    def test_icon_count_updates_all_dashboards(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / 'resources/scripts'
            scripts.mkdir(parents=True)
            for name in ('count_icons.py', 'shared.py'):
                shutil.copyfile(ROOT / 'resources/scripts' / name, scripts / name)
            drawable = root / 'app/src/main/res/xml/drawable.xml'
            drawable.parent.mkdir(parents=True)
            drawable.write_text('<resources>\n\t<category title="System" />\n'
                                '\t<item drawable="clock" />\n</resources>')
            dashboards = []
            for flavor in ('play', 'foss', 'nightly'):
                path = root / f'app/src/{flavor}/java/website/leifs/delta/applications/CandyBar.java'
                path.parent.mkdir(parents=True)
                path.write_text('configuration.setCustomIconsCount(0);')
                dashboards.append(path)
            subprocess.run([sys.executable, scripts / 'count_icons.py', '-w'], check=True, capture_output=True)
            for path in dashboards:
                self.assertIn('setCustomIconsCount(1)', path.read_text())

    def test_dynamic_clock_preserves_static_icon_and_installs_template(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ('app/src/main/res/xml', 'app/src/main/assets'):
                target = root / folder
                target.mkdir(parents=True)
                (target / 'appfilter.xml').write_text('<resources>\n\t<scale factor="1" />\n</resources>\n')
                (target / 'drawable.xml').write_text('<resources>\n\t<category title="Alts" />\n</resources>\n')
            drawables = root / 'app/src/main/res/drawable-nodpi'
            drawables.mkdir()
            (drawables / 'clock.png').write_bytes(b'static clock')
            (root / 'build.gradle').write_text('MinSdk = 21\n')
            scripts = root / 'resources/scripts'
            scripts.mkdir(parents=True)
            (scripts / 'process_icons.py').write_text(
                'from pathlib import Path\nimport sys\nPath("sort-args").write_text(" ".join(sys.argv[1:]))\n'
            )
            flavor_step = step('build', 'Preparing Flavor')
            self.assertEqual(flavor_step['if'], "matrix.flavor == 'fossdc'")
            action = yaml.safe_load((ROOT / flavor_step['uses'] / 'action.yml').read_text())
            prepare = next(item for item in action['runs']['steps'] if item.get('name') == 'Prepare dynamic clock resources')
            result = shell(prepare['run'], root)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((drawables / 'clock_alt_2.png').read_bytes(), b'static clock')
            self.assertFalse((drawables / 'clock.png').exists())
            self.assertEqual(ET.parse(drawables / 'clock.xml').getroot().tag, 'adaptive-icon')
            self.assertEqual((root / 'build.gradle').read_text(), 'MinSdk = 26\n')
            self.assertEqual((root / 'sort-args').read_text(), '-s')
            for folder in ('app/src/main/res/xml', 'app/src/main/assets'):
                metadata = ET.parse(root / folder / 'appfilter.xml').find('dynamic-clock')
                self.assertEqual(metadata.get('drawable'), 'clock')
                self.assertEqual(metadata.get('hourLayerIndex'), '0')
                self.assertEqual(metadata.get('minuteLayerIndex'), '1')
                self.assertEqual(metadata.get('secondLayerIndex'), '2')
                self.assertEqual(ET.parse(root / folder / 'drawable.xml').find('item').get('drawable'), 'clock_alt_2')

    def test_version_step_exports_metadata_between_jobs(self):
        for mode in ('foss', 'fossdc', 'nightly', 'release'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                scripts = root / 'resources/scripts'
                scripts.mkdir(parents=True)
                for name in ('bump_version.py', 'shared.py'):
                    shutil.copyfile(ROOT / 'resources/scripts' / name, scripts / name)
                gradle = root / 'app/build.gradle'
                gradle.parent.mkdir()
                gradle.write_text('versionCode 22220200\nversionName "2.22.0-beta.2"\n')
                gh = root / 'gh'
                gh.write_text('#!/bin/sh\necho "Delta Nightly #22220208"\n')
                gh.chmod(0o755)
                output = root / 'output'
                environment = root / 'environment'
                result = shell(
                    step('prepare', 'Set version')['run'], root,
                    BUILD_MODE=mode, RELEASE='patch', GITHUB_REPOSITORY='test/icons', GITHUB_SHA='abcdef1234567890',
                    GITHUB_OUTPUT=str(output), GITHUB_ENV=str(environment),
                    PATH=os.pathsep.join([str(root), str(Path(sys.executable).parent), os.environ['PATH']]),
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(output.read_text(), environment.read_text())
                values = dict(line.split('=', 1) for line in output.read_text().splitlines())
                self.assertTrue(values['version_code'].isdigit())
                if mode in ('foss', 'fossdc'):
                    self.assertEqual(values['version'], 'abcdef1')
                    self.assertIn('versionName "abcdef1"', gradle.read_text())
                elif mode == 'release':
                    self.assertEqual(values['version'], 'v2.22.1')
                    self.assertIn('versionName "2.22.1"', gradle.read_text())
                else:
                    self.assertEqual(values['version_code'], '22220209')
                    self.assertRegex(values['version_name'], r'^2\.22\.0-nightly\.\d{8}$')
                    self.assertIn('versionName "2.22.0-beta.2"', gradle.read_text())

    def test_nightly_publication_uses_the_release_title(self):
        for title in ('missing', 'Delta Nightly', 'Delta Nightly #22220208',
                      'Delta Nightly #22220210', 'bad title', 'api error'):
            with self.subTest(title=title), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                gh = root / 'gh'
                gh.write_text(
                    f'#!{sys.executable}\n'
                    'import json, os, sys\n'
                    'args = sys.argv[1:]\n'
                    'with open("calls", "a") as log: print(json.dumps(args), file=log)\n'
                    'if args[0] == "api" and args[1].endswith("/tags/nightly"):\n'
                    '    title = os.environ["TITLE"]\n'
                    '    if title == "missing": sys.exit("gh: Not Found (HTTP 404)")\n'
                    '    if title == "api error": sys.exit("gh: Forbidden (HTTP 403)")\n'
                    '    print(title)\n'
                    'elif args[:2] == ["release", "view"]:\n'
                    '    code = 20483132 if os.environ["TITLE"] == "Delta Nightly" else 22220208\n'
                    '    print(f"delta-nightly-{code}.apk")\n'
                )
                gh.chmod(0o755)
                git = root / 'git'
                git.write_text('#!/bin/sh\necho "$*" > git-call\n')
                git.chmod(0o755)
                result = shell(
                    step('publish', 'Publish nightly GitHub release')['run'], root,
                    PATH=str(root) + os.pathsep + os.environ['PATH'],
                    TITLE=title, GITHUB_REPOSITORY='test/icons', SOURCE_SHA='base', VERSION_CODE='22220209',
                )
                calls = [json.loads(line) for line in (root / 'calls').read_text().splitlines()]
                if title in ('bad title', 'api error', 'Delta Nightly #22220210'):
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(len(calls), 1)
                    continue
                self.assertEqual(result.returncode, 0, result.stderr)
                operation = 'create' if title == 'missing' else 'edit'
                update = next(call for call in calls if call[:2] == ['release', operation])
                self.assertEqual(update[update.index('--title') + 1], 'Delta Nightly #22220209')
                if title == 'missing':
                    self.assertIn('delta-nightly-22220209.apk', update)
                else:
                    upload = next(call for call in calls if call[:2] == ['release', 'upload'])
                    self.assertIn('delta-nightly-22220209.apk', upload)
                    self.assertEqual((root / 'git-call').read_text().strip(),
                                     'push --force origin base:refs/tags/nightly')
                    delete = next(call for call in calls if call[:2] == ['release', 'delete-asset'])
                    old_code = 20483132 if title == 'Delta Nightly' else 22220208
                    self.assertIn(f'delta-nightly-{old_code}.apk', delete)

    def test_build_selection_and_publication(self):
        cases = (
            ('fossdc', 'true', ['fossdc'], 'false'),
            ('foss', 'false', ['foss'], 'false'),
            ('nightly', 'true', ['nightly'], 'false'),
            ('release', 'false', ['play', 'foss', 'fossdc'], 'false'),
            ('release', 'true', ['play', 'foss', 'fossdc'], 'true'),
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'output'
            for mode, publish, expected, expected_publish in cases:
                with self.subTest(mode=mode, publish=publish):
                    output.write_text('')
                    result = shell(
                        step('prepare', 'Configure build')['run'], directory,
                        BUILD_MODE=mode, PUBLISH=publish,
                        RELEASE='patch', GITHUB_REF_TYPE='branch', GITHUB_SHA='base',
                        GITHUB_OUTPUT=str(output),
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    values = dict(line.split('=', 1) for line in output.read_text().splitlines())
                    flavors = [item['flavor'] for item in json.loads(values['matrix'])['include']]
                    self.assertEqual(flavors, expected)
                    self.assertEqual(values['publish'], expected_publish)

    def test_tag_can_build_but_cannot_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            for publish, expected_code in (('false', 0), ('true', 1)):
                result = shell(
                    step('prepare', 'Configure build')['run'], directory,
                    BUILD_MODE='release', PUBLISH=publish,
                    RELEASE='beta', GITHUB_REF_TYPE='tag', GITHUB_SHA='base',
                    GITHUB_OUTPUT=str(Path(directory) / 'output'),
                )
                self.assertEqual(result.returncode, expected_code, result.stderr)

    def test_all_release_types_generate_supported_changelogs(self):
        for release in ('beta', 'promote', 'patch', 'minor', 'major'):
            with self.subTest(release=release), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                scripts = root / 'resources/scripts'
                scripts.mkdir(parents=True)
                for name in ('create_changelog.py', 'count_icons.py', 'shared.py'):
                    shutil.copyfile(ROOT / 'resources/scripts' / name, scripts / name)
                xml = root / 'app/src/main/res/xml/drawable.xml'
                xml.parent.mkdir(parents=True)
                xml.write_text('<resources>\n\t<category title="New" />\n\t<item drawable="one" />\n\n'
                               '\t<category title="System" />\n\t<item drawable="one" />\n</resources>\n')
                (root / 'app/src/main/res/values').mkdir(parents=True)
                (root / 'metadata/en-US/changelogs').mkdir(parents=True)
                result = shell(
                    step('prepare', 'Create changelog')['run'], root,
                    BUILD_MODE='release', RELEASE=release, version_code='12300',
                    RUNNER_TEMP=str(root / 'runner'), CHANGELOG=b64encode(b'Calendar & Clock <beta>').decode(),
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                metadata = (root / 'metadata/en-US/changelogs/12300.txt').read_text()
                self.assertEqual((root / 'runner/diff/changelog/whatsnew-en-US').read_text(), metadata)
                if release == 'beta':
                    self.assertIn('Full changelog', metadata)
                else:
                    self.assertIn('Calendar & Clock <beta>', metadata)
                    entries = ET.parse(root / 'app/src/main/res/values/changelog.xml').findall('.//item')
                    self.assertIn('Calendar & Clock <beta>', [item.text for item in entries])

    def test_bundle_restores_generated_and_deleted_files_in_shallow_checkout(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(
            os.environ, GIT_CONFIG_GLOBAL=str(Path(directory) / 'gitconfig'), GIT_CONFIG_NOSYSTEM='1',
        ):
            directory = Path(directory)
            # Keep automatic Git maintenance from outliving the temporary repositories.
            (directory / 'gitconfig').write_text('[maintenance]\n\tauto = false\n[gc]\n\tauto = 0\n')
            source = directory / 'source'
            source.mkdir()

            def git(*arguments, cwd=source):
                result = subprocess.run(['git', *arguments], cwd=cwd, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout.strip()

            git('init')
            git('config', 'user.name', 'Test')
            git('config', 'user.email', 'test@example.org')
            git('config', 'commit.gpgsign', 'false')
            for path in ('app/src/icon.png', 'app/build.gradle', 'contribs/remove.png',
                         'metadata/changelog.txt', 'resources/vectors/icon.svg'):
                target = source / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b'original\x00')
            git('add', '.')
            git('commit', '-m', 'Base')
            base = git('rev-parse', 'HEAD')
            git('branch', 'fixture-base')
            (source / 'app/src/icon.png').write_bytes(b'changed\x00\xff')
            (source / 'resources/vectors/new.svg').write_text('<svg/>')
            (source / 'contribs/remove.png').unlink()
            result = shell(
                step('prepare', 'Create source snapshot')['run'], source,
                BUILD_MODE='release', version='v1.2.3', GITHUB_SHA=base,
                GITHUB_ACTOR='test', RUNNER_TEMP=str(directory),
                GITHUB_OUTPUT=str(directory / 'output'),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            prepared = git('rev-parse', 'HEAD')
            checkout = directory / 'checkout'
            git('clone', '--depth=1', '--branch=fixture-base', source.as_uri(), str(checkout))
            self.assertEqual(git('rev-parse', '--is-shallow-repository', cwd=checkout), 'true')
            result = shell(
                step('build', 'Restore source snapshot')['run'], checkout,
                RUNNER_TEMP=str(directory), PREPARED_SHA=prepared,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(git('rev-parse', 'HEAD', cwd=checkout), prepared)
            self.assertEqual((checkout / 'app/src/icon.png').read_bytes(), b'changed\x00\xff')
            self.assertEqual((checkout / 'resources/vectors/new.svg').read_text(), '<svg/>')
            self.assertFalse((checkout / 'contribs/remove.png').exists())

    def test_publish_retry_preserves_remote_branch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / 'checkout'
            subprocess.run(['git', 'init', '--bare', str(root / 'origin')], check=True, capture_output=True)
            subprocess.run(['git', 'init', '-b', 'main', str(repo)], check=True, capture_output=True)

            def git(*args):
                return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()

            git('config', 'user.name', 'Test')
            git('config', 'user.email', 'test@example.org')
            git('config', 'commit.gpgsign', 'false')
            git('remote', 'add', 'origin', str(root / 'origin'))
            for folder in ('app/src/main/res/xml', 'app/src/main/assets'):
                (repo / folder).mkdir(parents=True)
                (repo / folder / 'drawable.xml').write_text('<category title="New" />\n<item drawable="one" />\n')
            git('add', 'app')
            git('commit', '-m', 'Base')
            git('push', 'origin', 'main')
            git('commit', '--allow-empty', '-m', 'Release')
            release = git('rev-parse', 'HEAD')

            def publish(name, **env):
                return shell(step('publish', name)['run'], repo, GITHUB_REF='refs/heads/main',
                             GITHUB_ACTOR='test', VERSION='v1', **env)

            for date in ('2026-01-01T00:00:00Z', '2026-01-02T00:00:00Z'):
                git('checkout', '--detach', release)
                result = publish('Push release commit')
                self.assertEqual(result.returncode, 0, result.stderr)
                result = publish('Cleanup released icons', GIT_COMMITTER_DATE=date)
                self.assertEqual(result.returncode, 0, result.stderr)
                if date.startswith('2026-01-01'):
                    cleanup = git('rev-parse', 'HEAD')
                    git('commit', '--allow-empty', '-m', 'Later change')
                    git('push', 'origin', 'HEAD:refs/heads/main')
                    later = git('rev-parse', 'HEAD')
            self.assertEqual(git('rev-parse', 'HEAD'), cleanup)
            self.assertEqual(git('ls-remote', 'origin', 'refs/heads/main').split()[0], later)

    def test_release_outputs_include_aab_and_mapping_only_when_publishing_play(self):
        for flavor, label, publish in (
            ('play', 'gplay', 'false'), ('play', 'gplay', 'true'),
            ('foss', 'foss', 'true'), ('fossdc', 'fossdc', 'false'),
            ('nightly', 'nightly', 'false'),
        ):
            with self.subTest(flavor=flavor, publish=publish), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'gradlew').write_text('printf "%s\\n" "$@" > tasks\n')
                env = dict(FLAVOR=flavor, LABEL=label, PUBLISH=publish, VERSION='v1.2.3')
                result = shell(step('build', 'Build release outputs')['run'], root, **env)
                self.assertEqual(result.returncode, 0, result.stderr)
                tasks = ['--build-cache', f'assemble{flavor[0].upper()}{flavor[1:]}Release']
                bundle = flavor == 'play' and publish == 'true'
                if bundle:
                    tasks.append('bundlePlayRelease')
                self.assertEqual((root / 'tasks').read_text().splitlines(), tasks)
                apk = root / f'app/build/outputs/apk/{flavor}/release/app-{flavor}-release-unsigned.apk'
                apk.parent.mkdir(parents=True)
                apk.write_bytes(b'APK')
                if bundle:
                    for path in ('bundle/playRelease/app-play-release.aab', 'mapping/playRelease/mapping.txt'):
                        target = root / 'app/build/outputs' / path
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(b'bundle-or-mapping')
                result = shell(step('build', 'Collect unsigned outputs')['run'], root, **env)
                self.assertEqual(result.returncode, 0, result.stderr)
                shutil.copyfile(root / f'dist/app-{flavor}-release-unsigned.apk',
                                root / f'dist/app-{flavor}-release-unsigned-signed.apk')
                result = shell(step('build', 'Name signed outputs')['run'], root, **env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((root / f'dist/delta-{label}-v1.2.3.apk').read_bytes(), b'APK')
                self.assertEqual((root / 'dist/delta-gplay-v1.2.3.aab').exists(), bundle)
                self.assertEqual((root / 'dist/mapping/playRelease/mapping.txt').exists(), bundle)
                self.assertFalse(list((root / 'dist').glob('*unsigned*.apk')))
                (root / 'dist/signingKey.jks').touch()
                patterns = step('build', 'Upload build outputs')['with']['path'].splitlines()
                uploaded = {path.name for pattern in patterns for path in root.glob(pattern)}
                expected = {f'delta-{label}-v1.2.3.apk'}
                if bundle:
                    expected.update({'delta-gplay-v1.2.3.aab', 'mapping.txt'})
                self.assertEqual(uploaded, expected)


if __name__ == '__main__':
    unittest.main()
