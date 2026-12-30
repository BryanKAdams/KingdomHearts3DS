# SPDX-License-Identifier: MIT
"""Verified, non-overwriting transfers to a caller-selected SD directory.

Only destination directory names and the two explicit target files are checked.
Existing saves are never scanned. Japanese media is refused while an English
image is present because the game selects English first.
The caller must separately authenticate the selected media and package digests.
Progress phases are plan-iso-source, plan-cia-source, plan-iso-existing,
plan-cia-existing, install-iso-existing, install-cia-existing, iso-copy,
iso-verify, cia-copy and cia-verify. A callback exception cancels the operation.
"""
from dataclasses import dataclass
import ctypes
import errno
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

CHUNK = 1024 * 1024
FAT32_MAX = 0xffffffff


def _checked_path(path):
    path = Path(path)
    if '..' in path.parts:
        raise ValueError('Parent traversal is not permitted')
    path = Path(os.path.abspath(path))
    chain = list(path.parents)[::-1] + [path]
    for item in chain:
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError('Symbolic link or reparse point: ' + str(item))
    return path


def _regular(path):
    _checked_path(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError('Expected a regular file: ' + str(path))
    return info.st_size


def _hash(path, callback=None, phase='verify'):
    size = _regular(path)
    digest = hashlib.sha256()
    done = 0
    with path.open('rb') as stream:
        while True:
            chunk = stream.read(CHUNK)
            if not chunk:
                break
            digest.update(chunk)
            done += len(chunk)
            if callback:
                callback(phase, done, size)
    if done != size:
        raise IOError('File changed while reading: ' + str(path))
    return digest.hexdigest()


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-fA-F]{64}', value):
        raise ValueError('Expected a SHA-256 hex digest')
    return value.lower()


def _target(path, expected, progress=None, phase='verify'):
    _checked_path(path)
    if not os.path.lexists(path):
        return False
    if _hash(path, progress, phase) != expected:
        raise FileExistsError('Different file already exists: ' + str(path))
    return True


def _exact_child(parent, name):
    """Reject case aliases before a case-sensitive host creates a shadow."""
    _checked_path(parent)
    if not os.path.lexists(parent):
        return parent / name
    if not parent.is_dir():
        raise ValueError('Expected directory: ' + str(parent))
    with os.scandir(parent) as entries:
        matches = [entry.name for entry in entries if entry.name.casefold() == name.casefold()]
    if any(match != name for match in matches) or len(matches) > 1:
        raise FileExistsError('Case-conflicting destination: ' + str(parent / name))
    child = parent / name
    _checked_path(child)
    return child


# Each beta has its own file name, so an update never has to replace the
# CIA from an earlier release. A differing file at this path still stops.
CIA_NAME = 'kh1-3ds-0.9.2.cia'


def _guard_destinations(root, iso_name):
    three = _exact_child(root, '3ds')
    folder = _exact_child(three, 'kh1')
    # A file, directory, broken link or reparse point at the preferred name
    # is a conflict: the player probes that path before it chooses the Japanese ISO.
    if iso_name == 'kh1.iso':
        english = _exact_child(folder, 'kh1-en.iso')
        if os.path.lexists(english):
            raise FileExistsError('English Final Mix takes precedence. Move kh1-en.iso before installing Japanese media')
    _exact_child(folder, iso_name)
    cias = _exact_child(root, 'cias')
    _exact_child(cias, CIA_NAME)


@dataclass(frozen=True)
class Plan:
    root: Path
    iso: Path
    iso_sha256: str
    cia: Path
    cia_sha256: str
    iso_path: Path
    cia_path: Path
    required_bytes: int
    free_bytes: int
    iso_exists: bool
    cia_exists: bool


def plan(root: Path, iso: Path, iso_name: str, iso_sha256: str,
         cia: Path, cia_sha256: str, progress=None) -> Plan:
    if iso_name not in ('kh1-en.iso', 'kh1.iso', 'kh1-us.iso'):
        raise ValueError('Unsupported ISO target name')
    root, iso, cia = map(_checked_path, (root, iso, cia))
    if not root.is_dir():
        raise ValueError('SD root must be an existing directory')
    _guard_destinations(root, iso_name)
    iso_sha256, cia_sha256 = _digest(iso_sha256), _digest(cia_sha256)
    sizes = (_regular(iso), _regular(cia))
    if any(n > FAT32_MAX for n in sizes):
        raise ValueError('File exceeds the FAT32 maximum file size')
    if (_hash(iso, progress, 'plan-iso-source') != iso_sha256 or
            _hash(cia, progress, 'plan-cia-source') != cia_sha256):
        raise ValueError('Source SHA-256 mismatch')
    iso_path, cia_path = root / '3ds' / 'kh1' / iso_name, root / 'cias' / CIA_NAME
    iso_exists = _target(iso_path, iso_sha256, progress, 'plan-iso-existing')
    cia_exists = _target(cia_path, cia_sha256, progress, 'plan-cia-existing')
    needed = (0 if iso_exists else sizes[0]) + (0 if cia_exists else sizes[1])
    free = shutil.disk_usage(root).free
    return Plan(root, iso, iso_sha256, cia, cia_sha256, iso_path, cia_path,
                needed, free, iso_exists, cia_exists)


def _mkdirs(root, target):
    current = root
    for part in target.relative_to(root).parts:
        current = current / part
        _checked_path(current)
        try:
            current.mkdir()
        except FileExistsError:
            pass
        _checked_path(current)
        if not current.is_dir():
            raise ValueError('Expected directory: ' + str(current))


def _rename_no_replace(src, dst):
    # os.rename on Windows uses a non-replacing move. Unix rename normally
    # overwrites, so use each OS's exclusive rename primitive or fail closed.
    if os.name == 'nt':
        os.rename(src, dst)
        return
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform.startswith('linux') and hasattr(libc, 'renameat2'):
        fn = libc.renameat2
        fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        args = (-100, os.fsencode(src), -100, os.fsencode(dst), 1)
    elif sys.platform == 'darwin' and hasattr(libc, 'renamex_np'):
        fn = libc.renamex_np
        fn.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        args = (os.fsencode(src), os.fsencode(dst), 4)
    else:
        raise OSError(errno.ENOTSUP, 'Exclusive rename is unavailable')
    fn.restype = ctypes.c_int
    if fn(*args):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(dst))


def _sync_dir(path):
    if os.name == 'nt':
        return  # Python cannot open a directory for fsync on Windows.
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _copy(root, source, dest, expected, phase, progress, iso_name, check_card):
    _guard_destinations(root, iso_name)
    _mkdirs(root, dest.parent)
    size = _regular(source)
    fd, temp = tempfile.mkstemp(prefix='.kh1-transfer-', suffix='.tmp', dir=dest.parent)
    temp = Path(temp)
    published = False
    try:
        digest, done = hashlib.sha256(), 0
        with os.fdopen(fd, 'wb') as output, source.open('rb') as input_file:
            while True:
                data = input_file.read(CHUNK)
                if not data:
                    break
                if output.write(data) != len(data):
                    raise IOError('Short staged write: ' + str(dest))
                digest.update(data)
                done += len(data)
                if progress:
                    progress(phase + '-copy', done, size)
            output.flush()
            os.fsync(output.fileno())
        if done != size or digest.hexdigest() != expected:
            raise ValueError('Source changed during transfer: ' + str(source))
        if _hash(temp, progress, phase + '-verify') != expected:
            raise IOError('Staged file readback failed: ' + str(dest))
        if check_card:
            check_card()
        _guard_destinations(root, iso_name)
        _checked_path(dest.parent)
        if check_card:
            check_card()
        _rename_no_replace(temp, dest)
        published = True
        _sync_dir(dest.parent)
    finally:
        if not published:
            safe = True
            if check_card:
                try:
                    check_card()
                except Exception:
                    safe = False
            if safe:
                try:
                    temp.unlink()
                except FileNotFoundError:
                    pass


def install(transfer: Plan, progress=None, *, check_card=None):
    if not isinstance(transfer, Plan):
        raise TypeError('Expected a transfer Plan')
    if check_card:
        check_card()
    root = _checked_path(transfer.root)
    iso, cia = _checked_path(transfer.iso), _checked_path(transfer.cia)
    iso_hash, cia_hash = _digest(transfer.iso_sha256), _digest(transfer.cia_sha256)
    if not root.is_dir() or transfer.iso_path.name not in ('kh1.iso', 'kh1-en.iso', 'kh1-us.iso'):
        raise ValueError('Invalid plan')
    iso_path = root / '3ds' / 'kh1' / transfer.iso_path.name
    cia_path = root / 'cias' / CIA_NAME
    if iso_path != transfer.iso_path or cia_path != transfer.cia_path:
        raise ValueError('Invalid plan targets')
    _guard_destinations(root, transfer.iso_path.name)
    sizes = (_regular(iso), _regular(cia))
    if any(n > FAT32_MAX for n in sizes):
        raise ValueError('File exceeds the FAT32 maximum file size')
    iso_exists = _target(iso_path, iso_hash, progress, 'install-iso-existing')
    cia_exists = _target(cia_path, cia_hash, progress, 'install-cia-existing')
    needed = (0 if iso_exists else sizes[0]) + (0 if cia_exists else sizes[1])
    if needed > shutil.disk_usage(root).free:
        raise OSError(errno.ENOSPC, 'Insufficient space for transfer')
    if not iso_exists:
        _copy(root, iso, iso_path, iso_hash, 'iso', progress, transfer.iso_path.name, check_card)
    if not cia_exists:
        _copy(root, cia, cia_path, cia_hash, 'cia', progress, transfer.iso_path.name, check_card)
