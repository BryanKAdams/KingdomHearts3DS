<div align="center">

<img src="docs/images/cover.svg" alt="Kingdom Hearts Final Mix for New Nintendo 3DS" width="100%">

# Kingdom Hearts Final Mix 3DS

**A native New Nintendo 3DS port by BryanKAdamsTV**  
Bring your own PS2 disc image. Play from the HOME Menu.

[**Download Setup**](#install) &nbsp; · &nbsp; [**Manual install ZIP**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-0.9.3-new.zip) &nbsp; · &nbsp; [**Beta 0.9.3 & checksums**](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.3)

[Install](#install) &nbsp; · &nbsp; [Controls](docs/GUIDE.md#controls) &nbsp; · &nbsp; [3D and speed](#picture-and-performance) &nbsp; · &nbsp; [Saves](docs/GUIDE.md#saving-and-loading) &nbsp; · &nbsp; [Help](docs/GUIDE.md#troubleshooting) &nbsp; · &nbsp; [Changes](CHANGELOG.md)

</div>

> [!IMPORTANT]
> **New Nintendo 3DS family only.** This release requires a **New 3DS, New 3DS XL or New 2DS XL** (`178 MiB` mode). The original 3DS, 3DS XL and 2DS are unsupported in 0.9.3 (a separate Old 3DS build is planned once full-game memory fits 96 MiB).
>
> **Updating from 0.9.0, 0.9.1 or 0.9.2?** Install `kh1-3ds-0.9.3-new.cia` over your existing title (`000400000E174200`). Leave the old version installed, and keep your ISO and `/3ds/kh1/mc0/` saves where they are. Back up `/3ds/kh1/mc0/` first. If you have a private 1.x test build, keep it. This beta has a lower version number and won't install over it cleanly.

**New in 0.9.3 (New 3DS):** Native **3DS SDK 0.3.0** ARM11/PICA200 renderer and **native Gummi Ship** (world map, garage, editor and flight — no PS2 GS software translator), static cutout/ground mipmaps, **bottom-screen themes** (World HUD, World Journal, Jiminy's Journal), **true 4:3 pillarbox & expanded 5:3 native aspect** (`Options → Screen → Aspect`, next launch), **guarded cutscene Continue/Skip** via Start during eligible in-engine scenes, **Quality** and **Adaptive** display modes, silent HOME Menu banner, and startup/pause/fade polish. [See all changes](CHANGELOG.md)

## What you need

| | |
| --- | --- |
| **Console** | New Nintendo 3DS, New 3DS XL or New 2DS XL with custom firmware and FBI. The original 3DS, 3DS XL and 2DS are unsupported. |
| **Game** | Your own Japanese PS2 *Kingdom Hearts Final Mix* disc (`SLPS_251.98`) as a plain `.iso`. [Certain English-patched copies](docs/GUIDE.md#your-disc-image) also work. The original North American game (`SLUS_203.70`) is not supported yet. |
| **SD card** | FAT32, already used in your console, with at least 4 GB free. |
| **Computer** | Windows 10 or 11 x64 or 64-bit x86 Linux for Setup. macOS users can use the [Manual install ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-0.9.3-new.zip). |

No download contains a game image, a translation patch or files extracted from a disc. This repository hosts builds, instructions, issue reports and the source for Setup. The game player itself is not open source. Use a release download below, since GitHub's automatic source archives contain just the repository files.

## Install

1. Download Setup and extract all of it. Power off the console and put the card in your computer.

   | Your computer | Download | Open |
   | --- | --- | --- |
   | **Windows** 10 or 11 x64 | [Windows ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-Setup-0.9.3-new-win64.zip) | `Final Mix Setup.exe` |
   | **Linux** x86-64 | [Linux tar.gz](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-Setup-0.9.3-new-linux-x64.tar.gz) | `./final-mix-setup` in a [terminal](docs/GUIDE.md#linux-setup) |
   | **macOS** | [Manual ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-0.9.3-new.zip) | Copy manually ([guide](docs/GUIDE.md#manual-installation)); signed macOS Setup returns in a future release |

2. **Open Setup.** Choose your ISO and the root of your SD card. Select **Review copy**, check the destination and confirm. Setup reads the files back to verify them.
3. **Safely eject the card** and put it back in the console. In FBI choose **SD → cias → kh1-3ds-0.9.3-new.cia → Install CIA**. Start **KINGDOM HEARTS FINAL MIX** from the HOME Menu.

<p align="center"><img src="docs/images/setup.png" width="552" alt="Final Mix Setup showing the Choose ISO, SD card and Review copy controls"></p>

**No card in your computer?** Choose **Save to a folder…** instead. Setup puts the finished `3ds` and `cias` folders there. Copy both to the root of your card later, and merge them with any folders already on it.

**Prefer to copy it yourself?** [Download the smaller ZIP](https://github.com/BryanKAdams/KingdomHearts3DS/releases/download/v0.9.3/KingdomHearts3DS-0.9.3-new.zip) and follow the [file layout](docs/GUIDE.md#manual-installation). All 0.9.3 downloads contain the same CIA. Keep the ISO on the card after installation.

## Playing on two screens

- Move with the **Circle Pad** and turn the camera with the **C Stick**. Use the **D-Pad** for commands. [Default controls and remapping](docs/GUIDE.md#controls)
- Switch **bottom-screen themes** between **World HUD**, **World Journal** and **Jiminy's Journal**. Use **Battle** on the touch screen for combat shortcuts. **Options** has picture, aspect, sound, camera and button settings.
- Press **Start** during eligible in-engine cutscenes for **Continue / Skip**. Scenes that cannot safely skip continue naturally, and interactive choices remain protected.
- Hold **Start** during the three startup logos to advance them faster. Release it before the title menu.
- **Save at a save point.** Use memory card slot 1. Let the slot list finish loading, even if the picture pauses while music continues. **Start + Select** closes the game and stores preferences. It doesn't save your progress.

## Picture and performance

Open **Options → Display** on the lower screen to switch flat modes live. Raise the physical slider to enter stereo automatically; lower it to restore your last flat mode. New 2DS XL stays in 2D. Under **Options → Screen → Aspect** (takes effect on next launch), choose true **4:3 pillarbox** or expanded **5:3 native aspect** — HUD anchors stay clean with the command menu on the left and HP/MP on the right, never stretched. Final Mix prompts use the mapped physical 3DS buttons.

| Mode | Render size | Best for |
| --- | --- | --- |
| **Standard** | 400 × 240 | The default and the best place to start |
| **Wide** | 800 × 240 | Extra horizontal detail |
| **Quality** | 800 × 480 | Smoother edges through downsampling |
| **Adaptive** | Dynamic | Automatic resolution scaling under load |
| **Stereo 3D** | 400 × 240 per eye | Adjustable depth on New 3DS and New 3DS XL |

**30 FPS is the default.** To try 60, tap **30 FPS** on the Display page. It applies while you control Sora; cutscenes, menus and movies keep their own timing. On a physical New 3DS running the SDK 0.3.0 native renderer QA build, **60 FPS unlock** measured **45.16 FPS avg** (Tidus) / **42.65 FPS avg** (Destiny Islands beach) in **Standard (400 × 240)** and **33.99 / 31.94 FPS** in **Quality (800 × 480)** with `0` frame drops and `0` audio underruns. [See the timings and test limits](docs/TESTING.md). The exact ordinary 0.9.3 player CIA was verified in Azahar; a full physical playthrough to the credits remains unverified.

## Help and feedback

- [Join the Discord community](https://discord.gg/WD84X5wzyX) for testing and development updates.

- [Fix a startup, sound, picture or save problem](docs/GUIDE.md#troubleshooting)
- [Check your ZIP](docs/GUIDE.md#verify-a-download) · [Read known issues](CHANGELOG.md#known-issues)
- [Search issues](https://github.com/BryanKAdams/KingdomHearts3DS/issues) · [Report a problem](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose)

Please share the release link. Keep disc images, patches, saves, keys and personal information out of public reports.

---

Development uses extensive AI coding assistance. This unofficial fan project is independent of Disney, Square Enix, Sony and Nintendo. All game content and trademarks belong to their respective owners. Thanks to the [KH1 decompilation](https://github.com/ShayVD/kh1-decomp) and [Vita port](https://github.com/ShayVD/kh1-vita) contributors.

[License](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
