# SPDX-License-Identifier: MIT
"""Synthetic-only, offline setup media and mounted-card checks."""
from dataclasses import FrozenInstanceError
import hashlib
import io
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'setup'))
import kh1_media as media


def both32(n):
    return struct.pack('<I',n)+struct.pack('>I',n)


def record(name,lba,size,flags=0):
    n = len(name)
    length = 33+n+(1 if n%2 == 0 else 0)
    r = bytearray(length)
    r[0] = length
    r[2:10],r[10:18] = both32(lba),both32(size)
    r[25],r[32] = flags,n
    r[33:33+n] = name
    return bytes(r)


def fake_image(original_us=False):
    code_size = (media.US_CODE_END if original_us else media.CODE_END)-media.CODE_START
    elf = bytearray(0x100+code_size)
    elf[:6] = b'\x7fELF\x01\x01'
    struct.pack_into('<I',elf,28,52)
    struct.pack_into('<HH',elf,42,32,1)
    struct.pack_into('<III',elf,52,1,0x100,media.CODE_START)
    struct.pack_into('<I',elf,68,code_size)
    serial = b'SLUS_203.70' if original_us else b'SLPS_251.98'
    cnf = b'BOOT2 = cdrom0:\\'+serial+b';1\n'
    count = 3198 if original_us else 1
    idx = struct.pack('<4I',1,0,0,16)*count+bytes(16)
    elf_lba = 52 if original_us else 24
    sectors = elf_lba+(len(elf)+media.SECTOR-1)//media.SECTOR
    data = bytearray(sectors*media.SECTOR)
    pvd = 16*media.SECTOR
    data[pvd:pvd+7] = b'\x01CD001\x01'
    root = b''.join([record(b'\0',20,media.SECTOR,2),record(b'\1',20,media.SECTOR,2),
                     record(b'SYSTEM.CNF;1',21,len(cnf)),record(b'KINGDOM.IDX;1',22,len(idx)),
                     record(serial+b';1',elf_lba,len(elf))])
    data[pvd+156:pvd+190] = record(b'\0',20,media.SECTOR,2)
    data[20*media.SECTOR:20*media.SECTOR+len(root)] = root
    data[21*media.SECTOR:21*media.SECTOR+len(cnf)] = cnf
    data[22*media.SECTOR:22*media.SECTOR+len(idx)] = idx
    data[elf_lba*media.SECTOR:elf_lba*media.SECTOR+len(elf)] = elf
    return data,hashlib.sha256(elf).hexdigest()


class SetupMediaTests(unittest.TestCase):
    def setUp(self):
        work = ROOT/'build/terra-route'; work.mkdir(parents=True,exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=work)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root/'synthetic.iso'
        self.data,self.elf_hash = fake_image()
        self.path.write_bytes(self.data)

    def validate(self,language='japanese',progress=None):
        with patch.object(media,'ELF_HASHES',{self.elf_hash:language}):
            return media.validate_iso(self.path,progress)

    def test_original_us_is_distinct_and_validates_every_identity(self):
        data,elf = fake_image(original_us=True)
        self.path.write_bytes(data)
        idx = data[22*media.SECTOR:22*media.SECTOR+3199*16]
        whole = hashlib.sha256(data).hexdigest()
        index_hash = hashlib.sha256(idx).hexdigest()
        with patch.multiple(media,US_ELF=elf,US_IDX=index_hash,US_ISO=whole,ELF_HASHES={elf:'english'}):
            self.assertFalse(media.US_SUPPORTED)
            with self.assertRaisesRegex(ValueError,'original US release'):
                media.validate_iso(self.path)
        with patch.multiple(media,US_SUPPORTED=True,US_ELF=elf,US_IDX=index_hash,US_ISO=whole,ELF_HASHES={elf:'english'}):
            image = media.validate_iso(self.path)
            self.assertTrue(image.original_us)
            self.assertEqual(image.target_name,'kh1-us.iso')
            self.assertEqual(image.language,'english')
            self.assertEqual(image.sha256,whole)
            bad_idx = bytearray(data)
            bad_idx[22*media.SECTOR] ^= 1
            bad_boot = data.replace(b'SLUS_203.70',b'SLPS_251.98',1)
            mislabeled = data.replace(b'SLUS_203.70',b'SLPS_251.98')
            bad_padding = bytearray(data)
            bad_padding[-1] ^= 1
            for bad,reason in [(bad_idx,'KINGDOM.IDX'),(bad_boot,'SYSTEM.CNF'),
                               (mislabeled,'edition disagree'),(bad_padding,'unmodified')]:
                with self.subTest(reason=reason):
                    self.path.write_bytes(bad)
                    with self.assertRaisesRegex(ValueError,reason):
                        media.validate_iso(self.path)
            self.path.write_bytes(data[:-media.SECTOR])
            with self.assertRaises(ValueError):
                media.validate_iso(self.path)
        self.path.write_bytes(self.data)
        patched = self.validate('english')
        self.assertFalse(patched.original_us)
        self.assertEqual(patched.target_name,'kh1-en.iso')

    def test_identity_progress_and_immutable_result(self):
        updates=[]
        result=self.validate(progress=lambda n,total: updates.append((n,total)))
        self.assertEqual((result.language,result.target_name,result.size),('japanese','kh1.iso',len(self.data)))
        self.assertEqual(result.elf_sha256,self.elf_hash)
        self.assertEqual(result.sha256,hashlib.sha256(self.data).hexdigest())
        self.assertEqual(updates[0],(0,len(self.data)))
        self.assertEqual(updates[-1],(len(self.data),len(self.data)))
        self.assertEqual(updates,sorted(updates))
        self.assertEqual(self.validate('english').target_name,'kh1-en.iso')
        with self.assertRaises(FrozenInstanceError): result.language='english'

    def test_cancel_unknown_and_ambiguous(self):
        class Cancel(Exception): pass
        def stop(done,total): raise Cancel()
        with self.assertRaises(Cancel): self.validate(progress=stop)
        with self.assertRaisesRegex(ValueError,'Unknown'): media.validate_iso(self.path)
        code=hashlib.sha256(bytes(media.CODE_END-media.CODE_START)).hexdigest()
        with patch.object(media,'AMBIGUOUS_CODE',code):
            with self.assertRaisesRegex(ValueError,'ambiguous'): media.validate_iso(self.path)

    def test_short_stream_and_change_during_hash(self):
        real_fdopen=media.os.fdopen
        class ShortReader:
            def __init__(self,fd,mode): self.file=real_fdopen(fd,mode)
            def __enter__(self): return self
            def __exit__(self,*args): self.file.close()
            def fileno(self): return self.file.fileno()
            def seek(self,*args): return self.file.seek(*args)
            def read(self,size):
                data=self.file.read(size)
                return data[:-1] if self.file.tell()==size and data else data
        with patch.object(media.os,'fdopen',side_effect=ShortReader):
            with self.assertRaisesRegex(ValueError,'Short ISO read'): self.validate()
        def mutate(done,total):
            if done == 0:
                with self.path.open('ab') as f: f.write(b'x')
        with self.assertRaisesRegex(ValueError,'changed'): self.validate(progress=mutate)

    def test_malformed_disc_and_program_headers(self):
        for label,offset,value in [
            ('signature',16*2048+1,b'X'),
            ('root endian',16*2048+162,b'\xff'),
            ('boot target',21*2048+15,b'X'),
            ('index extent',22*2048+8,struct.pack('<I',0xffffffff)),
            ('ELF program offset',24*2048+28,struct.pack('<I',0xffffffff)),
            ('ELF segment size',24*2048+68,struct.pack('<I',0xffffffff)),
        ]:
            with self.subTest(label=label):
                broken=bytearray(self.data); broken[offset:offset+len(value)]=value
                self.path.write_bytes(broken)
                with self.assertRaises(ValueError): self.validate()
        self.path.write_bytes(self.data[:-2048])
        with self.assertRaises(ValueError): self.validate()

    def test_card_paths_and_deduplication(self):
        (self.root/'Nintendo 3DS'/('a'*32)/('b'*32)).mkdir(parents=True)
        with patch.object(media,'_candidate_mounts',return_value=[self.root,self.root]), \
             patch.object(media,'_has_nested_mount',return_value=False), \
             patch.object(media,'_volume_identity',return_value=('windows',123,'FAT32')):
            self.assertTrue(media.is_card(self.root))
            self.assertFalse(media.is_card(self.root/'Nintendo 3DS'))
            self.assertEqual(media.discover_cards(),[self.root])
            self.assertEqual(media.card_identity(self.root)[:3],('windows',123,'FAT32'))
            with patch.object(media,'_volume_identity',side_effect=[('windows',123,'FAT32'),('windows',456,'FAT32')]):
                with self.assertRaisesRegex(ValueError,'changed'): media.card_identity(self.root)
        link=self.root.parent/(self.root.name+'-link')
        try:
            link.symlink_to(self.root,target_is_directory=True)
        except (OSError,NotImplementedError):
            return
        self.addCleanup(link.unlink)
        with patch.object(media,'_candidate_mounts',return_value=[link]):
            self.assertFalse(media.is_card(link))

    def test_fails_closed_before_open_or_directory_scan(self):
        with patch.object(media.os,'open',side_effect=AssertionError('opened a directory')):
            with self.assertRaisesRegex(ValueError,'regular file'):
                media.validate_iso(self.root)
        with patch.object(media,'_candidate_mounts',return_value=[self.root]), \
             patch.object(media,'_has_nested_mount',return_value=True), \
             patch.object(media.os,'scandir',side_effect=AssertionError('scanned a nested mount')):
            self.assertFalse(media.is_card(self.root))

    def test_linux_mount_enumeration_excludes_network(self):
        mountinfo=('1 0 8:1 / /media/Local\\040SD rw - vfat /dev/sdb1 rw\n'
                   '2 0 0:4 / /media/Remote rw - cifs //server/share rw\n'
                   '3 0 43:0 / /media/NetBlock rw - vfat /dev/nbd0 rw\n')
        with patch.object(media.sys,'platform','linux'), patch('builtins.open',return_value=io.StringIO(mountinfo)):
            self.assertEqual(media._candidate_mounts(),[Path('/media/Local SD')])
        nested=('1 0 8:1 / /media/card rw - vfat /dev/sdb1 rw\n'
                '2 0 0:4 / /media/card/Nintendo\\0403DS rw - cifs //remote/share rw\n')
        with patch.object(media.sys,'platform','linux'), patch('builtins.open',return_value=io.StringIO(nested)):
            self.assertTrue(media._has_nested_mount('/media/card'))

    def test_windows_and_macos_mount_filters(self):
        import ctypes
        class Kernel:
            def GetLogicalDrives(self): return (1<<2)|(1<<3)|(1<<25)
            def GetDriveTypeW(self,root): return {'C:\\':3,'D:\\':2,'Z:\\':4}[root]
        class WinDLL: kernel32=Kernel()
        with patch.object(media.sys,'platform','win32'), patch.object(ctypes,'windll',WinDLL(),create=True):
            self.assertEqual([str(p) for p in media._candidate_mounts()],['C:\\','D:\\'])
        output=('/dev/disk3s1s1 on / (apfs, sealed, local, read-only, journaled)\n'
                '/dev/disk4s1 on /Volumes/Local SD on (2) (msdos, local, nodev, nosuid, noowners)\n'
                '//guest@host/share on /Volumes/Net (smbfs, nodev, nosuid)\n')
        class Result: stdout=output
        with patch.object(media.sys,'platform','darwin'), patch.object(media.subprocess,'run',return_value=Result()):
            self.assertEqual(media._candidate_mounts(),[Path('/Volumes/Local SD on (2)')])

    def test_linux_volume_metadata_is_fat32_and_hashable(self):
        import json
        class Result:
            stdout=json.dumps({'blockdevices':[{'path':'/dev/sdb1','fstype':'vfat','fsver':'FAT32','uuid':'ABCD-1234'}]})
        with patch.object(media.sys,'platform','linux'), \
             patch.object(media,'_posix_mount',return_value=('linux','77','8:1','/dev/sdb1')), \
             patch.object(media.subprocess,'run',return_value=Result()):
            ident=media._volume_identity(self.root)
            self.assertEqual(ident,('linux','77','8:1','/dev/sdb1','ABCD-1234'))
            hash(ident)
            Result.stdout=json.dumps({'blockdevices':[{'path':'/dev/sdb1','fstype':'vfat','fsver':'FAT16','uuid':'ABCD-1234'}]})
            with self.assertRaisesRegex(ValueError,'FAT32'): media._volume_identity(self.root)

    def test_windows_volume_serial_and_filesystem(self):
        import ctypes
        from ctypes import wintypes
        class GetVolume:
            filesystem='FAT32'
            def __call__(self, root, label, label_size, serial, max_component, flags, fs, fs_size):
                ctypes.cast(serial,ctypes.POINTER(wintypes.DWORD)).contents.value=0x1234ABCD
                fs.value=self.filesystem
                return True
        call=GetVolume()
        class Kernel: GetVolumeInformationW=call
        class DLL: kernel32=Kernel()
        with patch.object(ctypes,'windll',DLL(),create=True):
            self.assertEqual(media._windows_volume('D:\\'),('windows',0x1234ABCD,'FAT32'))
            call.filesystem='NTFS'
            with self.assertRaisesRegex(ValueError,'FAT32'): media._windows_volume('D:\\')

    def test_macos_fat32_volume_metadata(self):
        import plistlib
        class Result:
            stdout=plistlib.dumps({'FilesystemName':'MS-DOS (FAT32)','VolumeUUID':'mock-uuid'})
        with patch.object(media.sys,'platform','darwin'), \
             patch.object(media,'_posix_mount',return_value=('darwin','/dev/disk4s1')), \
             patch.object(media.subprocess,'run',return_value=Result()):
            self.assertEqual(media._volume_identity(self.root),('darwin','/dev/disk4s1','mock-uuid'))
            Result.stdout=plistlib.dumps({'FilesystemName':'ExFAT','VolumeUUID':'mock-uuid'})
            with self.assertRaisesRegex(ValueError,'FAT32'): media._volume_identity(self.root)


if __name__ == '__main__':
    unittest.main()
