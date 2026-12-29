# SPDX-License-Identifier: MIT
"""Desktop core tests with constructed headers and a mocked volume identity."""
import hashlib
import os
from pathlib import Path
import queue
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'setup'))
import kh1_setup as app
import kh1_setup_core as core


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sample(*, romfs=False, version=core.TITLE_VERSION, program=core.PROGRAM):
    # Inert synthetic bytes, no application code, keys or original assets.
    start, length = 0x3900, 0x4000
    data = bytearray(start + length + 0x3ac0)
    struct.pack_into('<I4xIIIIQ', data, 0, 0x2020, 0xa00, 0x350, 0xb34, 0x3ac0, length)
    data[32] = 128
    struct.pack_into('>Q', data, 0x2a40 + 0x1dc, program)
    struct.pack_into('>H', data, 0x2a40 + 0x1e6, version)
    md = 0x2dc0
    struct.pack_into('>I', data, md, 0x10004)
    info = md + 0x140
    struct.pack_into('>Q', data, info + 0x4c, program)
    struct.pack_into('>HH', data, info + 0x9c, version, 1)
    struct.pack_into('>HHQ', data, info + 0x9c8, 0, 0, length)
    struct.pack_into('<4sI', data, start + 0x100, b'NCCH', length//512)
    struct.pack_into('<Q', data, start + 0x118, program)
    struct.pack_into('<16s', data, start + 0x150, b'KTR-P-KH1T')
    struct.pack_into('<III', data, start + 0x1a0, 5, length//512 - 5, 1)
    data[start + 0x1b0] = int(romfs)
    data[md+0xb34-32:md+0xb34] = hashlib.sha256(data[start:start + length]).digest()
    return data


class SetupApp(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.cia = self.base/core.PACKAGE
        self.raw = sample()
        self.cia.write_bytes(self.raw)
        self.package = core.check_package(self.cia, sha(self.raw))
        self.iso = self.base/'sample.iso'
        self.iso.write_bytes(b'private example')
        self.disc = core.media.Media('english', 'kh1-en.iso', self.iso.stat().st_size,
                                     '0'*64, '1'*64, sha(self.iso.read_bytes()))
        self.card = self.base/'card'
        (self.card/'Nintendo 3DS').mkdir(parents=True)
        self.identity = patch.object(core.media, 'card_identity', return_value=('mock', 41))
        self.identify = self.identity.start()
        self.addCleanup(self.identity.stop)

    def test_reject_other_title_version_romfs_and_wrong_pin(self):
        for raw in (sample(romfs=True), sample(version=0x40c), sample(program=0), bytearray(0x9000)):
            self.cia.write_bytes(raw)
            with self.assertRaises(ValueError):
                core.check_package(self.cia, sha(raw))
        self.cia.write_bytes(self.raw)
        for pin in (sha(b'x'), 'bogus', ''):
            with self.assertRaises(ValueError):
                core.check_package(self.cia, pin)

    def test_review_and_readback_are_separate(self):
        phases = set()
        save = self.card/'3ds'/'kh1'/'mc0'/'sentinel'
        save.parent.mkdir(parents=True)
        save.write_bytes(b'unchanged')
        # The 0.9.0 download is still on an updating player's card.
        earlier = self.card/'cias'/'kh1-3ds.cia'
        earlier.parent.mkdir()
        earlier.write_bytes(b'published 0.9.0')
        def notify(phase, done, size):
            phases.add(phase)
            self.assertIn(phase, app.PHASES)
            self.assertLessEqual(done, size)
        pending = core.review(self.package, self.iso, self.disc, self.card, notify)
        self.assertFalse(pending.transfer.iso_path.exists())
        self.assertFalse(pending.transfer.cia_path.exists())
        self.assertIn('/3ds/kh1/kh1-en.iso', core.describe(pending)[0])
        self.assertIn('/cias/kh1-3ds-0.9.1.cia', core.describe(pending)[1])
        core.commit(pending, notify)
        self.assertTrue({'iso-verify', 'cia-verify'} <= phases)
        self.assertEqual(pending.transfer.iso_path.read_bytes(), self.iso.read_bytes())
        self.assertEqual(save.read_bytes(), b'unchanged')
        self.assertEqual(earlier.read_bytes(), b'published 0.9.0')
        again = core.review(self.package, self.iso, self.disc, self.card, notify)
        self.assertEqual(again.transfer.required_bytes, 0)

    def test_package_path_is_absolute_from_a_relative_launch(self):
        before = Path.cwd()
        try:
            os.chdir(self.base)
            package = core.check_package(Path(core.PACKAGE), sha(self.raw))
        finally:
            os.chdir(before)
        self.assertEqual(package.path, self.cia)

    def test_volume_swap_invalidates_confirmation(self):
        pending = core.review(self.package, self.iso, self.disc, self.card)
        self.identify.return_value = ('mock', 17)
        with self.assertRaisesRegex(ValueError, 'changed'):
            core.commit(pending)
        self.assertFalse((self.card/'3ds').exists())

    def test_changed_bundle_after_review_never_copies_iso(self):
        pending = core.review(self.package, self.iso, self.disc, self.card)
        self.cia.write_bytes(sample(version=0x40d))
        with self.assertRaises(ValueError):
            core.commit(pending)
        self.assertFalse((self.card/'3ds').exists())

    def test_worker_coalesces_progress_and_handles_cancel(self):
        def work(progress):
            for i in range(1001):
                progress('check', i, 1000)
            return 99
        for cancel in (False, True):
            job = app.Job(work)
            if cancel:
                job.stop.set()
            job.worker.start()
            job.worker.join(timeout=10)
            result = []
            while True:
                try:
                    result.append(job.events.get_nowait())
                except queue.Empty:
                    break
            if cancel:
                self.assertEqual(result, [('cancel', None)])
            else:
                self.assertEqual(len(result), 102)
                self.assertEqual(result[-1], ('ok', 99))
                self.assertEqual(result[-2], ('progress', ('check', 100)))

    def test_unrecognized_card_never_creates_targets(self):
        self.identify.side_effect = ValueError('No identity')
        with self.assertRaisesRegex(ValueError, 'No identity'):
            core.review(self.package, self.iso, self.disc, self.card)
        self.assertEqual([p.name for p in self.card.iterdir()], ['Nintendo 3DS'])

    def test_plain_folder_needs_no_card_and_keeps_every_other_check(self):
        self.identify.side_effect = ValueError('Not a FAT32 card')
        folder = self.base/'SD files'
        folder.mkdir()
        (folder/'notes.txt').write_bytes(b'mine')
        pending = core.review(self.package, self.iso, self.disc, folder, folder=True)
        self.assertEqual([p.name for p in folder.iterdir()], ['notes.txt'])
        core.commit(pending)
        self.assertEqual((folder/'3ds/kh1/kh1-en.iso').read_bytes(), self.iso.read_bytes())
        self.assertEqual((folder/'cias/kh1-3ds-0.9.1.cia').read_bytes(), self.raw)
        self.assertEqual((folder/'notes.txt').read_bytes(), b'mine')
        again = core.review(self.package, self.iso, self.disc, folder, folder=True)
        self.assertEqual(again.transfer.required_bytes, 0)
        # The same folder is still refused as an SD card.
        with self.assertRaisesRegex(ValueError, 'FAT32'):
            core.review(self.package, self.iso, self.disc, folder)
        (folder/'cias/kh1-3ds-0.9.1.cia').write_bytes(b'different')
        with self.assertRaises(FileExistsError):
            core.review(self.package, self.iso, self.disc, folder, folder=True)
        self.assertEqual((folder/'cias/kh1-3ds-0.9.1.cia').read_bytes(), b'different')

    def test_replaced_or_missing_folder_stops_before_writing(self):
        folder = self.base/'SD files'
        folder.mkdir()
        pending = core.review(self.package, self.iso, self.disc, folder, folder=True)
        folder.rename(self.base/'moved')
        folder.mkdir()
        with self.assertRaisesRegex(ValueError, 'changed'):
            core.commit(pending)
        self.assertEqual(list(folder.iterdir()), [])
        with self.assertRaisesRegex(ValueError, 'existing folder'):
            core.review(self.package, self.iso, self.disc, self.base/'none', folder=True)


if __name__ == '__main__':
    unittest.main()
