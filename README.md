# ClauGram — an unofficial Telegram client

**ClauGram is an unofficial desktop app that uses the [Telegram API][telegram_api].
It is not affiliated with or endorsed by Telegram.**

This is a modified version of [Telegram Desktop][upstream] (GPLv3 §5(a) notice:
modified by the ClauGram project, 2026). The complete corresponding source for
every ClauGram binary is [this repository][claugram]; every upstream file we
modify is listed in [docs/PATCHES.md](docs/PATCHES.md), and the upstream base
version is stated in every release.

The source code is published under **GPLv3 with the OpenSSL exception**, available
[here][license].

## What ClauGram is

A fork of Telegram Desktop focused on:

- **Trust** — signed and notarized builds on Windows, macOS and Linux, with SLSA
  build provenance and SBOMs on every release ([SECURITY.md](SECURITY.md)).
- **UX** — a distinctive visual identity, three-state theming (System/Light/Dark),
  a command palette (Ctrl+K), compact density, and productivity features.
- **ToS compliance** — no ghost mode, no anti-delete, no ad removal. Ever.
  ([CONTRIBUTING.md](CONTRIBUTING.md))
- **Staying current** — a nightly bot merges upstream so ClauGram tracks new
  Telegram Desktop releases closely.

Status: **pre-release scaffold** — the ClauGram module and pipeline are being built.
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the design.

## Supported systems

- Windows 10 (1809+) and Windows 11, 64-bit
- macOS 13 and above (universal)
- Linux 64-bit (glibc 2.28+; AppImage / Flatpak planned)

The legacy Windows 7 / 32-bit configuration of upstream is not supported.

## Building

See [docs/BUILDING-CLAUGRAM.md](docs/BUILDING-CLAUGRAM.md) (deltas), on top of
upstream's instructions: [Windows][win] · [macOS][mac] · [Linux][linux].

You need your own Telegram API credentials from
[my.telegram.org](https://my.telegram.org) — see
[docs/api_credentials.md](docs/api_credentials.md). Never commit them.

## Third-party

* Qt 6 ([LGPL](http://doc.qt.io/qt-6/lgpl.html)) slightly patched
* OpenSSL 3.2.1 ([Apache License 2.0](https://openssl-library.org/source/license/apache-license-2.0.txt))
* WebRTC ([New BSD License](https://github.com/desktop-app/tg_owt/blob/master/LICENSE))
* zlib ([zlib License](http://www.zlib.net/zlib_license.html))
* LZMA SDK 9.20 ([public domain](http://www.7-zip.org/sdk.html))
* liblzma ([public domain](http://tukaani.org/xz/))
* Google Breakpad ([License](https://chromium.googlesource.com/breakpad/breakpad/+/master/LICENSE))
* Google Crashpad ([Apache License 2.0](https://chromium.googlesource.com/crashpad/crashpad/+/master/LICENSE))
* GYP ([BSD License](https://github.com/bnoordhuis/gyp/blob/master/LICENSE))
* Ninja ([Apache License 2.0](https://github.com/ninja-build/ninja/blob/master/COPYING))
* OpenAL Soft ([LGPL](https://github.com/kcat/openal-soft/blob/master/COPYING))
* Opus codec ([BSD License](http://www.opus-codec.org/license/))
* FFmpeg ([LGPL](https://www.ffmpeg.org/legal.html))
* Guideline Support Library ([MIT License](https://github.com/Microsoft/GSL/blob/master/LICENSE))
* Range-v3 ([Boost License](https://github.com/ericniebler/range-v3/blob/master/LICENSE.txt))
* Open Sans font ([Apache License 2.0](http://www.apache.org/licenses/LICENSE-2.0.html))
* Vazirmatn font ([SIL Open Font License 1.1](https://github.com/rastikerdar/vazirmatn/blob/master/OFL.txt))
* Emoji alpha codes ([MIT License](https://github.com/joypixels/emoji-toolkit/blob/master/extras/alpha-codes/LICENSE.md))
* xxHash ([BSD License](https://github.com/Cyan4973/xxHash/blob/dev/LICENSE))
* QR Code generator ([MIT License](https://github.com/nayuki/QR-Code-generator#license))
* CMake ([New BSD License](https://github.com/Kitware/CMake/blob/master/Copyright.txt))
* Hunspell ([LGPL](https://github.com/hunspell/hunspell/blob/master/COPYING.LESSER))
* zxcvbn-c ([MIT License](https://github.com/tsyrogit/zxcvbn-c/blob/master/LICENSE.txt))
* twidget ([BSD 3-Clause License](https://github.com/TelegramMessenger/twidget/blob/main/LICENSE))
* litehtml ([BSD 3-Clause License](https://github.com/litehtml/litehtml/blob/master/LICENSE))
* Gumbo ([Apache License 2.0](https://github.com/google/gumbo-parser/blob/master/COPYING))
* Nova ([Mozilla Public License 2.0](https://github.com/trynova/nova/blob/main/LICENSE.md))
* FrequencyWords by Hermit Dave ([Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/))

[//]: # (LINKS)
[claugram]: https://github.com/alexto9090/claugram
[upstream]: https://github.com/telegramdesktop/tdesktop
[telegram_api]: https://core.telegram.org
[license]: LICENSE
[win]: docs/building-win.md
[mac]: docs/building-mac.md
[linux]: docs/building-linux.md
