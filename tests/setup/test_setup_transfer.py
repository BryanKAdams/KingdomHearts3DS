# SPDX-License-Identifier: MIT
"""Synthetic host tests; never accesses a real SD card or user saves."""
import hashlib
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('kh1_transfer', ROOT / 'setup/kh1_transfer.py')
transfer = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = transfer
spec.loader.exec_module(transfer)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class TransferTest(unittest.TestCase):
    def setUp(self):
        work = ROOT / 'build/terra-route'
        work.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='transfer-', dir=work)
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / 'sd'
        self.root.mkdir()
        self.iso = self.base / 'input.iso'
        self.cia = self.base / 'input.cia'
        self.iso_data = b'synthetic iso' * 500
        self.cia_data = b'synthetic cia' * 200
        self.iso.write_bytes(self.iso_data)
        self.cia.write_bytes(self.cia_data)
        self.save = self.root / '3ds/kh1/mc0/canary'
        self.save.parent.mkdir(parents=True)
        self.save.write_bytes(b'untouched save canary')

    def make_plan(self):
        return transfer.plan(self.root, self.iso, 'kh1-en.iso', sha(self.iso_data),
                             self.cia, sha(self.cia_data))

    def japanese_plan(self):
        return transfer.plan(self.root, self.iso, 'kh1.iso', sha(self.iso_data),
                             self.cia, sha(self.cia_data))

    def test_japanese_refuses_existing_english_before_any_write(self):
        for name in ('kh1-en.iso','KH1-EN.ISO'):
            with self.subTest(name=name):
                english=self.root/'3ds/kh1'/name
                english.write_bytes(b'keep existing English')
                with self.assertRaises(FileExistsError):
                    self.japanese_plan()
                self.assertFalse((self.root/'3ds/kh1/kh1.iso').exists())
                self.assertFalse((self.root/'cias').exists())
                self.assertEqual(english.read_bytes(),b'keep existing English')
                english.unlink()

    def test_english_added_after_plan_blocks_install(self):
        p=self.japanese_plan()
        english=self.root/'3ds/kh1/KH1-EN.ISO'
        english.write_bytes(b'existing')
        with self.assertRaises(FileExistsError): transfer.install(p)
        self.assertFalse(p.iso_path.exists())
        self.assertFalse(p.cia_path.exists())
        self.assertFalse((self.root/'cias').exists())
        self.assertEqual(english.read_bytes(),b'existing')

    def test_english_added_during_copy_prevents_publication(self):
        p=self.japanese_plan()
        english=self.root/'3ds/kh1/kh1-en.iso'
        def add_conflict(phase,done,total):
            if phase == 'iso-verify': english.write_bytes(b'newly added')
        with self.assertRaises(FileExistsError): transfer.install(p,add_conflict)
        self.assertFalse(p.iso_path.exists())
        self.assertFalse(p.cia_path.exists())
        self.assertEqual(english.read_bytes(),b'newly added')
        self.assertEqual(list(p.iso_path.parent.glob('.kh1-transfer-*')),[])

    def test_case_aliases_cannot_shadow_destination(self):
        aliases=[(self.root/'3ds/kh1','KH1-EN.ISO'),(self.root,'CIAS')]
        for parent,name in aliases:
            with self.subTest(name=name):
                target=parent/name
                if name=='CIAS': target.mkdir()
                else: target.write_bytes(b'other')
                with self.assertRaises(FileExistsError): self.make_plan()
                if target.is_dir(): target.rmdir()
                else: target.unlink()

    def test_preferred_name_directory_or_link_is_conflict(self):
        preferred=self.root/'3ds/kh1/kh1-en.iso'
        preferred.mkdir()
        with self.assertRaises(FileExistsError): self.japanese_plan()
        preferred.rmdir()
        try:
            preferred.symlink_to(self.base/'missing')
        except (OSError,NotImplementedError):
            return
        with self.assertRaises((FileExistsError,ValueError)): self.japanese_plan()
        preferred.unlink()

    def test_preferred_name_reparse_rejected(self):
        preferred=self.root/'3ds/kh1/kh1-en.iso'
        preferred.write_bytes(b'existing')
        real_lstat=Path.lstat
        def fake_lstat(path):
            info=real_lstat(path)
            if path==preferred:
                return SimpleNamespace(st_mode=info.st_mode,st_file_attributes=0x400)
            return info
        with mock.patch.object(Path,'lstat',fake_lstat):
            with self.assertRaisesRegex(ValueError,'reparse point'): self.japanese_plan()
        self.assertEqual(preferred.read_bytes(),b'existing')

    def test_short_write_cleans_temp_and_does_not_publish(self):
        p=self.make_plan()
        real=transfer.os.fdopen
        class ShortWriter:
            def __init__(self,fd,mode): self.file=real(fd,mode)
            def __enter__(self): return self
            def __exit__(self,*args): self.file.close()
            def write(self,data): return len(data)-1
        with mock.patch.object(transfer.os,'fdopen',side_effect=ShortWriter):
            with self.assertRaisesRegex(IOError,'Short staged write'): transfer.install(p)
        self.assertFalse(p.iso_path.exists())
        self.assertEqual(list(p.iso_path.parent.glob('.kh1-transfer-*')),[])

    def test_us_and_final_mix_can_coexist_without_touching_either_card(self):
        folder = self.root / '3ds/kh1'
        us_save = folder / 'mc0-us/canary'
        us_save.parent.mkdir()
        us_save.write_bytes(b'original game save')
        fm = folder / 'kh1-en.iso'
        fm.write_bytes(b'old Final Mix')
        def us_plan():
            return transfer.plan(self.root,self.iso,'kh1-us.iso',sha(self.iso_data),
                                 self.cia,sha(self.cia_data))
        plan = us_plan()
        self.assertEqual(plan.iso_path,folder/'kh1-us.iso')
        transfer.install(plan)
        self.assertEqual(plan.iso_path.read_bytes(),self.iso_data)
        self.assertEqual(us_plan().required_bytes,0)
        self.assertEqual(fm.read_bytes(),b'old Final Mix')
        self.assertEqual(us_save.read_bytes(),b'original game save')
        self.assertEqual(self.save.read_bytes(),b'untouched save canary')

    def test_success_and_identical_skip(self):
        p = self.make_plan()
        self.assertEqual(p.required_bytes, len(self.iso_data) + len(self.cia_data))
        self.assertFalse(p.iso_exists)
        events = []
        transfer.install(p, lambda *args: events.append(args))
        self.assertEqual(p.iso_path.read_bytes(), self.iso_data)
        self.assertEqual(p.cia_path.read_bytes(), self.cia_data)
        self.assertEqual(self.save.read_bytes(), b'untouched save canary')
        self.assertEqual({e[0] for e in events}, {'iso-copy', 'iso-verify', 'cia-copy', 'cia-verify'})
        p2 = self.make_plan()
        self.assertTrue(p2.iso_exists and p2.cia_exists)
        self.assertEqual(p2.required_bytes, 0)
        events.clear()
        transfer.install(p2, lambda *args: events.append(args))
        self.assertEqual({e[0] for e in events}, {'install-iso-existing', 'install-cia-existing'})

    def test_cancel_before_publication_cleans_staging(self):
        p = self.make_plan()
        def cancel(phase, done, total):
            if phase == 'iso-verify':
                raise RuntimeError('cancelled')
        with self.assertRaisesRegex(RuntimeError, 'cancelled'):
            transfer.install(p, cancel)
        self.assertFalse(p.iso_path.exists())
        self.assertFalse(p.cia_path.exists())
        self.assertEqual(list(p.iso_path.parent.glob('.kh1-transfer-*')), [])
        self.assertEqual(self.save.read_bytes(), b'untouched save canary')

    def test_different_target_and_source_change_fail(self):
        p = self.make_plan()
        p.iso_path.write_bytes(b'pre-existing other data')
        with self.assertRaises(FileExistsError):
            transfer.install(p)
        self.assertEqual(p.iso_path.read_bytes(), b'pre-existing other data')
        p.iso_path.unlink()
        self.iso.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed during transfer'):
            transfer.install(p)
        self.assertFalse(p.iso_path.exists())

    def test_collision_does_not_replace(self):
        p = self.make_plan()
        real_rename = transfer._rename_no_replace
        def collision(src, dst):
            dst.write_bytes(b'collision')
            real_rename(src, dst)
        with mock.patch.object(transfer, '_rename_no_replace', side_effect=collision):
            with self.assertRaises(OSError):
                transfer.install(p)
        self.assertEqual(p.iso_path.read_bytes(), b'collision')
        self.assertEqual(list(p.iso_path.parent.glob('.kh1-transfer-*')), [])

    def test_invalid_name_capacity_and_digest(self):
        for name in ('../kh1.iso', 'KH1.ISO', 'mc0'):
            with self.assertRaises(ValueError):
                transfer.plan(self.root, self.iso, name, sha(self.iso_data), self.cia, sha(self.cia_data))
        with self.assertRaises(ValueError):
            transfer.plan(self.root, self.iso, 'kh1.iso', 'wrong', self.cia, sha(self.cia_data))
        p = self.make_plan()
        usage = type('Usage', (), {'free': 0})()
        with mock.patch.object(transfer.shutil, 'disk_usage', return_value=usage):
            with self.assertRaises(OSError):
                transfer.install(p)
        self.assertFalse(p.iso_path.exists())
        with mock.patch.object(transfer, 'FAT32_MAX', 1):
            with self.assertRaisesRegex(ValueError, 'FAT32'):
                self.make_plan()

    def test_plan_progress_can_cancel(self):
        def cancel(phase, done, total):
            self.assertEqual(phase, 'plan-iso-source')
            raise RuntimeError('cancel planning')
        with self.assertRaisesRegex(RuntimeError, 'cancel planning'):
            transfer.plan(self.root, self.iso, 'kh1.iso', sha(self.iso_data),
                          self.cia, sha(self.cia_data), cancel)
        self.assertEqual(self.save.read_bytes(), b'untouched save canary')

    def test_cancel_second_file_keeps_only_completed_first(self):
        p = self.make_plan()
        def cancel(phase, done, total):
            if phase == 'cia-copy':
                raise RuntimeError('cancel second')
        with self.assertRaisesRegex(RuntimeError, 'cancel second'):
            transfer.install(p, cancel)
        self.assertEqual(p.iso_path.read_bytes(), self.iso_data)
        self.assertFalse(p.cia_path.exists())
        self.assertEqual(list(p.cia_path.parent.glob('.kh1-transfer-*')), [])
        self.assertEqual(self.save.read_bytes(), b'untouched save canary')

    def test_changed_card_before_publish_stops_without_target(self):
        p = self.make_plan()
        calls = []
        def check():
            calls.append(1)
            if len(calls) > 1:
                raise ValueError('card changed')
        with self.assertRaisesRegex(ValueError, 'card changed'):
            transfer.install(p, check_card=check)
        self.assertFalse(p.iso_path.exists())
        self.assertFalse(p.cia_path.exists())
        # The identity is unknown, so do not unlink a same-named file on a
        # different card. The original card may retain its hidden staging file.
        self.assertEqual(len(list(p.iso_path.parent.glob('.kh1-transfer-*'))), 1)
        self.assertEqual(self.save.read_bytes(), b'untouched save canary')

    def test_reparse_attribute_rejected(self):
        real_lstat = Path.lstat
        def fake_lstat(path):
            info = real_lstat(path)
            if path == self.root:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
            return info
        with mock.patch.object(Path, 'lstat', fake_lstat):
            with self.assertRaisesRegex(ValueError, 'reparse point'):
                self.make_plan()

    def test_symlink_rejected(self):
        link = self.base / 'link'
        try:
            link.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Creating symlinks unavailable')
        with self.assertRaisesRegex(ValueError, 'Symbolic link'):
            transfer.plan(link, self.iso, 'kh1.iso', sha(self.iso_data), self.cia, sha(self.cia_data))


if __name__ == '__main__':
    unittest.main()
