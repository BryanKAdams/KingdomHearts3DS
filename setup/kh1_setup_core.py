# SPDX-License-Identifier: MIT
"""Offline preflight for the desktop app. No file copy takes place until commit()."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import struct
import stat

import kh1_media as media
import kh1_transfer as transfer
import kh1_version


PROGRAM = 0x000400000E174200
VERSION = '0.9.2'
TITLE_VERSION = kh1_version.encode(VERSION)
PACKAGE = 'kh1-3ds.cia'


@dataclass(frozen=True)
class Package:
    path: Path
    sha256: str
    size: int
    version: str = VERSION
    title_version: int = TITLE_VERSION


@dataclass(frozen=True)
class Review:
    package: Package
    disc: media.Media
    transfer: transfer.Plan
    card_id: tuple
    folder: bool = False


def _check(ok, message='The bundled CIA is invalid. Extract a fresh copy of Setup.'):
    if not ok:
        raise ValueError(message)


def check_package(path: Path, digest: str, *, expected_version=VERSION, expected_title_version=TITLE_VERSION) -> Package:
    """The build pins a previously audited, single-content 0.9.2 CIA.

    This is a check against corruption or mixing bundles, not a signature.
    Do not accept a checksum supplied by a file picker or the SD card.
    """
    _check(type(expected_title_version) is int and kh1_version.encode(expected_version) == expected_title_version,
           "Invalid expected package version")
    path = Path(path).absolute()
    meta = path.lstat()
    _check(stat.S_ISREG(meta.st_mode) and not (getattr(meta, 'st_file_attributes', 0) & 0x400))
    _check(32768 <= meta.st_size <= 16 * 1024 * 1024)
    _check(re.fullmatch('[0-9a-f]{64}', digest))
    with path.open('rb') as src:
        raw = src.read(meta.st_size + 1)
    _check(len(raw) == meta.st_size and hashlib.sha256(raw).hexdigest() == digest,
           'The CIA does not match this copy of Setup. Extract a fresh bundle.')
    h, cert, tik, tmd, extra, size = struct.unpack_from('<I4xIIIIQ', raw)
    _check((h, cert, tik, tmd, extra) == (0x2020, 0xa00, 0x350, 0xb34, 0x3ac0))
    _check(raw[32] == 128 and not any(raw[33:h]))
    align = lambda n: (n + 63) & ~63
    tk = align(h) + align(cert)
    md = tk + align(tik)
    start = md + align(tmd)
    _check(size >= 0xc00 and start + size + extra == len(raw))
    _check(struct.unpack_from('>Q', raw, tk + 0x1dc)[0] == PROGRAM)
    _check(struct.unpack_from('>H', raw, tk + 0x1e6)[0] == expected_title_version,
           'The ticket version does not match the beta. Extract a fresh copy of Setup.')
    _check(struct.unpack_from('>I', raw, md)[0] == 0x10004)
    info = raw[md + 0x140:md + tmd]
    _check(struct.unpack_from('>Q', info, 0x4c)[0] == PROGRAM)
    _check(struct.unpack_from('>HH', info, 0x9c) == (expected_title_version, 1))
    _check(struct.unpack_from('>HHQ', info, 0x9c8) == (0, 0, size))
    binary = raw[start:start + size]
    _check(hashlib.sha256(binary).digest() == info[-32:])
    _check(binary[0x100:0x104] == b'NCCH' and struct.unpack_from('<I', binary, 0x104)[0] * 512 == size)
    _check(struct.unpack_from('<Q', binary, 0x118)[0] == PROGRAM)
    _check(binary[0x150:0x160].rstrip(b'\0') == b'KTR-P-KH1T')
    _check(not any(binary[0x190:0x1a0] + binary[0x1b0:0x1c0]), 'The CIA must have no RomFS or plain region.')
    offset, sectors, master = struct.unpack_from('<III', binary, 0x1a0)
    _check(offset == 5 and master == 1 and (offset + sectors) * 512 == size)
    return Package(path, digest, meta.st_size, expected_version, expected_title_version)


def _folder_id(root):
    # An ordinary folder needs no FAT32 volume or console data. Refuse links,
    # and notice if another folder or drive takes its place before the copy.
    if not media._plain_dir(root):
        raise ValueError('Choose an existing folder. Links and cloud-only folders are not supported.')
    info = root.stat()
    return 'folder', info.st_dev, info.st_ino


def _card_id(root, folder=False):
    if folder:
        return _folder_id(root)
    volume = media.card_identity(root)
    # Avoid reusing a pending confirmation after drive letters are reassigned.
    root_id = root.stat()
    ids = (root / 'Nintendo 3DS').stat()
    return volume, root_id.st_dev, root_id.st_ino, ids.st_dev, ids.st_ino


def review(package: Package, iso: Path, disc: media.Media, root: Path, progress=None, *, folder=False) -> Review:
    root = Path(root).absolute()
    card_id = _card_id(root, folder)
    expected = {'japanese': 'kh1.iso', 'english': 'kh1-en.iso'}.get(disc.language)
    if disc.original_us:
        if disc.language != 'english' or disc.sha256 != media.US_ISO:
            raise ValueError('Unexpected original US disc identity.')
        expected = 'kh1-us.iso'
    if disc.target_name != expected:
        raise ValueError('Unexpected language or ISO filename.')
    files = transfer.plan(root, iso, disc.target_name, disc.sha256, package.path, package.sha256, progress)
    if files.free_bytes < files.required_bytes:
        raise ValueError(('The folder' if folder else 'The SD card') + ' needs ' + human_bytes(files.required_bytes) +
                         ' free. Available space is ' + human_bytes(files.free_bytes) + '.')
    _check(card_id == _card_id(root, folder), 'The selected destination changed. Review the copy again.')
    return Review(package, disc, files, card_id, folder)


def commit(approved: Review, progress=None):
    files = approved.transfer
    def same_card():
        _check(approved.card_id == _card_id(files.root, approved.folder), 'The destination changed. Review the copy again.')
    same_card()
    _check(files.iso_sha256 == approved.disc.sha256 and files.iso_path.name == approved.disc.target_name
           and files.cia_sha256 == approved.package.sha256 and files.cia == approved.package.path)
    check_package(approved.package.path, approved.package.sha256,
                  expected_version=approved.package.version,
                  expected_title_version=approved.package.title_version)
    transfer.install(files, progress, check_card=same_card)
    same_card()


def human_bytes(size):
    if size == 0:
        return '0 bytes'
    if size < 1024**2:
        return f'{size:,} bytes'
    if size < 1024**3:
        return f'{size / 1024**2:.1f} MiB'
    return f'{size / 1024**3:.2f} GiB'


def describe(reviewed):
    files = reviewed.transfer
    lines = []
    for path, present in ((files.iso_path, files.iso_exists), (files.cia_path, files.cia_exists)):
        lines.append(('Verified   ' if present else 'Copy          ') + '/' + path.relative_to(files.root).as_posix())
    lines.append(human_bytes(files.required_bytes) + ' to copy   ·   ' + human_bytes(files.free_bytes) + ' available')
    return lines
