# What the beta has passed

[Beta 0.9.0 downloads](https://github.com/BryanKAdams/KingdomHearts3DS/releases/tag/v0.9.0) · [Player guide](GUIDE.md) · [Known issues](../CHANGELOG.md#known-issues)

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

## Still open

- A complete playthrough to the credits, including later saves and load points.
- A first installation of the exact public CIA from FBI on physical hardware and a complete first-save / restart / reload cycle there.
- Subjective sound quality, slider comfort and hardware frame timing during demanding fights.
- Upgrades from private builds, old save compatibility and testing across other card and console models.

If you see a repeatable issue, [report the room, action and display mode](https://github.com/BryanKAdams/KingdomHearts3DS/issues/new/choose). Please keep your game files and saves private.
