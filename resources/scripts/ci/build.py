"""Run a step of the Android build workflow from the repository root."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


env = os.environ
SCRIPTS = Path("resources/scripts")
RESOURCES = Path("app/src/main/res")
XML_DIRS = (RESOURCES / "xml", Path("app/src/main/assets"))
DIST = Path("dist")
OUTPUTS = Path("app/build/outputs")


def run(*args):
    subprocess.run(args, check=True)


def output(*args):
    return subprocess.check_output(args, text=True).rstrip("\n")


def append_to(variable, text):
    with open(env[variable], "a", encoding="utf-8") as file:
        print(text, file=file)


def configure():
    mode = env["BUILD_MODE"]
    publish = "false"
    if mode == "release":
        flavors = [("play", "gplay"), ("foss", "foss"), ("fossdc", "fossdc")]
        publish = env.get("PUBLISH") or "false"
        if publish == "true" and env["GITHUB_REF_TYPE"] != "branch":
            sys.exit("Publishing a release requires a branch")
    elif mode in ("foss", "fossdc", "nightly"):
        flavors = [(mode, mode)]
    else:
        sys.exit(f"Unknown build mode: {mode}")

    matrix = {"include": [{"flavor": flavor, "label": label} for flavor, label in flavors]}
    today = datetime.now(timezone.utc).date()
    first = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
    next_month = datetime.combine(first, datetime.min.time(), timezone.utc)
    values = dict(mode=mode, publish=publish, release=env["RELEASE"], matrix=json.dumps(matrix),
                  due_on=next_month.isoformat())
    append_to("GITHUB_OUTPUT", "\n".join(f"{key}={value}" for key, value in values.items()))


def nightly_code():
    endpoint = f"repos/{env['GITHUB_REPOSITORY']}/releases/tags/nightly"
    result = subprocess.run(["gh", "api", endpoint, "--jq", ".name"], capture_output=True, text=True)
    if result.returncode:
        if "(HTTP 404)" in result.stderr:
            return None
        sys.exit(result.stderr.strip() or f"gh api failed with exit code {result.returncode}")
    title = result.stdout.rstrip("\n")
    if title == "Delta Nightly":
        assets = output("gh", "release", "view", "nightly", "--repo", env["GITHUB_REPOSITORY"],
                        "--json", "assets", "--jq", ".assets[].name")
        codes = re.findall(r"^delta-nightly-([0-9]+)\.apk$", assets, re.MULTILINE)
        if not codes:
            sys.exit("Cannot determine the legacy nightly versionCode from its APK filename")
        return max(map(int, codes))
    match = re.fullmatch(r"Delta Nightly #([1-9][0-9]{0,9})", title)
    if not match:
        sys.exit(f"Unexpected nightly release title: {title}")
    return int(match[1])


def version():
    args = [sys.executable, SCRIPTS / "bump_version.py", "-e"]
    if env["BUILD_MODE"] in ("foss", "fossdc"):
        args.extend(["-w", "-c", f"{env['GITHUB_SHA'][:7]}|{int(time.time())}"])
    else:
        if env["BUILD_MODE"] == "release":
            args.extend(["-w", "-r", env["RELEASE"]])
        else:
            args.extend(["-r", "nightly"])
        latest = nightly_code()
        if latest is not None:
            args.extend(["--last-nightly-code", str(latest)])
    values = output(*args)
    print(values)
    append_to("GITHUB_ENV", values)
    append_to("GITHUB_OUTPUT", values)


def icons():
    run(sys.executable, SCRIPTS / "process_icons.py")
    run(sys.executable, SCRIPTS / "count_icons.py", "-w")


def optimize():
    tags = output("git", "tag", "--sort=version:refname").splitlines()
    latest = next((tag for tag in reversed(tags) if "beta" not in tag), None)
    if latest:
        changes = subprocess.check_output(["git", "diff", "--name-only", "--diff-filter=AM", "-z",
                                           latest, "--", "*.png"])
        paths = os.fsdecode(changes).split("\0")[:-1]
        if paths:
            subprocess.run(["optipng", *paths], check=False)


def prepared_dir():
    return Path(env["RUNNER_TEMP"]) / "diff"


def changelog():
    destination = prepared_dir() / "changelog/whatsnew-en-US"
    destination.parent.mkdir(parents=True, exist_ok=True)
    kind = "foss"
    text = destination
    if env["BUILD_MODE"] == "release":
        kind = "beta" if env["RELEASE"] == "beta" else "promote"
        text = Path("metadata/en-US/changelogs") / f"{env['version_code']}.txt"
    run(sys.executable, SCRIPTS / "create_changelog.py", "-p", "-w", "-r", kind,
        "-d", env["CHANGELOG"], "-t", text, "-x", RESOURCES / "values/changelog.xml")
    if text != destination:
        shutil.copyfile(text, destination)


def configure_git():
    run("git", "config", "user.name", "github-actions[bot]")
    run("git", "config", "user.email", "github-actions[bot]@users.noreply.github.com")


def commit(message, *, date=None):
    actor = env["GITHUB_ACTOR"]
    dates = {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date else {}
    subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", message,
                    "-m", f"Co-authored-by: {actor} <{actor}@users.noreply.github.com>"],
                   env={**env, **dates}, check=True)


def snapshot():
    configure_git()
    run("git", "add", "--", "app/build.gradle", "app/src/", "contribs/", "metadata/", "resources/vectors/")
    mode = env["BUILD_MODE"]
    prefix = "Release:" if mode == "release" else f"Build: {mode}"
    commit(f"{prefix} {env['version']}")
    prepared_dir().mkdir(parents=True, exist_ok=True)
    run("git", "bundle", "create", prepared_dir() / "source.bundle", "HEAD", "^" + env["GITHUB_SHA"])
    append_to("GITHUB_OUTPUT", "sha=" + output("git", "rev-parse", "HEAD"))


def restore():
    run("git", "bundle", "unbundle", prepared_dir() / "source.bundle")
    run("git", "checkout", "--detach", env["PREPARED_SHA"])


def restore_release():
    restore()
    configure_git()


def replace_text(path, old, new):
    path.write_text(path.read_text().replace(old, new))


def dynamic_clock():
    scale = '<scale factor="1" />'
    clock = ('<dynamic-clock defaultHour="10" defaultMinute="10" defaultSecond="30" '
             'hourLayerIndex="0" minuteLayerIndex="1" secondLayerIndex="2" drawable="clock" />')
    alts = '<category title="Alts" />'
    for folder in XML_DIRS:
        replace_text(folder / "appfilter.xml", scale, f"{scale}\n\t{clock}")
        replace_text(folder / "drawable.xml", alts, f'{alts}\n\t<item drawable="clock_alt_2" />')
    replace_text(Path("build.gradle"), "MinSdk = 21", "MinSdk = 26")
    drawables = RESOURCES / "drawable-nodpi"
    (drawables / "clock.png").rename(drawables / "clock_alt_2.png")
    shutil.copyfile(Path(__file__).with_name("clock.xml"), drawables / "clock.xml")
    run(sys.executable, SCRIPTS / "process_icons.py", "-s")


def publish_play():
    return env["FLAVOR"] == "play" and env["PUBLISH"] == "true"


def build():
    tasks = [f"assemble{env['FLAVOR'].capitalize()}Release"]
    if publish_play():
        tasks.append("bundlePlayRelease")
    run("bash", "gradlew", "--build-cache", *tasks)


def collect():
    flavor = env["FLAVOR"]
    DIST.mkdir(exist_ok=True)
    shutil.copy(OUTPUTS / f"apk/{flavor}/release/app-{flavor}-release-unsigned.apk", DIST)
    if publish_play():
        shutil.copy(OUTPUTS / "bundle/playRelease/app-play-release.aab", DIST)
        mapping = Path("mapping/playRelease/mapping.txt")
        (DIST / mapping.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy(OUTPUTS / mapping, DIST / mapping)


def rename():
    unsigned = DIST / f"app-{env['FLAVOR']}-release-unsigned.apk"
    unsigned.with_name(unsigned.stem + "-signed.apk").rename(DIST / f"delta-{env['LABEL']}-{env['VERSION']}.apk")
    unsigned.unlink()
    if publish_play():
        (DIST / "app-play-release.aab").rename(DIST / f"delta-gplay-{env['VERSION']}.aab")


def publish_nightly():
    latest = nightly_code()
    code = int(env["VERSION_CODE"])
    apk = f"delta-nightly-{code}.apk"
    title = f"Delta Nightly #{code}"
    repo = env["GITHUB_REPOSITORY"]
    sha = env["SOURCE_SHA"]
    if latest is None:
        run("gh", "release", "create", "nightly", apk, "--repo", repo, "--prerelease",
            "--generate-notes", "--title", title, "--target", sha)
        return
    if latest > code:
        sys.exit(f"Newer nightly {latest} already exists")
    notes = output("gh", "api", f"repos/{repo}/releases/generate-notes", "-f", "tag_name=nightly",
                   "-f", f"target_commitish={sha}", "--jq", ".body")
    run("gh", "release", "upload", "nightly", apk, "--repo", repo, "--clobber")
    run("git", "push", "--force", "origin", f"{sha}:refs/tags/nightly")
    run("gh", "release", "edit", "nightly", "--repo", repo, "--title", title, "--notes", notes)
    assets = output("gh", "release", "view", "nightly", "--repo", repo, "--json", "assets", "--jq", ".assets[].name")
    for asset in assets.splitlines():
        if asset.startswith("delta-nightly-") and asset.endswith(".apk") and asset != apk:
            run("gh", "release", "delete-asset", "nightly", asset, "--repo", repo, "--yes")


def push_release():
    ref = env["GITHUB_REF"]
    run("git", "fetch", "--no-tags", "origin", ref)
    included = subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", "FETCH_HEAD"])
    if included.returncode == 1:
        run("git", "push", "origin", "HEAD:" + ref)
    else:
        included.check_returncode()


def cleanup():
    files = [folder / "drawable.xml" for folder in XML_DIRS]
    for path in files:
        text = path.read_text()
        text = re.sub(r'(<category title="New" />\n)(?:[ \t]*<item drawable="[^"]+" />\n)*',
                      r'\1', text, count=1)
        path.write_text(text)
    run("git", "add", "--", *files)
    diff = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if diff.returncode == 1:
        # A retry must produce the same commit even after the branch has advanced.
        commit(f"Cleanup: {env['VERSION']}", date=output("git", "show", "-s", "--format=%cI", "HEAD"))
        push_release()
    else:
        diff.check_returncode()


if __name__ == "__main__":
    commands = {func.__name__.replace("_", "-"): func for func in (
        configure, version, icons, optimize, changelog, snapshot, restore, restore_release,
        dynamic_clock, build, collect, rename, publish_nightly, push_release, cleanup,
    )}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=commands)
    commands[parser.parse_args().step]()
