# Release notes

## [0.9.0 beta](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.0) · December 29, 2026

First public beta of *Kingdom Hearts Final Mix* for the New Nintendo 3DS family. This is a **first-install release**. The downloadable version, installation ticket and title metadata all use 0.9.0. The HOME Menu credit is **BryanKAdamsTV**.

### Included

- A native ARM11 and PICA200 player built with the 3DS SDK 0.2.0. It reads your own Final Mix ISO from the SD card.
- Standard, Wide and Smooth 2D modes, plus paired-eye **Stereo 3D** on New 3DS and New 3DS XL.
- A lower-screen battle panel, button swaps, camera sensitivity, axis inversion, volume and an optional FPS counter.
- Faster logo fades while holding **Start**, a dedicated background disc reader and a virtual memory card under `/3ds/kh1/mc0/`.
- A Windows x64 SD card utility and a smaller manual package. Both contain the same CIA and require your own disc image.

### Known issues

- The automated physical playthrough reached the Destiny Islands storm and missed the next checkpoint. Later story progression and a full playthrough remain unverified.
- Startup and the save list can take time. The save panel can pause while music continues. Wait for card activity to finish before closing.
- The game targets 30 FPS. Busy scenes and transitions can dip below that rate. An early Smooth tutorial test and a separate stereo settings test each needed a retry in Azahar.
- Changing display modes can require a normal exit and relaunch. Physical slider feel and long sessions in 3D need more feedback.
- This beta shares its title ID with earlier 1.x test builds. Keep existing installations and private saves separate. Do not downgrade.

[Install and play](docs/GUIDE.md) · [Read the test results](docs/TESTING.md) · [Report an issue](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose)
