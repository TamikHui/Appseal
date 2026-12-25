<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Control what your AppImages can access.</strong><br>
  A graphical sandbox manager for AppImage on Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>

**English** · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal is a graphical permission manager for **AppImage applications**. It launches each AppImage through [bubblewrap](https://github.com/containers/bubblewrap) using the permissions you choose.

Think of [Flatseal](https://github.com/tchx84/Flatseal), but for AppImage: Flatseal manages Flatpak permissions; Appseal gives you per-application control over AppImage sandboxes.

<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal application list and permission settings">
  <img src="screen2.png" width="32%" alt="Appseal shared and per-application settings">
  <img src="screen3.png" width="32%" alt="Appseal additional sandbox options">
</p>

## Get Appseal

- **[Install from FlatPark](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — browse the app listing.
- **[Download the latest release](https://github.com/TamikHui/Appseal/releases)** — prebuilt Flatpak packages for `x86_64` and `aarch64`.

## Why Appseal?

- **Control each application separately.** Set permissions per AppImage or use shared defaults for all AppImages.
- **Keep your home folder private.** Open only the folders an application needs: Downloads, Pictures, Videos, Music, Documents, or the whole home directory.
- **Choose device and desktop access.** Manage network, X11/Wayland sockets, audio (PulseAudio/PipeWire), GPU, KVM, USB and cameras.
- **Configure desktop portals.** Control file chooser, appearance, notifications, opening links and D-Bus service access.
- **Add extra isolation.** Use a seccomp system-call filter, an isolated `/tmp` and nested sandboxes.
- **Apply changes immediately.** Appseal maintains launcher scripts in `~/.local/bin` and application-menu entries.
- **Keep settings when files move.** Profiles are associated with the application, not its current folder.
- **Use it in your language.** The interface supports 20 languages and follows the system language by default.
- **Use a responsive interface.** The window adapts to screens from 360 px wide, including narrow and mobile-sized displays.

## Installation

Supported architectures: `x86_64` and `aarch64` (ARM64). The host needs `bubblewrap` and `xdg-dbus-proxy` (the latter is required for portals).

### From a prebuilt package

Download the package for your CPU from [GitHub Releases](https://github.com/TamikHui/Appseal/releases), then install it:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # regular PCs and laptops
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Run `uname -m` to check your architecture. Flatpak downloads the GNOME runtime from Flathub automatically. To verify a download, run:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### From source

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # build the Flatpak, install and launch it (tests are not run)
```

See [docs/BUILDING.md](docs/BUILDING.md) for more about building (in Russian).

## How it works

Appseal does not launch applications itself. For each AppImage it creates a wrapper script (`~/.local/bin/appseal-<name>-<hash>`) and a `.desktop` file. The wrapper assembles the `bwrap` arguments from the permissions you configured, then starts the AppImage. Profiles are stored in `~/.config/appseal/profiles/`.

## Security and trust

Appseal uses bubblewrap to isolate the AppImage processes. **The Appseal Flatpak package itself needs broad permissions** — `--filesystem=home` and `--talk-name=org.freedesktop.Flatpak` — so it can invoke `bwrap` on the host and maintain launchers and profiles.

These permissions are granted to Appseal itself. Installing Appseal therefore means trusting Appseal with them, in addition to choosing what each sandboxed AppImage may access. Review the permissions and the [source code](https://github.com/TamikHui/Appseal) before installing.

## Languages

Russian, Brazilian Portuguese, European Portuguese, Italian, English, German, French, Polish, Arabic, Ukrainian, Turkish, Spanish, Japanese, Simplified Chinese and Traditional Chinese. Korean, Dutch and Vietnamese are also available. Swedish and Finnish are also available.

- **Automatic:** Appseal uses the system language (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). If there is no translation for it, the interface is in English.
- **Manual:** All AppImages → Shared settings → Language. Language names are shown in their own language. The choice takes effect after a restart; "System default" restores automatic selection.
- Arabic is displayed right to left.
- Messages printed by `appseal --run` are translated, as is the `--sync` summary. Individual `--sync` error messages are not translated yet. The `--diagnose` report and Appseal's own messages in logs and generated wrapper scripts are currently English-only.

To add or fix a translation, see [docs/TRANSLATING.md](docs/TRANSLATING.md).

## Known limitations

- **Saving next to the source file.** With "Portal: file chooser" the application only receives the file you picked and cannot create a new one beside it, so the result stays as a hidden `.xdp-…` file. For such apps (for example compressO), enable the folder you need, such as Videos, and turn the file chooser portal off, or pick an output folder in the app's own settings.
- **Dark theme in GTK3/WebKitGTK.** These apps do not read the color scheme from the portal, so when "Portal: appearance" is on, Appseal passes them the dark scheme through `GTK_THEME` and the `gtk-3.0/settings.ini` file.
- The project has been tested on Fedora Atomic. Other distributions may behave differently; bug reports are welcome.
- **"Show in folder" button.** Applications (compressO and other Tauri/Electron apps) ask the host to highlight a file via `org.freedesktop.FileManager1`. This is blocked in the sandbox by default: turn on "File manager: show in folder". The file manager window opens on the host, so it can only find the file by its real path. If the app saved its result in its private home (`~/.local/share/appseal/appdata/<id>`), the wrong place will open. In such cases choose an output folder from the available ones (for example Videos).
- **Phones.** Adaptivity has been verified automatically (360 px window, collapsing panes, the Back button, all languages) but not on a real phone. Touch input, the on-screen keyboard and running under Phosh should be tested on a device.
- **Other architectures.** The system call filter (seccomp) is built only for `x86_64` and `aarch64`. On `riscv64` or 32-bit ARM, for example, applications run without it: the "System call filter" switch does nothing and a warning appears in the log.

## Tests

Tests are for developers and are not run during a normal installation.

```bash
./build.sh test       # tests only
./build.sh check      # tests, then build and install
```

Integration tests run the real `bwrap` and `xdg-dbus-proxy` and are skipped if they are missing. Localization and window tests need `msgfmt` (the `gettext` package); checking the translation template also needs the `metainfo.its` rules (the `appstream` package). In CI the tests run on `x86_64` and `aarch64`.

## License

GPL-3.0-or-later, see [LICENSE](LICENSE). Changes are listed in [CHANGELOG.md](CHANGELOG.md) (in Russian).
