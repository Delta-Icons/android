#!/usr/bin/env python

from re import compile, sub, search
from argparse import ArgumentParser, BooleanOptionalAction
from datetime import datetime, timezone

from os.path import basename, join, relpath

from semver import VersionInfo

from shared import paths


PATH = join(paths['root'], 'app/build.gradle')

# Keep the structured codes above the legacy date-based nightly codes.
VERSION_CODE_OFFSET = 20_000_000


def release_code(version):
    beta = int(version.prerelease.removeprefix('beta').lstrip('.')) if version.prerelease else 0
    if version.minor > 99 or version.patch > 9 or beta > 9:
        raise ValueError('versionCode supports minor 0..99, patch 0..9 and beta 0..9')
    return VERSION_CODE_OFFSET + int(f'{version.major}{version.minor:02}{version.patch}{beta}00')


def create_parser():
    parser = ArgumentParser()

    parser.add_argument('-c', '--custom',
                        dest='custom',
                        help='custom version name and code (format: \'name|code\')')
    parser.add_argument('-r', '--release',
                        dest='release',
                        help='bump specific position',
                        choices=['beta', 'promote', 'patch', 'minor', 'major', 'nightly'],
                        default='beta')
    parser.add_argument('--last-nightly-code', type=int, default=0,
                        help='versionCode from the nightly release title')
    parser.add_argument('-e', '--env',
                        dest='env',
                        help='print variables for shell exporting',
                        default=False,
                        action=BooleanOptionalAction)
    parser.add_argument('-i',
                        dest='input',
                        metavar='PATH',
                        help=f"path to {basename(PATH)} to process (default: '{relpath(PATH)}')",
                        default=PATH)
    parser.add_argument('-w', '--write',
                        dest='write',
                        help='write to file',
                        default=False,
                        action=BooleanOptionalAction)
    return parser


def bump_version():

    regexp_version_code = compile(r'versionCode (\d+)')
    regexp_version_name = compile(r'versionName "((\d+\.\d+\.\d+)(-beta\.?(\d+))?)"')
    is_beta = 'true' if args.release == 'beta' else 'false'

    with open(args.input, 'r+') as file:
        content = file.read()

        if args.custom:
            version_name, version_code = args.custom.split('|')
            version_next = version_name
            version_label = version_name
            is_beta = 'false'
        else:
            version_name = VersionInfo.parse(search(regexp_version_name, content).group(1))
            base_code = int(search(regexp_version_code, content).group(1))
            if args.release == 'nightly':
                version_code = max(base_code, args.last_nightly_code) + 1
                if version_code // 100 != base_code // 100:
                    parser.error('nightly counter exhausted or checkout older than latest nightly release')
                today = datetime.now(timezone.utc).strftime('%Y%m%d')
                version_name = version_name.replace(prerelease=f'nightly.{today}')
            else:
                match args.release:
                    case 'promote':
                        if not version_name.prerelease:
                            parser.error('promote requires a beta version')
                        version_name = version_name.bump_prerelease(token='beta')
                    case 'major': version_name = version_name.bump_major()
                    case 'minor': version_name = version_name.bump_minor()
                    case 'patch': version_name = version_name.bump_patch()
                    case 'beta':
                        if not version_name.prerelease:
                            version_name = version_name.bump_minor()
                        version_name = version_name.bump_prerelease(token='beta')
                try:
                    version_code = release_code(version_name)
                except ValueError as error:
                    parser.error(str(error))

                if version_code <= args.last_nightly_code:
                    parser.error('release must be newer than the published nightly')
                if args.release == 'promote':
                    version_name = version_name.finalize_version()

            if version_code > 2_100_000_000:
                parser.error('versionCode exceeds the Google Play limit')

            version_next = version_name.bump_minor()
            version_label = f'v{version_name}'

        if args.env:
            print(f'is_beta={is_beta}')
            print(f'version={version_label}')
            print(f'version_code={version_code}')
            print(f'version_name={version_name}')
            print(f'version_next={version_next}')
        else:
            print(f'Name: {version_name}')
            print(f'Code: {version_code}')

        if args.write:
            content = sub(regexp_version_code, f'versionCode {version_code}', content)
            content = sub(regexp_version_name, f'versionName "{version_name}"', content)
            file.seek(0)
            file.write(content)
            file.truncate()


if __name__ == '__main__':
    parser = create_parser()
    args = parser.parse_args()
    bump_version()
