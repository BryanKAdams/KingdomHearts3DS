# SPDX-License-Identifier: MIT
"""Check an extracted Setup against a real mounted FAT32 volume and a plain folder.

usage: check_portable.py APP CARD WORK   (run with the bundled Python)
The disc image is synthetic, so only its layout check is replaced.
"""
import hashlib
from pathlib import Path
import sys
import time
from unittest import mock

app_dir, card, work = (Path(x) for x in sys.argv[1:4])
sys.path.insert(0, str(app_dir))
import tkinter as tk
import kh1_setup as app
import kh1_setup_core as core

assert Path(app.__file__).parent == app_dir
data = bytes(range(256)) * 40000
iso = work / 'synthetic.iso'
iso.write_bytes(data)
digest = hashlib.sha256(data).hexdigest()
disc = core.media.Media('english', 'kh1-en.iso', len(data), '0' * 64, '1' * 64, digest)
package = app.load_package()

assert not core.media.is_card(card), 'A volume without console folders was accepted'
(card / 'Nintendo 3DS' / ('a' * 32) / ('b' * 32)).mkdir(parents=True)
save = card / '3ds/kh1/mc0/save'
save.parent.mkdir(parents=True)
save.write_bytes(b'keep me')
old = card / 'cias/kh1-3ds.cia'
old.parent.mkdir()
old.write_bytes(b'0.9.0')
found = core.media.discover_cards()
print('Cards found', found, core.media.card_identity(card))
assert [p.resolve() for p in found] == [card.resolve()]


def drive(select):
    """Work the actual window with only its native dialogs replaced."""
    root = tk.Tk()
    said = []
    window = app.Window(root, package)

    def wait():
        end = time.monotonic() + 60
        while window.job and time.monotonic() < end:
            root.update()
            time.sleep(.01)
        root.update()
        assert window.job is None
    window.dialog, window.messages = mock.Mock(), mock.Mock()
    window.dialog.askopenfilename.return_value = str(iso if not work.joinpath('linked home').exists() else work / 'linked home' / iso.name)
    window.messages.askokcancel.side_effect = lambda title, text, **k: said.append(title) or True
    window.messages.showinfo.side_effect = lambda title, text, **k: said.append(title)
    window.messages.showerror.side_effect = lambda title, text, **k: said.append('ERROR ' + text)
    wait()
    with mock.patch.object(core.media, 'validate_iso', return_value=disc):
        window.choose()
        wait()
        select(window)
        wait()
        window.review()
        wait()
    size = root.winfo_width(), root.winfo_height()
    root.destroy()
    print(said, size)
    return said


def check(root):
    assert (root / '3ds/kh1/kh1-en.iso').read_bytes() == data
    assert (root / 'cias' / core.transfer.CIA_NAME).read_bytes() == package.path.read_bytes()
    assert not list(root.rglob('*.tmp'))


def pick_card(window):
    assert window.cards and window.drive.current() == 0


assert drive(pick_card) == ['Copy to this SD card?', 'SD card ready']
check(card)
assert drive(pick_card) == ['SD card ready'], 'A second run must not write'
folder = work / 'SD files'
folder.mkdir()
linked = work / 'linked home'  # Some systems reach the home folder through a link
linked.symlink_to(work, target_is_directory=True)


def pick_folder(window):
    window.dialog.askdirectory.return_value = str(linked / folder.name)
    window.browse_for_folder()


assert drive(pick_folder) == ['Save to this folder?', 'Folder ready']
check(folder)
(card / 'cias' / core.transfer.CIA_NAME).write_bytes(b'different')
said = drive(pick_card)
assert len(said) == 1 and said[0].startswith('ERROR'), said
assert (card / 'cias' / core.transfer.CIA_NAME).read_bytes() == b'different'
assert save.read_bytes() == b'keep me' and old.read_bytes() == b'0.9.0'
for wrong in map(Path, sys.argv[4:]):  # Other filesystems, with console folders
    (wrong / 'Nintendo 3DS' / ('a' * 32) / ('b' * 32)).mkdir(parents=True)
    try:
        core.media.card_identity(wrong)
    except ValueError as reason:
        print('Refused', wrong, reason)
    else:
        raise AssertionError('Accepted ' + str(wrong))
print('PASS', sys.platform, sys.version.split()[0], 'Tk', tk.TkVersion)
