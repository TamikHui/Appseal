<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="128" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

[![tests](https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg)](https://github.com/TamikHui/Appseal/actions/workflows/tests.yml) [![Get it on FlatPark](https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white)](https://flatpark.org/apps/io.github.tamikhui.Appseal/)

**English** · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [Українська](README.uk.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

A graphical sandbox manager for AppImage, in the spirit of [Flatseal](https://github.com/tchx84/Flatseal).
Every AppImage is launched through [bubblewrap](https://github.com/containers/bubblewrap) with exactly the permissions you give it.

## Features

- Per-application permissions plus shared settings under "All AppImages". If a value matches the shared one, the override is removed automatically.
- Private home folder by default. You can open Downloads, Pictures, Videos, Music, Documents, or the whole `~` separately.
- Network, X11/Wayland sockets, audio (PulseAudio/PipeWire), GPU, KVM, USB, cameras.
- Portals with D-Bus filtering: file chooser, appearance (theme), notifications, opening links, and your own service names.
- System call filter (seccomp), isolated `/tmp`, and a choice of nested sandboxes.
- Changes apply instantly. Appseal maintains the launcher script in `~/.local/bin` and the application menu entry for you.
- Settings are kept when you move an AppImage to another folder.
- Interface in 15 languages; the system language is used by default (see [Languages](#languages)).
- Adaptive window: works on screens from 360 px wide, including phones. On a narrow screen the app list and the settings are shown one after the other; on a wide screen, side by side.

## Languages

Russian, Brazilian Portuguese, European Portuguese, Italian, English, German, French, Polish, Arabic, Ukrainian, Turkish, Spanish, Japanese, Simplified Chinese and Traditional Chinese.

- **Default:** Appseal uses the system language (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). If there is no translation for it, the interface is in English.
- **Manual choice:** All AppImages → Shared settings → Language. Language names are shown in their own language. The choice takes effect after a restart; "System default" restores automatic selection.
- Arabic is displayed right to left.
- Messages printed by `appseal --run` are translated, as is the `--sync` summary; individual `--sync` error messages are not translated yet. The `--diagnose` report and Appseal's own messages in logs and generated wrapper scripts are currently English-only (not translated).

To add or fix a translation, see [docs/TRANSLATING.md](docs/TRANSLATING.md).

## Installation

Supported CPUs: `x86_64` and `aarch64` (ARM64). The host needs `bubblewrap` and `xdg-dbus-proxy` (the latter is required for portals).

**From a prebuilt package (easiest).** Download the file for your CPU from the [Releases](https://github.com/TamikHui/Appseal/releases) page and install it:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # regular PCs and laptops
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Run `uname -m` to see your architecture. Flatpak downloads the GNOME runtime from Flathub by itself. To verify a download: `sha256sum -c SHA256SUMS --ignore-missing`.

**From source:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # build the Flatpak, install and launch it (tests are not run)
```

More about building: [docs/BUILDING.md](docs/BUILDING.md) (in Russian).

## How it works

Appseal does not launch applications itself. For each AppImage it writes a wrapper script (`~/.local/bin/appseal-<name>-<hash>`) and a `.desktop` file. The script assembles the `bwrap` arguments from your permissions and starts the AppImage. Profiles are stored in `~/.config/appseal/profiles/`.

## Known limitations

- **Saving next to the source file.** With "Portal: file chooser" the application only receives the file you picked and cannot create a new one beside it, so the result stays as a hidden `.xdp-…` file. For such apps (for example compressO), enable the folder you need, such as Videos, and turn the file chooser portal off, or pick an output folder in the app's own settings.
- **Dark theme in GTK3/WebKitGTK.** These apps do not read the color scheme from the portal, so when "Portal: appearance" is on, Appseal passes them the dark scheme through `GTK_THEME` and the `gtk-3.0/settings.ini` file.
- The project has been tested on Fedora Atomic. Other distributions may behave differently; bug reports are welcome.
- **"Show in folder" button.** Applications (compressO and other Tauri/Electron apps) ask the host to highlight a file via `org.freedesktop.FileManager1`. This is blocked in the sandbox by default: turn on "File manager: show in folder". The file manager window opens on the host, so it can only find the file by its real path. If the app saved its result in its private home (`~/.local/share/appseal/appdata/<id>`), the wrong place will open. In such cases choose an output folder from the available ones (for example Videos).
- **Phones.** Adaptivity has been verified automatically (360 px window, collapsing panes, the Back button, all languages) but not on a real phone. Touch input, the on-screen keyboard and running under Phosh should be tested on a device.
- **Other architectures.** The system call filter (seccomp) is built only for `x86_64` and `aarch64`. On `riscv64` or 32-bit ARM, for example, applications run without it: the "System call filter" switch does nothing and a warning appears in the log.

## Security of Appseal itself

To run `bwrap` on the host, the Flatpak version needs `--filesystem=home` and `--talk-name=org.freedesktop.Flatpak`. These are broad permissions, and you trust Appseal itself with them, not only the applications inside the sandbox.

## Tests

Tests are for developers and are not run during a normal installation.

```bash
./build.sh test       # tests only
./build.sh check      # tests, then build and install
```

Integration tests run the real `bwrap` and `xdg-dbus-proxy` and are skipped if they are missing. Localization and window tests need `msgfmt` (the `gettext` package); checking the translation template also needs the `metainfo.its` rules (the `appstream` package). In CI the tests run on `x86_64` and `aarch64`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). Changes are listed in [CHANGELOG.md](CHANGELOG.md) (in Russian).
