# What the beta has passed

## 0.9.3 release evidence (New 3DS)

[Beta 0.9.3 downloads](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.3) · [Player guide](GUIDE.md) · [Known issues](../CHANGELOG.md#known-issues)

**Candidate CIA:** `/cias/kh1-3ds-0.9.3-new.cia` (`2,912,704` bytes, SHA-256 `05a2593348a0a909304955f8a5166730d9a425500e5b6e65e179a951cf3323d5`, title ID `000400000E174200`, title version `147`, New 3DS `178 MiB` mode 7, `804 MHz`, L2 cache, silent HOME banner, zero RomFS/plain).

### Real New 3DS hardware QA (SDK 0.3.0 native renderer)

Measured on a physical New 3DS (English Final Mix) running the same SDK `0.3.0` native renderer (`KH093-QA`), with **60 FPS unlock** enabled:

| Mode | Scene | Avg FPS | Min / Max FPS | Game speed | Drops / Underruns |
| --- | --- | ---: | ---: | ---: | ---: |
| Standard (`400 × 240`) | Tidus (`3700, -201, -20`) | 45.16 | 43.93 / 46.32 | 99.99% | 0 / 0 |
| Standard (`400 × 240`) | Second (`4165, -201, -316`) | 42.65 | 41.55 / 43.80 | 99.98% | 0 / 0 |
| Quality (`800 × 480`) | Tidus | 33.99 | 33.03 min | — | 0 / 0 |
| Quality (`800 × 480`) | Second | 31.94 | 30.99 min | — | 0 / 0 |

Both Standard runs kept `12.25 MiB` linear heap free. Hardware QA also checked 6/6 Gummi stops.

### Azahar verification on exact ordinary 0.9.3 CIA (`05a25933…`)

- **Aspect & Shop Load:** cold options touch Legacy → 5:3 → 4:3, Shop Load from game-created save, movement and clean exit; card and prefs preserved.
- **Native Gummi flight → field:** cold true 5:3 Load (Aladdin House) → world map → native flight → Agrabah field, clean exit (`3,776` frames, `57,832` draws, `0` renderer/audio faults).
- **Native Gummi garage / editor:** `4,967` frames, corrected blueprint and centered 320 px editor, `0` faults.
- **Guarded cutscene skip (private wrapper `E179900`):** natural Darkside skip achieved 7/7 phase parity against JP1 (`4,064` native frames, `0` GPU/audio faults, drops or underruns).

### Release packaging & boundaries

- Windows x64 Setup (`Final Mix Setup.exe`, rebuilt with the `0.9.3` icon) passed `--self-test` and synthetic transfer verification (exact `05a25933…` CIA copy/readback, repeat skip `0` bytes, `mc0` / `mc0-us` / `options.bin` sentinels untouched).
- Linux x64 Setup pairs the `0.9.2` bundled runtime with the updated `0.9.3` app; host Python app `--self-test` passed. Native Linux desktop launch was not re-tested for `0.9.3`.
- Signed macOS Setup is omitted for `0.9.3`; macOS users should use `KingdomHearts3DS-0.9.3-new.zip`.
- **Not yet verified:** hands-on full physical console playthrough of the exact ordinary `05a25933…` CIA to the credits, combined Gummi ship edit/save/re-open → flight → field, and Old 3DS / 3DS XL / 2DS support (not supported in `0.9.3`).

## 0.9.2 release evidence

SDK 0.2.0 native emulator diagnostic: 6,800 guest frames, seven live display transitions, 150 stereo eye pairs, 2,927 shadow composites, 4,901 PICA frames with no drops or failures. A separate 9,500-frame New Game tutorial showed the new B badge in the original jump prompt; 6,251 PICA frames, no drops/failures. A 14,500-frame remap diagnostic then showed Y for the same jump prompt after a B/Y swap, plus A target mapping. It submitted 8,751 PICA frames without drops or failures. Windows packaged self-test and synthetic exact CIA transfer passed. Linux packaged native launcher self-test and synthetic exact CIA transfer passed. macOS 0.9.2 ad-hoc signature verified with strict deep codesign, and the bundled launcher self-test and synthetic exact CIA transfer passed on macOS 26.6.2 in both ARM64 native and x86-64 Rosetta modes. Native GUI preview exited successfully. The synthetic folder tests retained the prior CIA and save markers, reproduced the fixture ISO and the exact stock CIA, and a repeated install required zero bytes and preserved file modification times. No real game disc, SD card, or 3DS console was used for these macOS checks; physical Intel Mac runtime, older macOS versions, and 3DS hardware certification remain open. 0.9.1 results below are historical and not automatically inherited as equivalent runtime proof.


[Beta 0.9.2 downloads](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.2) · [Player guide](GUIDE.md) · [Known issues](../CHANGELOG.md#known-issues)

**0.9.1 has been tested in the Azahar emulator, not on a console.** The physical New 3DS results further down are from 0.9.0.

## 0.9.1 in Azahar

- **Updating.** Installing 0.9.1 over 0.9.0 replaced the title. A save made in 0.9.0 then loaded into Awakening, and all four save files stayed byte-for-byte unchanged.
- **New Game and saving.** An English run started a new game, finished the combat tutorial and made a save in Standard mode. That save loaded in all four display modes at both 30 and 60 FPS, and its files stayed unchanged. The scripted run doesn't react to enemies. One repeat missed the save, as one 0.9.0 run did.
- **Japanese version.** A new game reached the combat tutorial at 30 FPS, but none of nine scripted runs got as far as making a save. The English save loaded in the Japanese version in Standard at 30 and 60 FPS, Smooth at 60 and Stereo 3D at 30, and its files stayed unchanged.
- **Movie sound.** The full opening movie played in the English and Japanese versions with no gaps in the sound. In a separate development build, reads were stalled by 0.4 seconds to imitate a slow card. No movie sound was lost.
- **Olympus Coliseum.** The repaired rooms matched known good copies for each English version checked. With one of them, a development build used a shortcut to reach the Guard Armor fight with weakened enemies, won it and returned to the lobby. The barrel trials haven't been played through.
- **Unsupported disc.** An original North American image named `kh1.iso` was refused before the game started, and no save folder was created.
- **Setup.** The Windows utility copied and verified a Japanese and an English-patched ISO on a simulated card that already held the 0.9.0 CIA. The old CIA and a test save were left alone. The packaged window also saved a complete set of files to an ordinary folder.

| Loaded save, Awakening | 30 FPS setting | 60 FPS setting |
| --- | ---: | ---: |
| Standard | 30.0 | 59.2 |
| Wide | 30.0 | 59.1 |
| Smooth | 30.0 | 59.0 |
| Stereo 3D | 30.0 | 59.1 |

The accessory shop in Traverse Town averaged 30.0 and 51.1 FPS in Standard.

Emulator frame rates don't predict console frame rates.

# Results from 0.9.0

**The short physical test reached 30 FPS in all four modes. The story test was incomplete.** The table below covers one location, Awakening. It doesn't establish a constant frame rate through battles, loading screens or later worlds.

## Physical New 3DS

Each display mode started in a fresh session from the same read-only test save. The controller script stood still for ten seconds, then moved for ten seconds. Each sample measured 300 frame intervals. A left/right pair counts as one game frame.

| Mode | Still | Moving | 95th percentile, moving | Longest interval, moving | Mean GPU time, moving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard | 30.0 FPS | 30.0 FPS | 33.4 ms | 33.5 ms | 4.38 ms |
| Wide | 30.0 FPS | 30.0 FPS | 33.4 ms | 33.5 ms | 7.29 ms |
| Smooth | 30.0 FPS | 30.0 FPS | 33.4 ms | 33.5 ms | 10.96 ms |
| Stereo 3D | 30.0 FPS | 30.0 FPS | 33.4 ms | 33.5 ms | 9.10 ms |

Standard left the most GPU time available for busier scenes. All 2,400 measured intervals stayed below 40 ms. The diagnostic counted game frames submitted for display. The LCD refreshes separately. These measurements came from instrumented test builds of the same game code. The downloadable CIA itself was installed and tested in Azahar.

### Stereo depth

The diagnostic rendered both eyes in all 600 timed stereo frames. It also stepped through four controlled depth settings and compared the eye buffers.

| Depth setting | Sampled pixels that differed between eyes |
| --- | ---: |
| Zero | 0% |
| Half | 45.1% |
| Full | 55.2% |
| Back to zero | 0% |

The average horizontal shift of matched central image blocks went from **0.66 pixels** at half depth to **1.30 pixels** at full depth. All 188 stationary edge samples stayed aligned in both checks. The software selected these settings. The physical slider, viewing comfort and the depth of other scenes still need hands-on feedback.

### Story and loading

A controller replay ran for **112 minutes** from New Game through both days on Destiny Islands and into the storm. It missed the next cave checkpoint, completing 19 of 28 planned milestones. It recorded no GPU faults, dropped frames or audio underruns. That run didn't reach the planned Traverse Town save. It leaves open whether a player following the route manually would see the same problem.

In an earlier physical test, about 29 seconds elapsed between the end of the test's startup checks and the title screen. An existing save list took about 7.7 seconds to appear. Those timings predate changes to storage access and the startup logos. Actual startup from the HOME Menu and load times on other SD cards can vary.

## Azahar emulator

The installed **0.9.0** title, ticket and application content matched the release package. Separate launches verified the missing-disc screen and a stereo load into the Traverse Town accessory shop.

In each display mode a controller run started a new game on an empty virtual card and created an Awakening save. A fresh launch loaded that save, and all four save files remained byte-for-byte unchanged after the load. One earlier Smooth run ended before the first save and passed on retry. A separate touch-screen test of switching back to stereo needed a retry after a timeout.

| Tutorial run | Mean FPS | Lowest 30-frame sample |
| --- | ---: | ---: |
| Standard | 29.81 | 20.30 |
| Wide | 29.81 | 20.47 |
| Smooth | 29.80 | 20.46 |
| Stereo 3D | 29.73 | 18.74 |

The emulator table covers sequences that target 30 FPS, with 30 submitted frames per 60 game ticks. The averages include the slower samples in those sequences. Loading transitions and sequences with a different target rate are excluded. These figures describe the emulator run only.

## Windows Setup

The x64 launcher passed its bundled runtime and package checks. Setup read both a Japanese and a supported English-patched ISO, then copied and verified each on a simulated card. A second run kept matching files and left a test save in place. A mismatched installation ticket failed validation. These checks do not cover every SD reader or Windows configuration.

## Linux and macOS Setup

GitHub built both downloads, then ran them on Ubuntu 22.04, macOS 15 on Apple silicon and macOS 15 on Intel. Each run worked the real window against a mounted FAT32 disk image and an ordinary folder. Setup found the card, copied and read back both files, wrote nothing on a second run, stopped at a file that differed and left a test save alone. It refused a FAT16 volume.

Those runs used a small stand-in for the ISO, because a real disc image can't be uploaded. The ISO check itself is the same code that read both real images on Windows. No physical card or reader has been tested on Linux or macOS. [See the checks](../tests/setup/check_portable.py)

## Still open

- A complete playthrough to the credits, including later saves and load points.
- Any 0.9.1 result on physical hardware, including the 60 FPS option and movie sound on a slow card.
- A first installation of the exact public CIA from FBI on physical hardware and a complete first-save / restart / reload cycle there.
- Subjective sound quality, slider comfort and hardware frame timing during demanding fights.
- Updating from 0.9.0 with FBI on a console, old save compatibility and testing across other card and console models.

If you see a repeatable issue, [report the room, action and display mode](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose). Please keep your game files and saves private.
