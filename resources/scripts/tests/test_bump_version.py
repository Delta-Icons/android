from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'bump_version.py'


class VersionTests(unittest.TestCase):
    def test_channel_order_and_sequence_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            gradle = Path(directory) / 'build.gradle'
            gradle.write_text('versionCode 22220200\nversionName "2.22.0-beta.2"\n')

            def bump(*arguments, check=True):
                return subprocess.run(
                    [sys.executable, str(SCRIPT), '-i', str(gradle), '-e', *arguments],
                    text=True, capture_output=True, check=check,
                )

            def code(*arguments):
                values = dict(line.split('=', 1) for line in bump(*arguments).stdout.splitlines())
                return int(values['version_code'])

            self.assertEqual(code('-r', 'nightly'), 22220201)
            self.assertEqual(code('-r', 'nightly', '--last-nightly-code', '20483132'), 22220201)
            self.assertEqual(code('-r', 'nightly', '--last-nightly-code', '22220201'), 22220202)
            self.assertEqual(code('-r', 'nightly', '--last-nightly-code', '22220298'), 22220299)
            for previous in (22220299, 22220301):
                result = bump('-r', 'nightly', '--last-nightly-code', str(previous), check=False)
                self.assertNotEqual(result.returncode, 0)
            self.assertEqual(code('-r', 'promote', '--last-nightly-code', '22220299'), 22220300)
            self.assertEqual(code('-r', 'beta', '--last-nightly-code', '22220299', '-w'), 22220300)
            self.assertIn('2.22.0-beta.3', gradle.read_text())
            self.assertEqual(code('-r', 'nightly', '--last-nightly-code', '22220299'), 22220301)
            self.assertEqual(code('-r', 'promote', '--last-nightly-code', '22220399', '-w'), 22220400)
            self.assertEqual(code('-r', 'nightly'), 22220401)
            repeated = bump('-r', 'promote', '-w', check=False)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertIn('promote requires a beta version', repeated.stderr)
            self.assertEqual(code('-r', 'patch'), 22221000)
            self.assertEqual(code('-r', 'beta'), 22230100)

    def test_beta_digit_cannot_overflow_into_patch(self):
        with tempfile.TemporaryDirectory() as directory:
            gradle = Path(directory) / 'build.gradle'
            gradle.write_text('versionCode 22220800\nversionName "2.22.0-beta.8"\n')
            command = [sys.executable, str(SCRIPT), '-i', str(gradle), '-e', '-w', '-r']
            beta = subprocess.run([*command, 'beta'], capture_output=True, text=True, check=True)
            self.assertIn('version_code=22220900', beta.stdout.splitlines())
            for release in ('beta', 'promote'):
                result = subprocess.run([*command, release], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('beta 0..9', result.stderr)
            patch = subprocess.run([*command, 'patch'], capture_output=True, text=True, check=True)
            self.assertIn('version_code=22221000', patch.stdout.splitlines())

    def test_nightly_name_is_exported_for_gradle(self):
        with tempfile.TemporaryDirectory() as directory:
            gradle = Path(directory) / 'build.gradle'
            gradle.write_text('versionCode 22220200\nversionName "2.22.0-beta.2"\n')
            result = subprocess.run(
                [sys.executable, str(SCRIPT), '-i', str(gradle), '-r', 'nightly', '-e'],
                text=True, capture_output=True, check=True,
            )
            values = dict(line.split('=', 1) for line in result.stdout.splitlines())
            self.assertRegex(values['version_name'], r'^2\.22\.0-nightly\.\d{8}$')
            self.assertEqual(values['version'], 'v' + values['version_name'])

    def test_custom_version_is_written_and_exported(self):
        with tempfile.TemporaryDirectory() as directory:
            gradle = Path(directory) / 'build.gradle'
            gradle.write_text('versionCode 22220200\nversionName "2.22.0-beta.2"\n')
            result = subprocess.run(
                [sys.executable, str(SCRIPT), '-i', str(gradle), '-c', 'abcdef1|1790000000', '-e', '-w'],
                text=True, capture_output=True, check=True,
            )
            values = dict(line.split('=', 1) for line in result.stdout.splitlines())
            self.assertEqual(values['version'], 'abcdef1')
            self.assertEqual(values['version_code'], '1790000000')
            self.assertEqual(values['is_beta'], 'false')
            self.assertEqual(gradle.read_text(), 'versionCode 1790000000\nversionName "abcdef1"\n')

    def test_custom_version_without_write_preserves_input(self):
        with tempfile.TemporaryDirectory() as directory:
            gradle = Path(directory) / 'build.gradle'
            original = 'versionCode 22220200\nversionName "2.22.0-beta.2"\n'
            gradle.write_text(original)
            subprocess.run(
                [sys.executable, str(SCRIPT), '-i', str(gradle), '-c', 'abcdef1|1790000000', '-e'],
                text=True, capture_output=True, check=True,
            )
            self.assertEqual(gradle.read_text(), original)


if __name__ == '__main__':
    unittest.main()
