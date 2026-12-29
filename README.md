<div align="center">

<img src="docs/images/cover.svg" alt="Kingdom Hearts Final Mix for New Nintendo 3DS" width="100%">

# Kingdom Hearts Final Mix 3DS

**A native New Nintendo 3DS port by BryanKAdamsTV**  
Bring your own PS2 disc image. Play from the HOME Menu.

[**Download Windows Setup**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.0/KingdomHearts3DS-Setup-0.9.0-win64.zip) &nbsp; · &nbsp; [**Manual install ZIP**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.0/KingdomHearts3DS-0.9.0.zip) &nbsp; · &nbsp; [**Beta 0.9.0 & checksums**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.0)

[Install](#install) &nbsp; · &nbsp; [Controls](docs/GUIDE.md#controls) &nbsp; · &nbsp; [3D and speed](#picture-and-performance) &nbsp; · &nbsp; [Saves](docs/GUIDE.md#saving-and-loading) &nbsp; · &nbsp; [Help](docs/GUIDE.md#troubleshooting) &nbsp; · &nbsp; [Changes](CHANGELOG.md)

</div>

> [!IMPORTANT]
> **First installation only.** If you already have a KH1 test build, keep it. This beta uses the same title ID and has a lower version than 1.x. Don't uninstall a working copy or force a downgrade. Back up any existing `/3ds/kh1/mc0/` folder before testing.

## What you need

| | |
| --- | --- |
| **Console** | New Nintendo 3DS, New 3DS XL or New 2DS XL with custom firmware and FBI. The original 3DS, 3DS XL and 2DS are unsupported. |
| **Game** | Your own Japanese PS2 *Kingdom Hearts Final Mix* disc (`SLPS_251.98`) as a plain `.iso`. [Certain English-patched copies](docs/GUIDE.md#your-disc-image) also work. |
| **SD card** | FAT32, already used in your console, with at least 4 GB free. |
| **Computer** | Windows 10 or 11 x64 for Setup. You can also [copy the files manually](docs/GUIDE.md#manual-installation) on Windows, macOS or Linux. |

Neither download contains a game image, a translation patch or files extracted from a disc. This repository hosts builds, instructions and issue reports. Use a release ZIP below, since GitHub's automatic source archives contain just the repository files.

## Install

1. **[Download Setup](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.0/KingdomHearts3DS-Setup-0.9.0-win64.zip)** and choose **Extract All**. Power off the console and put the card in your computer.
2. **Open `Final Mix Setup.exe`.** Choose your ISO and the root of your SD card. Select **Review copy**, check the destination and confirm. Setup reads the files back to verify them.
3. **Safely eject the card** and put it back in the console. In FBI choose **SD → cias → kh1-3ds.cia → Install CIA**. Start **KINGDOM HEARTS FINAL MIX** from the HOME Menu.

<p align="center"><img src="docs/images/setup.png" width="552" alt="Final Mix Setup 0.9.0 showing the Choose ISO, SD card and Review copy controls"></p>

**Prefer to copy it yourself?** [Download the smaller ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.0/KingdomHearts3DS-0.9.0.zip) and follow the [file layout](docs/GUIDE.md#manual-installation). Both downloads contain the same CIA. Keep the ISO on the card after installation.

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

All four modes measured **30.0 FPS** standing still and moving in a short Awakening test on a physical New 3DS. Area transitions and busy scenes can run slower. [See the physical New 3DS timings and test limits](docs/TESTING.md), including what the stereo checks measured. Early areas have been tested. A full playthrough to the credits remains unverified.

## Help and feedback

- [Fix a startup, sound, picture or save problem](docs/GUIDE.md#troubleshooting)
- [Check your ZIP](docs/GUIDE.md#verify-a-download) · [Read known issues](CHANGELOG.md#known-issues)
- [Search issues](https://github.com/BryanKAdams/KingdomHearts3DS/issues) · [Report a problem](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose)

Please share the release link. Keep disc images, patches, saves, keys and personal information out of public reports.

---

This unofficial fan project is independent of Disney, Square Enix, Sony and Nintendo. All game content and trademarks belong to their respective owners. Thanks to the [KH1 decompilation](https://github.com/ShayVD/kh1-decomp) and [Vita port](https://github.com/ShayVD/kh1-vita) contributors.

[License](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
