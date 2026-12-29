# SPDX-License-Identifier: MIT
"""Build the Linux or macOS Setup download from pinned parts.

usage: build_portable.py linux|macos CIA PARTS OUTPUT
PARTS holds the pinned Python archives. Run it on the system being built.
"""
import hashlib
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import package_id

RELEASE = '3.13.18+20261215'
# python-build-standalone archives. Digests are the ones GitHub publishes.
RUNTIMES = {
    'x86_64-unknown-linux-gnu': ('ff74eb4cbfedf13968cb04545b4626bbcd1c05bf976f7dbaa625cb5143ef44b7',
                                 'c7446c04b81330391f2c1da0a72bc83fef5ecb125f66e3de584d0955ce11143a'),
    'aarch64-apple-darwin': ('d48c41b0e03bb060c3a87e18b00e4b1947671fb0286fa6c9066e1637f40c82c8',
                             '6ad47cac88184b0b23167ac7554c3a11f73f455c0df8420f4c32ec18a992759a'),
    'x86_64-apple-darwin': ('f42a1c210e73a27dcbecb5bafc0ef6733b5d9f2606c73fc714ecef3e3428cfc0',
                            'b6f820dda322f480ac51012a3ea5ae5ea3a6bfb805dcd6869421e18c20d237f9'),
}
APP = ('kh1_setup.py', 'kh1_setup_core.py', 'kh1_media.py', 'kh1_transfer.py', 'kh1_version.py',
       'package_id.py', 'icon.png')
DOCS = ('README.md', 'CHANGELOG.md', 'LICENSE.md', 'THIRD_PARTY_NOTICES.md', 'docs', 'LICENSES')
UNUSED = ('test', 'idlelib', 'ensurepip', 'turtledemo', 'pydoc_data', 'site-packages', 'venv', 'lib2to3',
          'dbm', 'sqlite3', 'curses')
# Berkeley DB has copyleft terms. Setup uses none of these modules, so leave them out.
MODULES = ('_dbm', 'readline', '_sqlite3', '_curses', '_curses_panel', '_xxtestfuzz', 'xxsubtype')
NOTICES = ('bdb', 'libedit', 'sqlite', 'ncurses', 'tix')
LINUX = '''#!/bin/sh
# SPDX-License-Identifier: MIT
# Start Setup with its bundled Python. Nothing is installed.
here=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd -P) || exit 1
exec "$here/runtime/bin/python3.13" -I -B -S -c \\
    'import sys; sys.path.insert(0, sys.argv.pop(1)); import kh1_setup; kh1_setup.main()' "$here/app" "$@"
'''


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def runtime(parts, target, folder):
    small, full = RUNTIMES[target]
    archive = parts / f'cpython-{RELEASE}-{target}-install_only_stripped.tar.gz'
    notices = parts / f'cpython-{RELEASE}-{target}-pgo+lto-full.tar.zst'
    if sha(archive) != small or sha(notices) != full:
        raise SystemExit('Unexpected Python archive for ' + target)
    temp = folder.parent / 'unpack'
    temp.mkdir()
    with tarfile.open(archive) as tar:
        tar.extractall(temp, filter='tar')
    (temp / 'python').rename(folder)
    temp.rmdir()
    lib = folder / 'lib/python3.13'
    for name in UNUSED:
        shutil.rmtree(lib / name, ignore_errors=True)
    for name in MODULES:
        for item in (lib / 'lib-dynload').glob(name + '.*'):
            item.unlink()
    for item in lib.glob('config-*'):
        shutil.rmtree(item)
    for name in ('include', 'share', 'lib/pkgconfig'):
        shutil.rmtree(folder / name, ignore_errors=True)
    for item in (folder / 'bin').iterdir():
        if item.name != 'python3.13':
            item.unlink()
    if 'linux' in target:  # The interpreter is static. Setup embeds nothing.
        for item in (folder / 'lib').glob('libpython3*'):
            item.unlink()
    for item in folder.rglob('demos'):
        shutil.rmtree(item)
    for item in list(folder.rglob('__pycache__')):
        shutil.rmtree(item)
    # Licences for everything linked into this runtime.
    subprocess.run(['tar', '--use-compress-program=unzstd', '-xf', str(notices), '-C', str(folder), '--strip-components=1',
                    'python/licenses'], check=True)
    if len(list((folder / 'licenses').iterdir())) < 5:
        raise SystemExit('Missing runtime licences')
    for name in NOTICES:
        (folder / f'licenses/LICENSE.{name}.txt').unlink(missing_ok=True)
    for item in folder.rglob('*'):
        if item.is_file() and not item.is_symlink():
            data = item.read_bytes()
            if any(mark in data for mark in (b'Berkeley DB', b'GNU GENERAL PUBLIC', b'GNU AFFERO', b'GNU Readline')):
                raise SystemExit('Unexpected copyleft component: ' + str(item))


def app_files(folder, cia):
    folder.mkdir(parents=True)
    for name in APP:
        shutil.copyfile(HERE / name, folder / name)
    if sha(cia) != package_id.SHA256:
        raise SystemExit('Unexpected CIA')
    shutil.copyfile(cia, folder / 'kh1-3ds.cia')


def main():
    system, cia, parts, output = sys.argv[1], *(Path(x).resolve() for x in sys.argv[2:5])
    top = output / 'Final Mix Setup'
    top.mkdir(parents=True)
    for name in DOCS:
        source = REPO / name
        (shutil.copytree if source.is_dir() else shutil.copyfile)(source, top / name)
    shutil.copyfile(HERE / f'START HERE {system}.txt', top / 'START HERE.txt')
    if system == 'linux':
        app_files(top / 'app', cia)
        runtime(parts, 'x86_64-unknown-linux-gnu', top / 'runtime')
        launcher = top / 'final-mix-setup'
        launcher.write_text(LINUX, encoding='ascii', newline='\n')
        launcher.chmod(0o755)
        subprocess.run([launcher, '--self-test'], check=True, cwd='/', timeout=60)
        name = output / f'KingdomHearts3DS-Setup-{package_id.VERSION}-linux-x64.tar.gz'
        subprocess.run(['tar', '--owner=0', '--group=0', '--numeric-owner', '--sort=name',
                        '-czf', name, '-C', output, top.name], check=True)
    else:
        bundle = top / 'Final Mix Setup.app'
        contents = bundle / 'Contents'
        (contents / 'MacOS').mkdir(parents=True)
        app_files(contents / 'Resources/app', cia)
        runtime(parts, 'aarch64-apple-darwin', contents / 'Resources/runtime-arm64')
        runtime(parts, 'x86_64-apple-darwin', contents / 'Resources/runtime-x86_64')
        launcher = contents / 'MacOS/FinalMixSetup'
        subprocess.run(['clang', '-Wall', '-Wextra', '-Werror', '-O2', '-arch', 'arm64', '-arch', 'x86_64',
                        '-mmacosx-version-min=11.0', '-o', launcher, HERE / 'macos_launcher.c'], check=True)
        icon = output / 'icon.png'
        subprocess.run(['sips', '-z', '128', '128', HERE / 'icon.png', '--out', icon], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['sips', '-s', 'format', 'icns', icon, '--out', contents / 'Resources/Setup.icns'],
                       check=True, stdout=subprocess.DEVNULL)
        icon.unlink()
        (contents / 'Info.plist').write_bytes(plistlib.dumps({
            'CFBundleName': 'Final Mix Setup', 'CFBundleDisplayName': 'Final Mix Setup',
            'CFBundleIdentifier': 'com.bryankadams.kingdomhearts3ds.setup',
            'CFBundlePackageType': 'APPL', 'CFBundleExecutable': 'FinalMixSetup',
            'CFBundleShortVersionString': package_id.VERSION, 'CFBundleVersion': str(package_id.TITLE_VERSION),
            'CFBundleIconFile': 'Setup.icns', 'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '11.0', 'LSArchitecturePriority': ['arm64', 'x86_64'],
            'NSRemovableVolumesUsageDescription': 'Setup copies the game files to the SD card you choose.',
        }))
        # Ad hoc signature: it detects damage. It is not an Apple Developer ID.
        subprocess.run(['codesign', '--force', '--sign', '-', bundle], check=True)
        subprocess.run(['codesign', '--verify', '--deep', '--strict', bundle], check=True)
        subprocess.run([launcher, '--self-test'], check=True, cwd='/', timeout=60)
        name = output / f'KingdomHearts3DS-Setup-{package_id.VERSION}-macos.zip'
        subprocess.run(['ditto', '-c', '-k', '--norsrc', '--keepParent', top, name], check=True)
    print(name.name, name.stat().st_size, sha(name))


if __name__ == '__main__':
    main()
