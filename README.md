<div align="center">

<img src="docs/images/cover.svg" alt="Kingdom Hearts Final Mix for New Nintendo 3DS" width="100%">

# Kingdom Hearts Final Mix 3DS

**A native New Nintendo 3DS port by BryanKAdamsTV**  
Bring your own PS2 disc image. Play from the HOME Menu.

[![Discord](https://img.shields.io/badge/Discord-Join-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/WD84X5wzyX)

[**Download Setup**](#install) &nbsp; · &nbsp; [**Manual install ZIP**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.1/KingdomHearts3DS-0.9.1.zip) &nbsp; · &nbsp; [**Beta 0.9.1 & checksums**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.1)

[Install](#install) &nbsp; · &nbsp; [Controls](docs/GUIDE.md#controls) &nbsp; · &nbsp; [3D and speed](#picture-and-performance) &nbsp; · &nbsp; [Saves](docs/GUIDE.md#saving-and-loading) &nbsp; · &nbsp; [Help](docs/GUIDE.md#troubleshooting) &nbsp; · &nbsp; [Changes](CHANGELOG.md)

</div>

> [!IMPORTANT]
> **Updating from 0.9.0?** Install 0.9.1 over it. Leave the old version installed, and keep your ISO and saves where they are. Back up `/3ds/kh1/mc0/` first. If you have a 1.x test build, keep it. This beta has a lower version number and won't install over it cleanly.

**New in 0.9.1:** Setup for Linux and macOS, steadier movie sound, a built-in repair for the Olympus Coliseum rooms in English-patched copies and an experimental 60 FPS option. [See all changes](CHANGELOG.md)

## What you need

| | |
| --- | --- |
| **Console** | New Nintendo 3DS, New 3DS XL or New 2DS XL with custom firmware and FBI. The original 3DS, 3DS XL and 2DS are unsupported. |
| **Game** | Your own Japanese PS2 *Kingdom Hearts Final Mix* disc (`SLPS_251.98`) as a plain `.iso`. [Certain English-patched copies](docs/GUIDE.md#your-disc-image) also work. The original North American game (`SLUS_203.70`) is not supported yet. |
| **SD card** | FAT32, already used in your console, with at least 4 GB free. |
| **Computer** | Windows 10 or 11 x64, macOS 11 or newer, or 64-bit x86 Linux for Setup. You can also [copy the files manually](docs/GUIDE.md#manual-installation). |

No download contains a game image, a translation patch or files extracted from a disc. This repository hosts builds, instructions, issue reports and the source for Setup. The game player itself is not open source. Use a release download below, since GitHub's automatic source archives contain just the repository files.

## Install

1. Download Setup and extract all of it. Power off the console and put the card in your computer.

   | Your computer | Download | Open |
   | --- | --- | --- |
   | **Windows** 10 or 11 x64 | [Windows ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.1/KingdomHearts3DS-Setup-0.9.1-win64.zip) | `Final Mix Setup.exe` |
   | **macOS** 11 or newer | [macOS ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.1/KingdomHearts3DS-Setup-0.9.1-macos.zip) | `Final Mix Setup`, then [allow it](docs/GUIDE.md#macos-setup) |
   | **Linux** x86-64 | [Linux tar.gz](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.1/KingdomHearts3DS-Setup-0.9.1-linux-x64.tar.gz) | `./final-mix-setup` in a [terminal](docs/GUIDE.md#linux-setup) |

2. **Open Setup.** Choose your ISO and the root of your SD card. Select **Review copy**, check the destination and confirm. Setup reads the files back to verify them.
3. **Safely eject the card** and put it back in the console. In FBI choose **SD → cias → kh1-3ds-0.9.1.cia → Install CIA**. Start **KINGDOM HEARTS FINAL MIX** from the HOME Menu.

<p align="center"><img src="docs/images/setup.png" width="552" alt="Final Mix Setup 0.9.1 showing the Choose ISO, SD card and Review copy controls"></p>

**No card in your computer?** Choose **Save to a folder…** instead. Setup puts the finished `3ds` and `cias` folders there. Copy both to the root of your card later, and merge them with any folders already on it.

**Prefer to copy it yourself?** [Download the smaller ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.1/KingdomHearts3DS-0.9.1.zip) and follow the [file layout](docs/GUIDE.md#manual-installation). Every download contains the same CIA. Keep the ISO on the card after installation.

## Playing on two screens

- Move with the **Circle Pad** and turn the camera with the **C Stick**. Use the **D-Pad** for commands. [Default controls and remapping](docs/GUIDE.md#controls)
- Use **Battle** on the touch screen for combat shortcuts. **Options** has picture, sound, camera and button settings.
- Hold **Start** during the three startup logos to advance them faster. Release it before the title menu.
- **Save at a save point.** Use memory card slot 1. Let the slot list finish loading, even if the picture pauses while music continues. **Start + Select** closes the game and stores preferences. It doesn't save your progress.

## Picture and performance

Open **Options → Display** on the lower screen. Pick a mode, save your progress, close the game normally and relaunch. For **Stereo 3D**, begin with the slider down and raise it gradually. On New 2DS XL, use a 2D mode.

| Mode | Render size | Best for |
| --- | --- | --- |
| **Standard** | 400 × 240 | The default and the best place to start |
| **Wide** | 800 × 240 | Extra horizontal detail |
| **Smooth** | 800 × 480 | Smoother edges through downsampling |
| **Stereo 3D** | 400 × 240 per eye | Adjustable depth on New 3DS and New 3DS XL |

**30 FPS is the default.** To try 60, tap **30 FPS** on the Display page. It applies while you control Sora. Cutscenes, menus and movies keep their own timing. This option has only been tested in an emulator, so expect lower rates on a console and switch back if play feels uneven.

All four modes measured **30.0 FPS** standing still and moving in a short Awakening test of 0.9.0 on a physical New 3DS. Area transitions and busy scenes can run slower. [See the physical New 3DS timings and test limits](docs/TESTING.md), including what the stereo checks measured. Early areas have been tested. A full playthrough to the credits remains unverified.

## Help and feedback

- [Join the Discord community](https://discord.gg/WD84X5wzyX) for testing feedback, support and development updates.
- [Fix a startup, sound, picture or save problem](docs/GUIDE.md#troubleshooting)
- [Check your ZIP](docs/GUIDE.md#verify-a-download) · [Read known issues](CHANGELOG.md#known-issues)
- [Search issues](https://github.com/BryanKAdams/KingdomHearts3DS/issues) · [Report a problem](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose)

Please share the release link. Keep disc images, patches, saves, keys and personal information out of public reports.

---

This unofficial fan project is independent of Disney, Square Enix, Sony and Nintendo. All game content and trademarks belong to their respective owners. Thanks to the [KH1 decompilation](https://github.com/ShayVD/kh1-decomp) and [Vita port](https://github.com/ShayVD/kh1-vita) contributors.

[License](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
