# Appseal build guide

Appseal is built as a Flatpak. `x86_64` and `aarch64` (ARM64) are supported: the package is built for the architecture of the machine that runs the build. GitHub Actions builds both variants on native runners and saves the `.flatpak` packages as run artifacts.

## Building in a system terminal

Use a regular system terminal, not the terminal inside a Flatpak build of an editor (for example, VS Code): that sandbox has no access to `flatpak-builder` or to system tools.

### 1. Open a system terminal
For example:
- GNOME Terminal
- Konsole
- or press `Ctrl+Alt+T`

### 2. Install flatpak-builder (if it is not installed yet)

#### Fedora / Fedora Silverblue
```bash
# Regular Fedora
sudo dnf install flatpak-builder

# Fedora Silverblue/Kinoite (immutable)
rpm-ostree install flatpak-builder
# Reboot after the installation
```

#### Ubuntu / Debian
```bash
sudo apt install flatpak-builder
```

#### Arch Linux
```bash
sudo pacman -S flatpak-builder
```

### 3. Build the project

In short: `./build.sh` (build and install without tests), `./build.sh run`, `./build.sh check` (tests first, then build), `./build.sh test`, `./build.sh clean`. The same by hand:
```bash
cd Appseal

# Remove the old build
rm -rf build-dir .flatpak-builder

# Build and install
flatpak-builder --user --install --force-clean build-dir io.github.tamikhui.Appseal.json
```

The first build takes 2-5 minutes (it downloads dependencies).

### 4. Run the application
```bash
flatpak run io.github.tamikhui.Appseal
```

### 5. Check the result

#### Test 1: Check the current .desktop files
```bash
cd Appseal
python3 tools/cleanup_entries.py
```

#### Test 2: Check the behavior when an AppImage is moved
1. Add any AppImage through Appseal
2. Set its permissions (for example, enable access to `/home`)
3. **Move** this AppImage to another folder:
   ```bash
   # Example
   mv ~/Downloads/MyApp.AppImage ~/Applications/
   ```
4. Restart Appseal
5. **Expected result**:
   - ✅ The application appears with the **same settings**
   - ✅ The new path is shown correctly
   - ✅ **No duplicate** in the list

#### Test 3: Check the hashing logic
```bash
cd Appseal
python3 -m unittest discover -s tests -v
```

## Publishing a release (Releases tab)

The `.flatpak` packages for both architectures are built by GitHub Actions (`.github/workflows/release.yml`) on native runners, without emulation:

```bash
git tag v1.0.1
git push origin v1.0.1
```

A few minutes later the Releases tab will contain:

- `appseal-1.0.1-x86_64.flatpak` — regular PCs and laptops;
- `appseal-1.0.1-aarch64.flatpak` — ARM64 (Raspberry Pi, phones, ARM laptops);
- `SHA256SUMS` — checksums.

The release description is taken from the `## [1.0.0]` section of `CHANGELOG.md`. The version in the tag must match `version` in `meson.build` (otherwise the log shows a warning). To run the workflow again for an existing tag: Actions → release → Run workflow.

Installing a package: `flatpak install --user ./appseal-1.0.1-x86_64.flatpak`. The package is built with `--runtime-repo`, so Flatpak offers to add Flathub and download the GNOME runtime by itself.

Locally (for your computer's architecture): `tools/make-bundle.sh`, the result is placed in `dist/`. For another architecture: `tools/make-bundle.sh aarch64` (needs `qemu-user-static` and the GNOME runtime for that architecture; the build is slow).

## Alternative: building with Meson (for development)

If you need fast iteration without Flatpak:

```bash
# Install the dependencies (libadwaita 1.6 or newer; the shortcuts dialog needs 1.8+ and is hidden without it)
sudo dnf install meson ninja-build gettext python3-gobject gtk4 libadwaita

# Build
cd Appseal
meson setup builddir
meson compile -C builddir

# Install locally
meson install -C builddir --destdir=/tmp/appseal-test

# Run
APPSEAL_LOCALEDIR=builddir/po python3 src/appseal.py
```

Without `APPSEAL_LOCALEDIR`, running from source uses English: the translation catalogs (`.mo`) are built by Meson and live in `builddir/po/<language>/LC_MESSAGES/`. You can also set the language for a single run, for example `LANGUAGE=ja LANG=ja_JP.UTF-8`. The build needs GNU gettext (`msgfmt`, `xgettext`) and, for the metadata, the `metainfo.its` rules from the `appstream` package.

**Note**: When run directly through Python, some features may not work (icons, system integration).

## How an application is identified (current)

The identifier does not depend on the path, the version or the file size. The version, architecture and service words are stripped from the file name
(`Obsidian-1.5.3-x86_64.AppImage` → `obsidian`), and the identifier is `sha256("v2:" + name)[:16]` of the resulting name. Therefore:

- moving a file does not create a duplicate menu entry, and the settings are kept;
- updating to a new version keeps the settings, and the wrapper and the menu entry are updated automatically;
- copies of the same application in different folders are shown as one entry.

Old profiles (by name and size) are migrated automatically, the original file is kept as `*.migrated`,
and the application's private home folder moves to the new identifier.

Limitation: the identity is determined by the file name, not by the content — any file with the same name
without a version inherits the profile and the private data of that application.

## Troubleshooting

### flatpak-builder: command not found
Install it with your package manager (see step 2).

### Permission denied during the build
Add the `--user` flag (it is already in the command above).

### Old duplicates are still there
```bash
# See the list
ls ~/.local/share/applications/appseal-*.desktop

# Remove all old entries
rm ~/.local/share/applications/appseal-*.desktop

# Restart Appseal — it will create new entries with the correct IDs
flatpak run io.github.tamikhui.Appseal
```

### The application does not see an AppImage after it was moved
Make sure the new folder is in the search list:
- `~/AppImages`
- `~/Applications`
- `~/Downloads` (or the localized downloads folder)
- `~/.local/bin`

Other folders are added in the Appseal window: "All AppImages" → "AppImage search folders".

## Change status (historical note)

✅ **Code changed**: `src/appimage_manager.py`  
✅ **Tests created**: `tests/test_appseal.py`, `tools/cleanup_entries.py`  
✅ **Documentation**: `history/PERSISTENCE_FIX.md`, `BUILDING.md`  
⏳ **Required**: Rebuild in a system terminal  
⏳ **Required**: Testing on real AppImages

## Dependencies and tests

- Required on the **host**: `bubblewrap`, `bash`. To run from Flatpak: `flatpak-spawn` (available in the sandbox).
- Optional, but needed for D-Bus filtering: `xdg-dbus-proxy` (`dnf install xdg-dbus-proxy` / `apt install xdg-dbus-proxy`). Without it, the D-Bus sections in the window are disabled, and buses are passed through entirely or not at all.
- To make Appseal the AppImage handler: `xdg-utils` (`xdg-mime`).

```bash
python3 -m unittest discover -s tests -v                    # backend
xvfb-run -a python3 -m unittest tests/test_gui.py -v        # window (needs GTK 4, libadwaita, PyGObject)
meson setup _build && meson test -C _build
```

## Known limitations

- Launching `./App.AppImage` directly from a terminal or a file manager bypasses Appseal; the sandbox applies only when launching through the menu, `appseal --run` or the assigned MIME handler.
- seccomp does not block `ptrace` and `io_uring`; the filter complements namespace isolation but does not replace it.
- While the network is enabled, the host's abstract unix sockets are reachable (shared network namespace).
- X11 access lets an application read the input of other X11 clients; use Wayland for isolation.
- The defaults are strict where it matters most: the application gets a **private HOME** (`~/.local/share/appseal/appdata/<id>`), only the Downloads folder is available, the D-Bus bus is closed, and a file can be opened through the file chooser portal or by passing it to the application (double click, "Open With", dragging onto the launcher). Network, X11/Wayland, audio, GPU and the full `/etc` stay permissive (many applications would not start otherwise); "Strict /etc" is enabled manually.
- The file chooser portal works only when the document portal (`xdg-document-portal`, present in GNOME/KDE with `xdg-desktop-portal`) is running and `xdg-dbus-proxy` is installed. The application must use the portal itself: GTK and some Electron apps do so with `GTK_USE_PORTAL=1` (Appseal sets it); programs that show their own file dialog will see only the private HOME — enable "Home folder" for them or add a folder manually. The portal's operation was verified by building `/.flatpak-info` and `bwrapinfo.json` from the `xdg-desktop-portal` sources, but not on a real desktop.
- A closed HOME by default means that an application used to keeping files in `~` (ComfyUI models, settings in `~/.config/<App>`) sees an empty profile after Appseal is updated. Enable "Home folder" for it or copy what you need to `~/.local/share/appseal/appdata/<id>`.
- GPU, camera, USB, real portals and operation inside a real Flatpak were verified only against the generated commands, not on real hardware.
- The application's identity is its file name without the version: any file with the same name (for example, `obsidian-*.AppImage` from Downloads) gets the profile and the private HOME of that application. The content is not checked.
- seccomp answers EPERM to all calls of the 32-bit ABI (ia32) and blocks `modify_ldt`, so 32-bit helpers inside an AppImage and Wine-based builds may not work.
- A profile with an unknown format version is kept as `*.unsupported-<time>`, and the application temporarily works with the default settings.
- Only entries in `~/.local/share/applications` whose `Exec` leads to the same AppImage are hidden. System entries, Flatpak entries and launching a file by double click (without an assigned handler) are not affected. Do not delete the original AppImage: the wrapper launches exactly that file.
- Temporary files (`/var/tmp`, AppImage extraction) are placed on disk in `~/.cache/appseal/tmp/<PID>`; `/tmp` stays in memory. If an application ignores `TMPDIR` and writes straight to `/tmp`, it still uses memory. You need free space of roughly the size of the unpacked image for each running instance.
- Auto-protection runs when the window starts and with `appseal --sync`. If an AppImage is added while Appseal is closed, its entry appears the next time the window starts or `--sync` runs (it can be added to session autostart).

## Diagnostics: "the window does not open in the sandbox"

In a regular terminal on the host (not inside Flatpak):

```bash
python3 tools/diagnose.py                          # display probe inside the sandbox
python3 tools/diagnose.py ~/AppImages/App.AppImage # plus launching the AppImage itself (windows may flash)
```

The script runs 10 sandbox variants (without seccomp, X11 only, Wayland only, without network, without the home folder, without `--unshare-ipc/pid`, without `--new-session`, everything off) and shows in which of them the display and GTK work. It installs and changes nothing.
