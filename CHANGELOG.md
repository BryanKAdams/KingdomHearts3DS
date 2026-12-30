# Release notes

## 0.9.2 beta

- Live Standard, Wide and Smooth switching; the physical 3D slider selects stereo and restores the previous flat mode when lowered.
- Final Mix prompts now show 3DS buttons and follow configured bindings.
- SDK 0.2.0 native player; previous 0.9.1 fixes retained. Native emulator QA and Windows, Linux and macOS packaged self-tests/synthetic transfer checks completed; real-disc and physical hardware validation remain open. macOS tested on ARM64 and Rosetta, not a physical Intel Mac.

## [0.9.1 beta](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.1)

Install it over 0.9.0. Your ISO and saves stay in place.

### Fixed

- **Movie sound.** Movies now read further ahead and keep more sound ready, so a slow SD card read is less likely to cause a gap. A simulated 0.4 second card stall no longer loses any movie audio.
- **Olympus Coliseum in English-patched copies.** Several English translations contain two damaged Coliseum rooms, which could stop the barrel trials or the Guard Armor fight. The player repairs the versions it recognizes in memory. Your ISO isn't changed.
- **Setup.** The CIA now has the version in its name, so Setup can add 0.9.1 to a card that already holds 0.9.0. If you pick an original North American disc, it tells you why that disc won't work.

### Added

- **Setup for Linux and macOS.** The same window and checks as on Windows, with nothing else to install. The macOS app runs on Apple silicon and Intel. Its source and build steps are in this repository.
- **Save to a folder.** Setup can now write the files to any folder on your computer, ready to copy to a card later. It no longer needs an SD card.
- **Optional 60 FPS** during gameplay, under **Options → Display**. The default is still 30.

### Known issues

- 60 FPS has only been tested in an emulator. Busy areas fall below it there, and a console will be slower.
- One player reported about 13 FPS on Destiny Islands and stuttering sound in 0.9.0. The movie change may help the sound. The low frame rate hasn't been reproduced or fixed. If you see it, switch to **Standard** and [send the display mode and room](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose).
- The macOS Setup app has no Apple Developer ID, so macOS blocks it until you [allow it](docs/GUIDE.md#macos-setup). Linux and macOS Setup have been tested with disk images, not a physical card reader.
- The original North American game (`SLUS_203.70`) is not supported. Its combat tutorial can't be completed yet.
- Progress past the Destiny Islands storm on a console, and a full playthrough, remain unverified.
- Startup and the save list can take time. Wait for card activity to finish before closing.
- This beta shares its title ID with earlier 1.x test builds. Do not downgrade.

## [0.9.0 beta](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.0) · December 29, 2026

First public beta of *Kingdom Hearts Final Mix* for the New Nintendo 3DS family. This is a **first-install release**. The downloadable version, installation ticket and title metadata all use 0.9.0. The HOME Menu credit is **BryanKAdamsTV**.

### Included

- A native ARM11 and PICA200 player built with the 3DS SDK 0.2.0. It reads your own Final Mix ISO from the SD card.
- Standard, Wide and Smooth 2D modes, plus paired-eye **Stereo 3D** on New 3DS and New 3DS XL.
- A lower-screen battle panel, button swaps, camera sensitivity, axis inversion, volume and an optional FPS counter.
- Faster logo fades while holding **Start**, a dedicated background disc reader and a virtual memory card under `/3ds/kh1/mc0/`.
- A Windows x64 SD card utility and a smaller manual package. Both contain the same CIA and require your own disc image.

### Known issues in 0.9.0

- The automated physical playthrough reached the Destiny Islands storm and missed the next checkpoint. Later story progression and a full playthrough remain unverified.
- Startup and the save list can take time. The save panel can pause while music continues. Wait for card activity to finish before closing.
- The game targets 30 FPS. Busy scenes and transitions can dip below that rate. An early Smooth tutorial test and a separate stereo settings test each needed a retry in Azahar.
- Prior 0.9.0/0.9.1 builds could require a normal exit and relaunch. Physical slider feel and long sessions in 3D need more feedback.
- This beta shares its title ID with earlier 1.x test builds. Keep existing installations and private saves separate. Do not downgrade.

[Install and play](docs/GUIDE.md) · [Read the test results](docs/TESTING.md) · [Report an issue](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose)
