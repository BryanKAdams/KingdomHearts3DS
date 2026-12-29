# SPDX-License-Identifier: MIT
"""Read-only KH1 media validation and conservative local SD discovery.

Only 2048-byte-sector ISO images are accepted. Recognition identifies the
ELF and layout, not the authenticity or quality of every disc asset.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import stat
import struct
import subprocess
import sys

SECTOR = 2048
CODE_START, CODE_END = 0x00100000, 0x00272c70
# SLUS-20370, original North American release, distinct from the English
# translation of Final Mix. Do not identify it from an ISO filename alone.
US_ELF = '138632a95376fc72021da42bb819480be0586aff142d011fa051b3320e7fcf3d'
US_IDX = 'c6379e78582eb7e1b794c5a58964ba8427f27b586ddef59b85e5172f38e702ed'
US_ISO = '0c9d9e391e33d01eae1a6b56c7e278af6e24ceeae03487d55b107c0391b85673'
US_CODE_END = 0x0026D130
# The player cannot run this edition yet. Identify it to explain why.
US_SUPPORTED = False
ELF_HASHES = {
    US_ELF: 'english',
    '1993a4daa9e90205ebd00d332517c5dace3d2411ba0a3952008048b98f5a6298': 'japanese',
    '53eca29e315f43f6cb63960f32d1737b2ea3f95e3954d6b7027f4054ca64954d': 'english',
    'ef2a55e961fd26f6a542a43a4bc484acee79c8c48cb55b37f30157240deef2f0': 'english',
}
AMBIGUOUS_CODE = '884dc43e73b6b497637a10870a13709115c1db5e535da86b93aff44f4f1749c7'
OTHER_ELFS = {
    'b447ee707f1f3ad36d70b4b3c2909632e69b242f6d6fcaabaa0d5a48f1c82485',
    '864fc444d9ca2a32cdccf1730a9d3f7d939ae8eafd2536a1a72c57d568578f74',
}


@dataclass(frozen=True)
class Media:
    language: str
    target_name: str
    size: int
    elf_sha256: str
    code_sha256: str
    sha256: str

    @property
    def original_us(self):
        return self.elf_sha256 == US_ELF

    @property
    def edition(self):
        if self.original_us:
            return 'Kingdom Hearts (USA)'
        return 'Final Mix (' + self.language.title() + ')'


def _read_at(f, offset, size, total):
    if offset < 0 or size < 0 or offset > total or size > total-offset:
        raise ValueError('ISO metadata extends beyond the image')
    f.seek(offset)
    result = f.read(size)
    if len(result) != size:
        raise ValueError('Short ISO metadata read')
    return result


def _both32(data, offset):
    if offset < 0 or offset+8 > len(data):
        raise ValueError('Short ISO numeric field')
    le, be = struct.unpack_from('<I', data, offset)[0], struct.unpack_from('>I', data, offset+4)[0]
    if le != be:
        raise ValueError('ISO numeric field disagrees between byte orders')
    return le


def _root(f, total):
    pvd = _read_at(f, 16*SECTOR, SECTOR, total)
    if pvd[:7] != b'\x01CD001\x01':
        raise ValueError('Expected a 2048-byte-sector ISO9660 primary descriptor')
    if pvd[156] < 34 or not (pvd[181] & 2):
        raise ValueError('Invalid ISO root directory record')
    lba, size = _both32(pvd, 158), _both32(pvd, 166)
    if not 0 < size <= 16*1024*1024:
        raise ValueError('Invalid ISO root directory size')
    raw = _read_at(f, lba*SECTOR, size, total)
    entries = {}
    at = 0
    while at < len(raw):
        n = raw[at]
        if not n:
            at = (at//SECTOR+1)*SECTOR
            continue
        if n < 34 or at+n > len(raw) or at//SECTOR != (at+n-1)//SECTOR:
            raise ValueError('Malformed ISO directory record')
        rec = raw[at:at+n]
        count = rec[32]
        if not count or 33+count > n:
            raise ValueError('Malformed ISO filename')
        if rec[33:33+count] not in (b'\0', b'\1'):
            try:
                name = rec[33:33+count].decode('ascii').upper()
            except UnicodeDecodeError:
                raise ValueError('Non-ASCII ISO filename') from None
            if name.endswith(';1'):
                name = name[:-2]
            if name in entries:
                raise ValueError('Duplicate ISO directory entry: '+name)
            entries[name] = (_both32(rec,2), _both32(rec,10), rec[25])
        at += n
    return entries


def _required(entries, name, total, maximum):
    if name not in entries:
        raise ValueError('Missing ISO file '+name)
    lba, size, flags = entries[name]
    if flags & (2 | 0x80) or not 0 < size <= maximum:
        raise ValueError('Invalid ISO file '+name)
    if lba*SECTOR > total or ((size+SECTOR-1)//SECTOR)*SECTOR > total-lba*SECTOR:
        raise ValueError('ISO file extends beyond image: '+name)
    return lba, size


def _elf_identity(raw):
    if len(raw) < 0x100 or raw[:6] != b'\x7fELF\x01\x01':
        raise ValueError('Unsupported KH1 ELF32')
    phoff = struct.unpack_from('<I',raw,28)[0]
    phsize, phcount = struct.unpack_from('<HH',raw,42)
    if phsize < 32 or phoff > len(raw) or phcount > (len(raw)-phoff)//phsize:
        raise ValueError('Malformed ELF program header table')
    loads = []
    for i in range(phcount):
        pos = phoff+i*phsize
        kind, off, va = struct.unpack_from('<III',raw,pos)
        if kind == 1:
            filesz = struct.unpack_from('<I',raw,pos+16)[0]
            loads.append((off,va,filesz))
    if len(loads) != 1:
        raise ValueError('ELF must have exactly one load segment')
    off, va, filesz = loads[0]
    elf_hash = hashlib.sha256(raw).hexdigest()
    end = US_CODE_END if elf_hash == US_ELF else CODE_END
    if va != CODE_START or off > len(raw) or filesz > len(raw)-off or filesz < end-CODE_START:
        raise ValueError('Unsupported or truncated ELF load segment')
    code_hash = hashlib.sha256(raw[off:off+end-CODE_START]).hexdigest()
    language = ELF_HASHES.get(elf_hash)
    if not language:
        if elf_hash in OTHER_ELFS:
            raise ValueError('Translation is not a supported English or Japanese image')
        if code_hash == AMBIGUOUS_CODE:
            raise ValueError('Code-only match is ambiguous between English and Portuguese patches')
        raise ValueError('Unknown KH1 executable')
    return language, elf_hash, code_hash


def validate_iso(path: Path, progress=None) -> Media:
    """Validate and hash an existing regular ISO; callback exceptions propagate."""
    path = Path(path)
    initial = path.lstat()
    if not stat.S_ISREG(initial.st_mode) or getattr(initial,'st_file_attributes',0) & 0x400:
        raise ValueError('ISO must be a regular file, not a link or device')
    flags = os.O_RDONLY | getattr(os,'O_BINARY',0) | getattr(os,'O_NOFOLLOW',0) | getattr(os,'O_NONBLOCK',0)
    fd = os.open(path, flags)
    with os.fdopen(fd, 'rb') as f:
        before = os.fstat(f.fileno())
        if not stat.S_ISREG(before.st_mode) or (before.st_dev,before.st_ino) != (initial.st_dev,initial.st_ino):
            raise ValueError('ISO changed while opening')
        total = before.st_size
        if total % SECTOR:
            raise ValueError('ISO size is not a whole number of sectors')
        entries = _root(f,total)
        boot_lba, boot_size = _required(entries,'SYSTEM.CNF',total,65536)
        executables = [s for s in ('SLPS_251.98', 'SLUS_203.70') if s in entries]
        if len(executables) != 1:
            raise ValueError('Expected exactly one supported KH1 executable (SLPS_251.98 or SLUS_203.70)')
        serial = executables[0]
        if serial == 'SLUS_203.70' and not US_SUPPORTED:
            raise ValueError('This is the original US release. This beta needs Final Mix (SLPS_251.98).')
        elf_lba, elf_size = _required(entries,serial,total,16*1024*1024)
        idx_lba, idx_size = _required(entries,'KINGDOM.IDX',total,3584*16)
        cnf = _read_at(f,boot_lba*SECTOR,boot_size,total)
        boot = re.findall(rb'(?im)^\s*BOOT2\s*=\s*cdrom0:\\' + re.escape(serial.encode('ascii')) + rb';1\s*$',cnf)
        if len(boot) != 1 or len(re.findall(rb'(?im)^\s*BOOT2\s*=',cnf)) != 1:
            raise ValueError('SYSTEM.CNF does not name the supported boot executable')
        idx = _read_at(f,idx_lba*SECTOR,idx_size,total)
        if idx_size % 16:
            raise ValueError('Malformed KINGDOM.IDX length')
        count = 0
        for pos in range(0,len(idx),16):
            _, _, sector, length = struct.unpack_from('<4I',idx,pos)
            if not sector and not length:
                break
            if (boot_lba+sector)*SECTOR > total or ((length+SECTOR-1)//SECTOR)*SECTOR > total-(boot_lba+sector)*SECTOR:
                raise ValueError('KINGDOM.IDX extent is outside the image')
            count += 1
        if not count:
            raise ValueError('KINGDOM.IDX has no content entries')
        elf = _read_at(f,elf_lba*SECTOR,elf_size,total)
        language, elf_hash, code_hash = _elf_identity(elf)
        original = serial == 'SLUS_203.70'
        if original != (elf_hash == US_ELF):
            raise ValueError('Boot executable and KH1 edition disagree')
        if original and (hashlib.sha256(idx).hexdigest() != US_IDX or count != 3198):
            raise ValueError('Unexpected US KINGDOM.IDX')
        f.seek(0)
        digest = hashlib.sha256()
        done = 0
        if progress is not None:
            progress(0,total)
        while done < total:
            amount = min(4*1024*1024,total-done)
            block = f.read(amount)
            if len(block) != amount:
                raise ValueError('Short ISO read during hashing')
            digest.update(block)
            done += amount
            if progress is not None:
                progress(done,total)
        after = os.fstat(f.fileno())
        if (before.st_size,before.st_mtime_ns,before.st_ctime_ns) != (after.st_size,after.st_mtime_ns,after.st_ctime_ns):
            raise ValueError('ISO changed during validation')
        if original and digest.hexdigest() != US_ISO:
            raise ValueError('Expected the verified, unmodified US KH1 disc image')
        target = 'kh1-us.iso' if original else 'kh1-en.iso' if language == 'english' else 'kh1.iso'
        return Media(language,target,total,elf_hash,code_hash,digest.hexdigest())


def _plain_dir(path):
    """Check every path component with lstat; never resolve symlinks."""
    path = Path(os.path.abspath(path))
    for part in reversed((path, *path.parents)):
        try:
            info = part.lstat()
        except OSError:
            return False
        if not stat.S_ISDIR(info.st_mode) or getattr(info,'st_file_attributes',0) & 0x400:
            return False
    return True


def _unescape_mount(value):
    return re.sub(r'\\([0-7]{3})',lambda m: chr(int(m.group(1),8)),value)


def _mac_mounts():
    """Return (source, mount point, filesystem) rows from /sbin/mount."""
    out = subprocess.run(['/sbin/mount'], check=True, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True).stdout
    rows = (re.fullmatch(r'(.+?) on (/.*) \(([^,()]+)[^()]*\)', line) for line in out.splitlines())
    return [m.groups() for m in rows if m]


def _candidate_mounts():
    """Return only local mounted FAT-family volumes, never network mounts."""
    if sys.platform == 'win32':
        import ctypes
        kernel = ctypes.windll.kernel32
        mask = kernel.GetLogicalDrives()
        return [Path(chr(65+i)+':\\') for i in range(26)
                if mask & (1<<i) and kernel.GetDriveTypeW(chr(65+i)+':\\') in (2,3)]
    if sys.platform.startswith('linux'):
        result = []
        try:
            with open('/proc/self/mountinfo',encoding='utf-8') as f:
                for line in f:
                    left, sep, right = line.partition(' - ')
                    a, b = left.split(), right.split()
                    if sep and len(a)>=5 and len(b)>=2 and b[0] in ('vfat','msdos'):
                        source = _unescape_mount(b[1])
                        if source.startswith('/dev/') and not source.startswith(('/dev/nbd','/dev/rbd')):
                            result.append(Path(_unescape_mount(a[4])))
        except OSError:
            pass
        return result
    if sys.platform == 'darwin':
        try:
            rows = _mac_mounts()
        except (OSError,subprocess.SubprocessError):
            return []
        return [Path(point) for source, point, kind in rows
                if source.startswith('/dev/') and kind == 'msdos']
    return []


def _has_nested_mount(root):
    # A network share mounted *under* an otherwise local card must not be
    # traversed. Inspect mount metadata before probing any child paths.
    if sys.platform == 'win32':
        return False  # Windows mount points are reparse points rejected by lstat.
    try:
        if sys.platform.startswith('linux'):
            with open('/proc/self/mountinfo',encoding='utf-8') as f:
                paths = [_unescape_mount(line.partition(' - ')[0].split()[4])
                         for line in f if len(line.partition(' - ')[0].split()) >= 5]
        elif sys.platform == 'darwin':
            paths = [point for source, point, kind in _mac_mounts()]
        else:
            return True
    except (OSError,subprocess.SubprocessError):
        return True
    parent = os.path.normcase(os.path.abspath(root)).rstrip(os.sep)+os.sep
    return any(os.path.normcase(os.path.abspath(p)).startswith(parent) for p in paths)


def _windows_volume(root):
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.windll.kernel32
    fn = kernel.GetVolumeInformationW
    fn.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
                   ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(wintypes.DWORD),
                   ctypes.POINTER(wintypes.DWORD), wintypes.LPWSTR, wintypes.DWORD]
    fn.restype = wintypes.BOOL
    serial, fs = wintypes.DWORD(), ctypes.create_unicode_buffer(64)
    if not fn(str(root), None, 0, ctypes.byref(serial), None, None, fs, len(fs)):
        raise ValueError('Could not read the card filesystem and volume serial.')
    if fs.value.upper() != 'FAT32':
        raise ValueError('The selected card must use FAT32.')
    return ('windows', serial.value, fs.value.upper())


def _posix_mount(root):
    """Return device and mount identity without opening the raw device."""
    target = os.path.normcase(os.path.abspath(root))
    if sys.platform.startswith('linux'):
        with open('/proc/self/mountinfo', encoding='utf-8') as f:
            for line in f:
                left, sep, right = line.partition(' - ')
                a, b = left.split(), right.split()
                if sep and len(a) >= 5 and len(b) >= 2 and os.path.normcase(os.path.abspath(_unescape_mount(a[4]))) == target:
                    source = _unescape_mount(b[1])
                    if b[0] != 'vfat' or not source.startswith('/dev/') or source.startswith(('/dev/nbd', '/dev/rbd')):
                        raise ValueError('The selected card must be a local FAT32 volume.')
                    return ('linux', a[0], a[2], source)
    elif sys.platform == 'darwin':
        for source, point, kind in _mac_mounts():
            if os.path.normcase(os.path.abspath(point)) == target:
                if kind != 'msdos' or not source.startswith('/dev/'):
                    raise ValueError('The selected card must be a local FAT32 volume.')
                return ('darwin', source)
    raise ValueError('Could not identify the selected mounted card.')


def _volume_identity(root):
    if sys.platform == 'win32':
        return _windows_volume(root)
    mount = _posix_mount(root)
    if mount[0] == 'linux':
        source = mount[-1]
        result = subprocess.run(['/usr/bin/lsblk', '--json', '--output', 'PATH,FSTYPE,FSVER,UUID', '--', source],
                                check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        rows = json.loads(result.stdout).get('blockdevices', [])
        matches = [r for r in rows if os.path.realpath(r.get('path') or '') == os.path.realpath(source)]
        if len(matches) != 1 or str(matches[0].get('fstype', '')).lower() != 'vfat' or str(matches[0].get('fsver', '')).upper() != 'FAT32' or not matches[0].get('uuid'):
            raise ValueError('Could not verify FAT32 and volume UUID using lsblk.')
        return (*mount, matches[0]['uuid'])
    result = subprocess.run(['/usr/sbin/diskutil', 'info', '-plist', str(root)], check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    info = plistlib.loads(result.stdout)
    description = ' '.join(str(info.get(k, '')) for k in ('FilesystemName', 'FilesystemType', 'Type (Bundle)'))
    if not re.search(r'FAT\s*32', description, re.I) or not info.get('VolumeUUID'):
        raise ValueError('Could not verify FAT32 and volume UUID using diskutil.')
    return (*mount, info['VolumeUUID'])


def card_identity(root: Path):
    """Return a hashable mounted FAT32 identity or raise without altering media.

    Requires accessible OS volume metadata; missing metadata fails closed.
    Volume identifiers can be cloned and are not a security boundary.
    """
    root = Path(os.path.abspath(root))
    norm = lambda p: os.path.normcase(os.path.abspath(p))
    if norm(root) not in {norm(p) for p in _candidate_mounts()} or _has_nested_mount(root) or not _plain_dir(root):
        raise ValueError('Select the root of a local mounted FAT32 SD card.')
    try:
        volume = _volume_identity(root)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, plistlib.InvalidFileException) as exc:
        raise ValueError('Cannot verify the card as FAT32. Check the filesystem and system disk tools: ' + str(exc)) from exc
    base = root/'Nintendo 3DS'
    if not _plain_dir(base):
        raise ValueError('The card is missing its Nintendo 3DS folder.')
    try:
        with os.scandir(base) as first:
            for id0 in first:
                if not re.fullmatch('[0-9a-fA-F]{32}',id0.name) or not _plain_dir(Path(id0.path)):
                    continue
                with os.scandir(id0.path) as second:
                    for id1 in second:
                        if re.fullmatch('[0-9a-fA-F]{32}',id1.name) and _plain_dir(Path(id1.path)):
                            before = (root.stat().st_dev, root.stat().st_ino)
                            if _volume_identity(root) != volume or (root.stat().st_dev, root.stat().st_ino) != before:
                                raise ValueError('The selected card changed while checking it.')
                            return (*volume, *before)
    except OSError:
        raise ValueError('Could not read the Nintendo 3DS folder.') from None
    raise ValueError('The card is missing its Nintendo 3DS ID folders.')


def is_card(root: Path) -> bool:
    """Recognize an initialized local FAT32 card; unknown metadata fails closed."""
    try:
        card_identity(root)
        return True
    except (ValueError, OSError, subprocess.SubprocessError):
        return False


def discover_cards() -> list[Path]:
    result = []
    seen = set()
    for root in _candidate_mounts():
        key = os.path.normcase(os.path.abspath(root))
        if key not in seen and is_card(root):
            seen.add(key)
            result.append(Path(root))
    return result
