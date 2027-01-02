# Player guide · Beta 0.9.3 (New 3DS)

[Home](../README.md) · [Downloads](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.3) · [Testing](TESTING.md) · [Known issues](../CHANGELOG.md#known-issues)

[Your disc](#your-disc-image) · [Windows](#windows-setup) · [macOS](#macos-setup) · [Linux](#linux-setup) · [Manual](#manual-installation) · [First launch](#first-launch) · [Controls](#controls) · [Display](#display-and-stereo-3d) · [Saves](#saving-and-loading) · [Help](#troubleshooting)

## Before you start

Use a **New Nintendo 3DS**, **New Nintendo 3DS XL** or **New Nintendo 2DS XL** already set up with custom firmware and FBI. For general console setup, see [3DS Hacks Guide](https://3ds.hacks.guide/). This release does not support the original 3DS, 3DS XL or 2DS.

Start with an initialized FAT32 card and at least 4 GB free. If you've never used that card with your console, let the console initialize its folders before you start. Leave the `Nintendo 3DS` folder alone. Switch the console off before removing the card.

> [!IMPORTANT]
> **Updating from 0.9.0, 0.9.1 or 0.9.2:** install `kh1-3ds-0.9.3-new.cia` over it with FBI. Don't uninstall the old version first. Your ISO, saves and settings stay in `/3ds/kh1/`. You can delete older `/cias/kh1-3ds-*.cia` files afterwards.
>
> **If you have a 1.x test build, keep it.** The title ID is `000400000E174200`, and 0.9.3 (title version `147`) is a lower version. Don't delete the title or its ticket, or override a downgrade warning.

Back up any existing `/3ds/kh1/` data to your computer first, especially the entire `mc0` folder.

## Your disc image

Use a plain, uncompressed ISO from your own **Japanese PS2 Kingdom Hearts Final Mix** disc, serial `SLPS_251.98`. This is the original PS2 Final Mix release. The standard North American and European games, HD collections, other entries in the series and compressed archives have different layouts.

- The Japanese image goes on the card as `/3ds/kh1/kh1.iso`.
- If you already have an English translation applied to your own supported disc image, use `/3ds/kh1/kh1-en.iso`. Setup recognizes specific patched executable versions. Other patches may fail the check.
- Use **one** image. The game tries `kh1-en.iso` first. A damaged or unintended English file can prevent a working Japanese copy from loading.
- Renaming a ZIP, CHD or different release to `.iso` won't convert it. Make a fresh uncompressed image of the correct disc if needed.

Setup checks the disc layout and executable, then compares a full-file hash during transfer. A successful copy means the destination matches your file. It cannot verify the quality of a translation or every scene. No disc image, patch or download source for game data is provided.

## Verify a download

Get **one** download and [SHA256SUMS.txt](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/SHA256SUMS.txt) from the [0.9.3 release](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.3). In a terminal opened in the download folder, run the relevant command. Use the exact filename you downloaded.

| System | Command |
| --- | --- |
| Windows PowerShell | `Get-FileHash .\KingdomHearts3DS-Setup-0.9.3-new-win64.zip -Algorithm SHA256` |
| macOS (manual ZIP) | `shasum -a 256 KingdomHearts3DS-0.9.3-new.zip` |
| Linux | `sha256sum KingdomHearts3DS-Setup-0.9.3-new-linux-x64.tar.gz` |

Compare all 64 characters with the line for that filename. Ignore capitalization. If they differ, stop and download a fresh copy. To check the manual ZIP, change the filename in the command.

Every package contains the same CIA. Its SHA-256 is

```text
05a2593348a0a909304955f8a5166730d9a425500e5b6e65e179a951cf3323d5
```

## Windows Setup

1. [Download the x64 Windows ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-Setup-0.9.3-new-win64.zip). Right-click it and choose **Extract All**. Keep the entire folder together. The included runtime means you don't need a separate Python installation.
2. Connect the card and launch **Final Mix Setup.exe**. Select **Choose ISO…** and wait while Setup reads the file. The destination filename follows the detected version.
3. Select the SD card. If necessary, choose **Refresh** or **Browse…**. Choose the root of the drive.
4. Choose **Review copy**. Confirm the drive, language, paths and free space. Choose **OK** only when they match your intent.
5. Keep the card connected until **SD card ready** appears. Reading the ISO several times can take a few minutes. Setup keeps matching files and stops if a target differs. It leaves the save directory alone.
6. Safely eject the card and follow [First launch](#first-launch).

## macOS Setup

The signed macOS Setup app is omitted for 0.9.3 while macOS code-signing is unavailable. Use the [Manual installation](#manual-installation) ZIP (`KingdomHearts3DS-0.9.3-new.zip`), which contains the exact same `kh1-3ds-0.9.3-new.cia`.

## Linux Setup

Setup needs a 64-bit x86 system with a desktop. That should include Steam Deck in Desktop Mode, though it hasn't been tried on one. The 0.9.3 Linux archive pairs the updated 0.9.3 app with the 0.9.2 bundled runtime (host app self-test verified; native Linux desktop launch untested for 0.9.3).

1. [Download the Linux archive](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-Setup-0.9.3-new-linux-x64.tar.gz) and extract it.
2. Open a terminal in the `Final Mix Setup` folder and run:

   ```text
   ./final-mix-setup
   ```

3. Mount the card from your file manager so Setup can find it.
4. Continue from step 2 of [Windows Setup](#windows-setup). The window is the same. Unmount the card when you finish.

## Save to a folder

No card reader handy? On any system, choose **Save to a folder…** in step 3 and pick an empty folder with at least 4 GB free. Setup creates `3ds` and `cias` inside it and checks the files the same way. Then copy both folders to the root of your card.

> [!WARNING]
> If the card already has `3ds` or `cias`, **merge** the folders. Windows does this by default. On a Mac, **Replace** deletes what was there, including your saves in `/3ds/kh1/mc0/`.

<p align="center"><img src="images/setup.png" alt="Final Mix Setup before you choose an ISO or card" width="552"></p>

## Manual installation

[Download the manual ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-0.9.3-new.zip), verify it and extract it. Copy `cias/kh1-3ds-0.9.3-new.cia` to the same path at the root of the card. Create `3ds/kh1` if needed. Copy your ISO there with the exact name for your language.

```text
SD card
├── 3ds
│   └── kh1
│       └── kh1.iso           Japanese
│           or kh1-en.iso     supported English translation
└── cias
    └── kh1-3ds-0.9.3-new.cia
```

Show filename extensions so you don't end up with `kh1.iso.iso`. Avoid an extra folder between the root and `3ds` or `cias`. Stop if either target already has a different file. Compare the original and copied ISO hashes with the commands above, then safely eject the card.

## First launch

1. Put the card back into the powered-off console, power on and open **FBI**.
2. Select **SD → cias → kh1-3ds-0.9.3-new.cia → Install CIA**. Confirm the title ID above (`000400000E174200`). FBI may say the title is already installed when you update from 0.9.0, 0.9.1 or 0.9.2. Continue in that case. Stop if you have a 1.x build.
3. Return to the HOME Menu. Look for the key medallion and **KINGDOM HEARTS FINAL MIX**, credited to **BryanKAdamsTV** (the 0.9.3 banner is silent). Launch it and leave the ISO on the card.
4. Allow time for startup. You can hold **Start** while the three logos are playing to advance them faster. Release Start before the title screen. It doesn't skip reading the disc or checking save data.

<p align="center"><img src="images/home.png" alt="The port's HOME Menu artwork with its silver key and blue medallion" width="320"></p>

## Controls

Final Mix native button prompts show the physical 3DS control for the currently mapped action. The table below documents the original default mapping for reference; experimental US-disc prompts retain their original convention.

| New 3DS | In game |
| --- | --- |
| Circle Pad | Move |
| C Stick | Turn the camera |
| D-Pad | Move through the command menu |
| A | Circle ○ |
| B | Cross × |
| X | Triangle △ |
| Y | Square □ |
| L / R | L1 / R1 |
| ZL / ZR | L2 / R2 |
| Start | Pause, skip a skippable movie, or open **Continue / Skip** during eligible in-engine cutscenes |
| Start + Select | Request a normal exit once card activity finishes |

**Battle** shows contextual commands, Magic, items, lock-on and camera recentering. Some controls are unavailable in menus or before the corresponding action unlocks. **HUD INACTIVE** can be normal while the game is showing a menu.

In 0.9.3 you can choose a **bottom-screen theme**: **World HUD**, **World Journal** or **Jiminy's Journal**.

In **Options → Buttons**, tap two buttons to swap their assignments. **Reset Keys** restores the defaults. **Options → Snd / Cam** controls volume, mono or stereo sound, C Stick speed and axis inversion. Close normally to store changes.

## Display and Stereo 3D

Use **Options → Display** on the touch screen. The row marked **LIVE** is the active display mode. Choose a flat mode while playing. The physical 3D slider controls stereo automatically. Tap **SHOW FPS** to toggle the counter.

Use **Options → Screen → Aspect** to switch between true **4:3 pillarbox** and expanded **5:3 native aspect** (takes effect on next launch). Neither stretches the image; the command menu stays anchored left and HP/MP stays anchored right. Aspect and display resolution are independent.

| Mode | How it draws |
| --- | --- |
| Standard | 400 × 240. Start here when investigating a problem. |
| Wide | 800 × 240. Extra horizontal samples in 2D. |
| Quality | 800 × 480. Draws at a higher resolution and scales down to the screen. |
| Adaptive | Adjusts internal resolution dynamically under load. |
| Stereo 3D | Two 400 × 240 views. The slider controls depth in the world while the interface stays flat. |

### 60 FPS

Tap **30 FPS** on the Display page to switch to **60 FPS**. Tap it again to go back. No restart is needed. It applies while you control Sora. Cutscenes, menus and movies keep their own timing. On a physical New 3DS QA build running the SDK 0.3.0 native renderer, 60 FPS unlock measured **45.16 / 42.65 FPS** in **Standard (400 × 240)** and **33.99 / 31.94 FPS** in **Quality (800 × 480)**. Start with **Standard**, and return to 30 if movement feels uneven.

### Using 3D

On a New 3DS or New 3DS XL, raise the physical slider gradually in a playable scene to enable stereo. Lower the slider to restore your last selected flat mode. New 2DS XL stays in the selected flat mode. No restart is needed.

## Saving and loading

1. At a save point, choose **Save → MEMORY CARD slot 1**. The tested virtual memory card is slot 1. Wait for the file list.
2. Choose a free file. Confirm and let the game finish. Avoid closing the game, removing the card or powering off while it writes.
3. Once you're back in control, close with **System → Close Game** or **Start + Select**. A busy save card may delay or cancel the exit request. Let it finish and try again.
4. Relaunch and use **Load** from the title menu. Confirm your room, play time and progress before relying on the file.

Your virtual memory card is the entire **`/3ds/kh1/mc0/`** folder. With the game closed and the console powered off, copy that folder to a dated backup on your computer. Keep separate backups so a bad save can't replace your only good copy. Display preferences use `/3ds/kh1/display.ini`. Closing the application stores settings but doesn't create an in-game save.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The ZIP has no installer | GitHub's **Source code** ZIP contains the public documentation. Use a **Setup** download or the **manual ZIP** from the release assets. |
| Windows blocks Setup | Keep protection enabled and leave a quarantined file alone. Check the ZIP hash, use the manual package if appropriate and report the exact warning. |
| macOS blocks Setup | Follow the [macOS steps](#macos-setup). If **Open Anyway** isn't listed, try to open Setup once more and look again. |
| Setup won't open on Linux | Run `./final-mix-setup` from a terminal and include what it prints in your report. |
| Setup won't open on Windows | Extract the whole ZIP to a local folder. Keep `app` and `runtime` beside the EXE. If Windows reports a missing Visual C++ runtime, use [Microsoft's x64 redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist) or use manual installation. |
| No card appears | Check that the card is unlocked, mounted as a local FAT32 volume and has been used in this console. Select **Refresh** and check the drive root. Never format a card that holds your only copy of a save. |
| Setup rejects the ISO | The original North American game (`SLUS_203.70`) is not supported. Check `SLPS_251.98`, file type and patch version. Try an unmodified dump from your own Japanese Final Mix disc. |
| Copy cancelled or destination differs | A completed first file may remain after cancellation. Wait for Setup to stop, back up the existing files and review the card again. Matching files can stay. Never overwrite a working setup just to clear an error. |
| Missing disc on launch | Check the two paths and spelling above. Check for a second `.iso` extension or an unintended `kh1-en.iso`. The CIA by itself cannot run the game. |
| Long pause before title | Note whether the wait happened before the first logo, during a logo or after the last one. Time from the HOME Menu launch. A slow card can add noticeable delays. |
| Save menu looks frozen | The panel is translucent. Check for slot labels and the selection marker. Wait for the card list, then note whether the delay was before the list, during confirmation or while writing. Ongoing music alone doesn't prove a save has completed. |
| Low frame rate | Check the **LIVE** row. Switch to **Standard**, set the target to **30 FPS**. If it stays low, report the room, mode and FPS shown. |
| Sound stutters | Note whether it happens in the opening movie, cutscenes or gameplay, and whether the picture pauses too. Include your SD card size and brand if you know them. |
| No sound | Check the console volume and **Options → Snd / Cam**. The app can use the console's existing DSP firmware or its bundled OpenDSP fallback. Report whether the whole game or only one scene is silent. |
| Flat image in 3D | Check the console model, **LIVE** row, slider percentage and a scene with objects at different distances. The interface stays flat. Raise the physical slider; no restart is needed. |
| Story progress stops | Record the world, room, last completed objective, next expected event and whether a normal reload reproduces it. Preserve a separate backup before experimenting. |

## Reporting a problem

Search [open issues](https://github.com/BryanKAdams/KingdomHearts3DS/issues) and [start a report](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose) if needed. Include the version, console, language, display mode and shortest steps you know. Give approximate times for slow operations and say whether sound, buttons or animation still worked.

Reports are public. Keep ISOs, patches, keys, saves, CIAs and personal details private. If a maintainer asks about `/3ds/kh1/boot.log`, share only the relevant redacted lines. Never post a complete card dump.

[Back to the release page](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.3)
