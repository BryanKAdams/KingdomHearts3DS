# SPDX-License-Identifier: MIT
"""Double-click SD setup. All long reads and card operations stay off the UI thread."""
from __future__ import annotations

from pathlib import Path
import queue
import sys
from threading import Event, Thread

import kh1_media as media
import kh1_setup_core as core

NAVY = '#101a2b'
CARD = '#1a2a41'
INPUT = '#0f1a2f'
GOLD = '#f1cf8c'
WHITE = '#f5f7ff'
MUTED = '#b4c4db'
TEAL = '#8ce3cc'
ERROR = '#ffb9b0'
BUNDLE = Path(__file__).resolve().parent
PHASES = {
    'scan': 'Looking for a Nintendo 3DS card',
    'check': 'Reading your ISO',
    'plan-iso-source': 'Rechecking your ISO',
    'plan-cia-source': 'Checking the bundled CIA',
    'plan-iso-existing': 'Comparing the existing ISO',
    'plan-cia-existing': 'Comparing the existing CIA',
    'install-iso-existing': 'Checking the ISO on the card',
    'install-cia-existing': 'Checking the CIA on the card',
    'iso-copy': 'Copying the ISO',
    'iso-verify': 'Reading back the ISO',
    'cia-copy': 'Copying the CIA',
    'cia-verify': 'Reading back the CIA',
}


class Cancelled(Exception):
    pass


class Job:
    def __init__(self, operation):
        self.events = queue.SimpleQueue()
        self.stop = Event()
        self.pending = None
        self.worker = Thread(target=self._run, args=(operation,), daemon=False)

    def progress(self, phase, done, total):
        if self.stop.is_set():
            raise Cancelled
        state = phase, min(100, int(done * 100 // max(1, total)))
        if self.pending != state:
            self.pending = state
            self.events.put(('progress', state))

    def _run(self, operation):
        try:
            result = operation(self.progress)
        except Cancelled:
            self.events.put(('cancel', None))
        except Exception as exc:
            self.events.put(('error', str(exc) or type(exc).__name__))
        else:
            self.events.put(('ok', result))


def load_package():
    try:
        import package_id
    except ImportError:
        raise ValueError('Open Setup from a complete bundle that includes its verified CIA.') from None
    return core.check_package(BUNDLE / core.PACKAGE, package_id.SHA256,
                              expected_version=getattr(package_id, "VERSION", core.VERSION),
                              expected_title_version=getattr(package_id, "TITLE_VERSION", core.TITLE_VERSION))


def ellipsis(text, limit=59):
    if len(text) <= limit:
        return text
    return text[:limit//3] + '…' + text[-(limit - limit//3 - 1):]


def chosen(path):
    """Follow links above a picked item, such as /home on some Linux systems.

    Everything below the chosen destination is still checked for links.
    """
    path = Path(path)
    return path if sys.platform == 'win32' else path.resolve()


class Window:
    def __init__(self, root, package, *, preview=False):
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        from tkinter.font import nametofont

        self.root, self.package = root, package
        self.preview = preview
        self.dialog, self.messages = filedialog, messagebox
        self.job = None
        self.disc = self.iso = None
        self.cards = []
        self.folder = False
        root.title('Kingdom Hearts Final Mix   ·   SD card setup')
        root.configure(background=NAVY)
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        default = nametofont('TkDefaultFont').actual()['family']
        if sys.platform == 'win32':
            default = 'Segoe UI'
        regular = (default, 10)
        small = (default, 9)
        bold = (default, 10, 'bold')
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('TButton', borderwidth=0, background='#314766', foreground=WHITE,
                        font=bold, padding=(14, 8), focuscolor=GOLD, focusthickness=1)
        style.map('TButton', background=[('disabled', '#23344c'), ('pressed', '#465a72'),
                                        ('active', '#405978')], foreground=[('disabled', '#879ab6')])
        style.configure('Go.TButton', background=GOLD, foreground=NAVY, padding=(20, 10),
                        focuscolor=NAVY)
        style.map('Go.TButton', background=[('disabled', '#2d405c'), ('pressed', '#d5b374'),
                                           ('active', '#ffe4b6')], foreground=[('disabled', '#aabbcf')])
        style.configure('TCombobox', padding=(8, 6), arrowcolor=GOLD, arrowsize=14, borderwidth=0,
                        selectforeground=WHITE, selectbackground=INPUT, fieldbackground=INPUT)
        style.map('TCombobox', fieldbackground=[('readonly', INPUT), ('disabled', INPUT)],
                  foreground=[('readonly', WHITE), ('disabled', MUTED)],
                  background=[('readonly', INPUT), ('disabled', INPUT)])
        style.configure('Horizontal.TProgressbar', thickness=7, background=TEAL,
                        borderwidth=0, troughcolor='#324664')
        root.option_add('*TCombobox*Listbox.background', INPUT)
        root.option_add('*TCombobox*Listbox.foreground', WHITE)
        root.option_add('*TCombobox*Listbox.font', regular)

        def frame(parent, color=NAVY, **args):
            return tk.Frame(parent, bg=color, **args)

        def label(parent, text, font=regular, fg=WHITE, **opts):
            return tk.Label(parent, text=text, font=font, fg=fg, bg=parent['background'],
                            anchor='w', justify='left', **opts)

        view = tk.Canvas(root, bg=NAVY, borderwidth=0, highlightthickness=0)
        view.grid(row=0, column=0, sticky='nsew')
        scroll_y = ttk.Scrollbar(root, orient='vertical', command=view.yview)
        scroll_x = ttk.Scrollbar(root, orient='horizontal', command=view.xview)
        view.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        body = frame(view, padx=26, pady=23)
        item = view.create_window(0, 0, window=body, anchor='nw')
        def resize(event=None):
            w, h = body.winfo_reqwidth(), body.winfo_reqheight()
            cw = view.winfo_width()
            view.itemconfigure(item, width=max(w, cw))
            view.configure(scrollregion=(0, 0, max(w, cw), h))
            # Compare with the window: a visible bar must not cause the other one.
            if h > root.winfo_height():
                scroll_y.grid(row=0, column=1, sticky='ns')
            else:
                scroll_y.grid_remove()
            if w > root.winfo_width():
                scroll_x.grid(row=1, column=0, sticky='ew')
            else:
                scroll_x.grid_remove()
        view.bind('<Configure>', resize)
        body.bind('<Configure>', resize)
        root.bind('<MouseWheel>', lambda e: view.yview_scroll(-3 if e.delta > 0 else 3, 'units'))
        root.bind('<Button-4>', lambda e: view.yview_scroll(-3, 'units'))
        root.bind('<Button-5>', lambda e: view.yview_scroll(3, 'units'))
        body.columnconfigure(0, weight=1)
        header = frame(body)
        header.grid(row=0, column=0, sticky='ew', pady=(0, 20))
        header.columnconfigure(1, weight=1)
        self.icon = tk.PhotoImage(file=str(BUNDLE / 'icon.png'))
        root.iconphoto(True, self.icon)
        tk.Label(header, image=self.icon, bg=NAVY).grid(row=0, column=0, rowspan=2, padx=(0, 15))
        label(header, 'KINGDOM HEARTS FINAL MIX    /    NEW NINTENDO 3DS', small, GOLD).grid(row=0, column=1, sticky='sw')
        label(header, 'Set up your SD card', (default, 20, 'bold')).grid(row=1, column=1, sticky='nw')
        label(header, 'BETA   ' + self.package.version, small, MUTED).grid(row=0, column=2, rowspan=2, sticky='e')

        def section(row, number, heading):
            f = frame(body, CARD, padx=18, pady=14)
            f.grid(row=row, column=0, sticky='ew', pady=(0, 10))
            f.columnconfigure(1, weight=1)
            label(f, number, bold, GOLD).grid(row=0, column=0, padx=(0, 12), sticky='w')
            label(f, heading, (default, 12, 'bold')).grid(row=0, column=1, sticky='w')
            return f

        source = section(1, '01', 'Your Final Mix ISO')
        self.filename = label(source, 'Select a disc image from your computer.', regular, MUTED)
        self.filename.grid(row=1, column=1, sticky='w', pady=(4, 0))
        self.disc_info = label(source, 'SLPS_251.98   ·   Japanese or supported English patch', small, MUTED)
        self.disc_info.grid(row=2, column=1, sticky='w')
        self.pick = ttk.Button(source, text='Choose ISO…', command=self.choose)
        self.pick.grid(row=0, column=2, rowspan=3, sticky='e', padx=(20, 0))
        target = section(2, '02', 'SD card or folder')
        self.drive = ttk.Combobox(target, state='readonly', font=regular, width=33)
        self.drive.grid(row=1, column=1, sticky='ew', pady=(8, 5))
        self.drive.bind('<<ComboboxSelected>>', lambda event: self.changed())
        self.card_info = label(target, 'Use the root of a card initialized in your 3DS.', small, MUTED)
        self.card_info.grid(row=2, column=1, sticky='w')
        self.to_folder = ttk.Button(target, text='Save to a folder…', command=self.browse_for_folder)
        self.to_folder.grid(row=2, column=2, sticky='ew', padx=(12, 0), pady=(8, 0))
        actions = frame(target, CARD)
        actions.grid(row=1, column=2, sticky='e', padx=(12, 0))
        self.rescan = ttk.Button(actions, text='Refresh', command=self.scan)
        self.rescan.pack(side='left')
        self.browse = ttk.Button(actions, text='Browse…', command=self.browse_for_card)
        self.browse.pack(side='left', padx=(8, 0))
        info = frame(body, padx=3)
        info.grid(row=3, column=0, sticky='ew', pady=(8, 12))
        self.summary = label(info, '', bold)
        self.summary.pack(anchor='w')
        label(info, 'Setup copies /cias/' + core.transfer.CIA_NAME + ' and leaves /3ds/kh1/mc0/ saves alone.', regular, MUTED).pack(anchor='w')
        label(info, 'Matching files stay in place. Setup stops if a file differs.', small, MUTED).pack(anchor='w')
        self.bar = ttk.Progressbar(body, maximum=100)
        self.bar.grid(row=4, column=0, sticky='ew', pady=(6, 8))
        self.status = label(body, '', regular, TEAL)
        self.status.grid(row=5, column=0, sticky='w')
        footer = frame(body)
        footer.grid(row=6, column=0, sticky='ew', pady=(16, 0))
        label(footer, 'BryanKAdamsTV    ·    CIA verified    ·    ' + core.human_bytes(package.size), small, MUTED).pack(side='left')
        self.go = ttk.Button(footer, style='Go.TButton', text='Review copy', command=self.review)
        self.go.pack(side='right')
        self.cancel = ttk.Button(footer, text='Close', command=self.close)
        self.cancel.pack(side='right', padx=10)
        self.changed()
        root.update_idletasks()
        width = max(body.winfo_reqwidth(), int(690 * root.winfo_fpixels('1i') / 96))
        height = body.winfo_reqheight()
        root.geometry(f'{min(width, root.winfo_screenwidth()-32)}x{min(height, root.winfo_screenheight()-100)}')
        root.minsize(380, 285)
        root.resizable(True, True)
        root.bind('<Escape>', lambda event: self.close())
        if preview:
            self.found([])
        else:
            self.scan()

    def controls(self):
        busy = self.job is not None
        for button in (self.pick, self.rescan, self.browse, self.to_folder):
            button.configure(state='disabled' if busy or self.preview else 'normal')
        self.drive.configure(state='disabled' if busy or self.preview or not self.cards else 'readonly')
        enabled = self.disc is not None and self.drive.current() >= 0 and not busy and not self.preview
        self.go.configure(state='normal' if enabled else 'disabled')
        self.cancel.configure(text='Cancel' if busy else 'Close', state='normal')

    def changed(self):
        self.bar['value'] = 0
        name = self.disc.target_name if self.disc else '…'
        self.summary.configure(text='Game file    /3ds/kh1/' + name)
        self.set_status('Ready to review the copy.' if self.disc and self.drive.current() >= 0 else
                        'Choose your ISO and a destination to continue.', MUTED)
        self.controls()

    def set_status(self, text, color=TEAL):
        self.status.configure(text=ellipsis(text, 76), fg=color)

    def start(self, text, operation, callback):
        if self.job:
            return
        self.bar['value'] = 0
        self.set_status(text)
        self.job = Job(operation)
        self.controls()
        self.job.worker.start()
        self.root.after(30, self.poll, callback)

    def poll(self, callback):
        while True:
            try:
                kind, result = self.job.events.get_nowait()
            except queue.Empty:
                self.root.after(30, self.poll, callback)
                return
            if kind == 'progress':
                if not self.job.stop.is_set():
                    phase, value = result
                    self.set_status(f'{PHASES[phase]}   ·   {value}%')
                    self.bar['value'] = value
                continue
            self.job = None
            self.controls()
            if kind == 'error':
                self.bar['value'] = 0
                self.set_status('Setup stopped. Check the details and try again.', ERROR)
                self.messages.showerror('Setup stopped', result, parent=self.root)
            elif kind == 'cancel':
                self.bar['value'] = 0
                self.set_status('Cancelled. Any files already verified and copied were kept.', MUTED)
            else:
                self.bar['value'] = 100
                callback(result)
            return

    def close(self):
        if self.job is None:
            self.root.destroy()
            return
        self.job.stop.set()
        self.cancel.configure(state='disabled')
        self.set_status('Cancelling safely. Leave the drive connected.')

    def choose(self):
        if self.preview:
            return
        iso = self.dialog.askopenfilename(parent=self.root, title='Choose your Final Mix ISO',
                                          filetypes=(('Disc image', '*.iso'), ('All files', '*')))
        if not iso:
            return
        self.disc = None
        self.iso = chosen(iso)
        self.filename.configure(text=ellipsis(self.iso.name, 47), fg=WHITE)
        self.disc_info.configure(text='Choose a supported, uncompressed disc image.', fg=MUTED)
        self.changed()
        path = self.iso
        self.start('Checking the disc layout…',
                   lambda progress: media.validate_iso(path, lambda n, total: progress('check', n, total)),
                   self.checked)

    def checked(self, disc):
        self.disc = disc
        self.disc_info.configure(text=disc.edition + '   ·   ' + core.human_bytes(disc.size) +
                                 '   ·   verified', fg=TEAL)
        self.changed()

    def scan(self):
        if self.preview:
            return
        self.drive.set('')
        self.cards = []
        self.drive.configure(values=())
        def discover(progress):
            progress('scan', 0, 1)
            cards = media.discover_cards()
            progress('scan', 1, 1)
            return cards
        self.start('Looking for a Nintendo 3DS card…', discover, self.found)

    def browse_for_card(self):
        if self.preview:
            return
        directory = self.dialog.askdirectory(parent=self.root, mustexist=True, title='Select the root of your SD card')
        if directory:
            root = chosen(directory)
            def verify(progress):
                progress('scan', 0, 1)
                media.card_identity(root)
                progress('scan', 1, 1)
                return [root]
            self.start('Checking this card…', verify, self.found)

    def browse_for_folder(self):
        if self.preview:
            return
        directory = self.dialog.askdirectory(parent=self.root, mustexist=True,
                                             title='Choose a folder for the SD card files')
        if directory:
            root = chosen(directory)
            def verify(progress):
                progress('scan', 0, 1)
                core._folder_id(root)
                progress('scan', 1, 1)
                return [root]
            self.start('Checking this folder…', verify, lambda roots: self.found(roots, folder=True))

    def found(self, cards, folder=False):
        self.cards = cards
        self.folder = folder
        self.drive.configure(values=[str(card) for card in cards])
        self.drive.set('')
        if len(cards) == 1:
            self.drive.current(0)
        self.card_info.configure(text=('Setup will create 3ds and cias here.' if folder else
                                      'Check the card before copying.' if cards else
                                      'No card found. Insert one or save to a folder.'))
        self.changed()

    def review(self):
        if self.preview:
            return
        card = self.cards[self.drive.current()]
        iso, disc, folder = self.iso, self.disc, self.folder
        self.start('Reviewing files and free space…',
                   lambda progress: core.review(self.package, iso, disc, card, progress, folder=folder), self.confirm)

    def confirm(self, approved):
        files = approved.transfer
        finish = self.folder_done if approved.folder else self.done
        if not files.required_bytes:
            finish(None)
            return
        text = '\n'.join([f'{approved.disc.edition}   ·   {files.root}', '',
                          *core.describe(approved), '', 'Leave the drive connected until verification finishes.',
                          'You will copy these folders to your SD card yourself.' if approved.folder else
                          'Setup will leave your saves untouched.'])
        self.set_status('Review the paths before copying.')
        if self.messages.askokcancel('Save to this folder?' if approved.folder else 'Copy to this SD card?', text, default='cancel', parent=self.root):
            self.start('Preparing to copy…', lambda progress: core.commit(approved, progress), finish)
        else:
            self.changed()

    def done(self, unused):
        self.set_status('Copy verified. Safely eject the card before removing it.')
        self.messages.showinfo('SD card ready',
            'Both files are verified. Safely eject the card, then insert it into your New Nintendo 3DS.\n\n'
            'Install /cias/' + core.transfer.CIA_NAME + ' with FBI. It updates 0.9.0 or 0.9.1 in place.\n'
            'Keep the ISO in /3ds/kh1/.', parent=self.root)

    def folder_done(self, unused):
        self.set_status('Files verified. Copy the 3ds and cias folders to your SD card.')
        self.messages.showinfo('Folder ready',
            'Both files are verified. Copy the 3ds and cias folders to the root of your SD card.\n\n'
            'If the card already has those folders, merge them. Do not replace or delete them, '
            'because /3ds/kh1/mc0/ holds your saves.\n\n'
            'Then install /cias/' + core.transfer.CIA_NAME + ' with FBI.', parent=self.root)


def main():
    if sys.argv[1:] == ['--self-test']:
        # Offline test of the same bundled modules. No card discovery or window.
        import tkinter
        import tkinter.filedialog
        import tkinter.messagebox
        import tkinter.ttk
        import tkinter.font
        package = load_package()
        interp = tkinter.Tcl()
        if int(interp.eval('package vcompare [info patchlevel] 8.6')) < 0 or tkinter.TkVersion < 8.6:
            raise RuntimeError('Tcl/Tk 8.6 or newer required')
        if not core.human_bytes(package.size):
            raise RuntimeError('Missing package size')
        return
    import tkinter as tk
    from tkinter import messagebox
    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    root.withdraw()
    try:
        preview = sys.argv[1:] == ['--preview']
        Window(root, load_package(), preview=preview)
    except Exception as exc:
        messagebox.showerror('Cannot open Setup', str(exc), parent=root)
        root.destroy()
        raise SystemExit(1) from None
    root.deiconify()
    if preview:
        root.after(3500, root.destroy)
    root.mainloop()


if __name__ == '__main__':
    main()
