# Third-party notices

The player reads the game from the owner's disc image. No Sony, Disney or Square Enix disc content, English patch, save data or DSP dump is distributed with these packages. The port supplies its own HOME Menu medallion and a silent PCM16 banner (no music or chime).

## Port and runtime

| Project | Contribution | Terms |
| --- | --- | --- |
| [kh1-decomp](https://github.com/ShayVD/kh1-decomp) | Game code work by the kh1-decomp contributors, revision `ef76e1f99dfb7f37b24155dcb4e5024e80907632` | [MIT](LICENSES/KH1-decomp.txt) |
| [KH1 Vita](https://github.com/ShayVD/kh1-vita) | Host runtime and reference port by the kh1-decomp contributors, revision `f8bb49a9de10e0fb2dcfc03a6b7c2fab9b5079c6` | [MIT](LICENSES/KH1-Vita.txt) |
| vita-port-kit | Reference components by Shay van Dam and contributors, revision `ae8c3140f3cce45023f4e213288f942d42d170f4` | [MIT](LICENSES/vita-port-kit.txt) |
| [libctru](https://github.com/devkitPro/libctru) | 3DS system interface by the libctru contributors | [zlib-style terms](LICENSES/libctru.txt) |
| [Citro3D](https://github.com/devkitPro/citro3d) | PICA200 graphics by fincs and contributors | [zlib](LICENSES/Citro3D.txt) |
| [OpenDSP](https://github.com/Cellenseres/OpenDSP) | Audio firmware fallback by Cellenseres, revision `781c8a3bf22f3d661b304f309526fb19120caf80` | [BSD 2-Clause](LICENSES/OpenDSP.txt) and [minimp3 notice and CC0 terms](LICENSES/minimp3.txt) |
| [pycgfx](https://github.com/skyfloogle/pycgfx) | HOME Menu conversion tool by Floogle, revision `6c2e0cd53a5f4c3265b9aa9a1f30806f8291116e` | [MIT](LICENSES/pycgfx.txt) |

Bryan Adams (BryanKAdamsTV) maintains the New Nintendo 3DS adaptation and the native graphics and audio modules used from his 3DS SDK 0.3.0.

### Compiler runtime

The player was built with devkitARM r66, GCC 15.1.0. Runtime components from libgcc and libstdc++ carry [GNU GPL version 3](LICENSES/GCC-GPL-3.0.txt) with the [GCC Runtime Library Exception 3.1](LICENSES/GCC-RUNTIME-EXCEPTION.txt). See the [GCC runtime license information](https://gcc.gnu.org/onlinedocs/libstdc%2B%2B/manual/license.html).

The C, math and platform runtime libraries use components from [newlib](https://sourceware.org/newlib/) and [devkitPro](https://github.com/devkitPro/buildscripts/tree/24164cca86afaceaf37ad1a8ae6c204ff6049d85/dkarm-eabi). File-specific terms apply. The distribution includes the [newlib notices](LICENSES/NEWLIB.txt), [libgloss notices](LICENSES/LIBGLOSS.txt) and [additional source notices](LICENSES/NEWLIB-SUPPLEMENT.txt).

## Setup

Each desktop utility includes a self-contained Python and Tcl/Tk runtime. These desktop components are separate from the 3DS application.

| Component | Terms |
| --- | --- |
| Setup scripts and launcher marked MIT | [MIT](LICENSES/Setup-MIT.txt) |
| CPython 3.14.2 (Windows), 3.13.18 (Linux, macOS) and standard library | [Python license and included notices](LICENSES/Python.txt) |
| Tcl and Tk 8.6.15 (Windows), 9.0 (Linux, macOS) | [Tcl terms](LICENSES/Tcl.txt) · [Tk terms](LICENSES/Tk.txt) |
| libffi | [License](LICENSES/libffi.txt) |
| Expat | [License](LICENSES/Expat.txt) |
| zlib-ng | [License](LICENSES/zlib-ng.txt) |

The Linux and macOS runtimes come from [python-build-standalone](https://github.com/astral-sh/python-build-standalone). They link further libraries, such as OpenSSL and, on Linux, the X11 client libraries. Their license texts are in the `licenses` folder inside each bundled runtime.

Each contributor retains their rights. The [project license](LICENSE.md) preserves the permissions in the licenses above.
