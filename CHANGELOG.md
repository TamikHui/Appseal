# CHANGELOG

## [Unreleased]

## [1.3.0] — 2026-12-26

### Added
- Korean, Dutch, Vietnamese, Swedish and Finnish interface translations, bringing Appseal to 20 languages.
- Localized README files for all five new languages; language navigation and language lists are updated throughout the documentation.

### Changed
- The primary “Run” action now stands alone as the prominent application action.
- Application data details and the destructive delete action are grouped at the bottom of the settings page, separate from the frequent launch action. The existing confirmation dialog is retained.

## [1.2.0] — 2026-12-19

### Added
- A banner in the sidebar warns when a saved search folder is not accessible to the Flatpak (outside the granted permissions, or deleted). Its details dialog lists a `flatpak override` command for each folder.

## [1.1.0] — 2026-12-16

### Added
- Main menu in the sidebar header with "Keyboard Shortcuts" (libadwaita 1.8+) and "About Appseal" (`Adw.AboutDialog`).
- Keyboard shortcuts: `Ctrl+F` search, `Ctrl+R` / `F5` refresh the list, `Ctrl+W` close the window, `Ctrl+Q` quit, `Ctrl+?` the shortcuts dialog. The dialog and the accelerators are built from one table, and a test keeps them consistent.
- Symbolic application icon (`io.github.tamikhui.Appseal-symbolic.svg`).
- Tests: menu, actions, accelerators, About and shortcuts dialogs, section heading, button rows, and `tests/test_metadata.py` (version consistency, icons, installed modules).

### Changed
- AppStream metadata now includes the 1.1.0 release entry.
- The minimum libadwaita version is 1.6 (`Adw.ButtonRow`, the `dimmed` style class). The Flatpak runtime already provides it; a source run on an older system prints a clear message.
- "Run" and "Delete…" are now `Adw.ButtonRow` rows in their own group instead of coloured buttons inside ordinary rows.
- The sidebar rows are typed classes (`GlobalRow`, `AppRow`) with public attributes (`info`, `raw_title`, `picture`, `shield`, `target`) instead of private attributes set on plain rows.
- The "Applications" heading is a real list header (`Gtk.ListBox.set_header_func`), not a fake row.
- The "Delete application data" confirmation uses the same `choose()` pattern as "Reset settings" and has a close response.
- `dim-label` is replaced by `dimmed`.

### Fixed
- `po/appseal.pot` and all catalogs are updated: six new strings are translated into every language, and the unused "Run now" string is removed.

## [1.0.2] — 2026-12-13

### Added
- Italian interface translation.
- Separate Brazilian Portuguese (`pt_BR`) and European Portuguese (`pt_PT`) translations, with regional README files.

### Changed
- The language selector and system-locale detection distinguish the two Portuguese variants. Existing saved `pt` preferences are migrated to Brazilian Portuguese.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions: [SemVer](https://semver.org/).

## [1.0.1] — 2026-12-06

### Changed
- The application ID is updated to `io.github.tamikhui.Appseal`; the desktop handlers, icons, internal portal identifiers and developer metadata (`TamikHui`) are updated.

### Added
- Release through GitHub Actions (`release.yml`): a `v*` tag builds `.flatpak` packages for x86_64 and aarch64 and publishes them to Releases together with `SHA256SUMS`. `tools/make-bundle.sh` is added for local builds.
- Adaptive interface: the window works on screens from 360 px wide (phones running Phosh and other mobile shells). Below 550sp the sidebar and the settings are shown one at a time: tapping an application opens its settings, and the "Back" button in the header returns to the list. Nothing changed on a wide screen.
- Minimum window size 360×294. The minimum width used to be 505 px, so the window did not fit on a phone screen. Verified in all 13 languages, including Arabic (right to left).
- Metadata: `<requires><display_length>` (360 px) and `<recommends><control>` are added to `metainfo`, and `X-Purism-FormFactor=Workstation;Mobile;` to the `.desktop` file, so app stores and mobile shells list Appseal as suitable for phones.
- Adaptivity tests (`AdaptiveTests` in `tests/test_gui.py`): collapsing on a narrow screen, navigation on tap and "Back", and the minimum width in all languages.

### Fixed
- On a narrow screen, refreshing the list no longer leaves an empty placeholder if the selected application has disappeared.

## [1.0.0] — 2026-12-02

### Added
- The "File manager: show in folder" permission (`dbus_filemanager`): lets an application talk to `org.freedesktop.FileManager1` on the session bus. Without it, the "Show in Explorer" / "Show in folder" buttons (Tauri, Electron and others) silently did nothing in the sandbox, even though the file chooser dialog (portal) worked. Off by default; translated into all 12 languages.

### Changed
- `./build.sh` and `./build.sh run` no longer run the tests: a test failure in someone else's environment must not block the installation. The tests moved to `./build.sh test`, and `./build.sh check` (tests, then build) is added for developers. CI runs the tests as before.

### Fixed
- The language chosen in the window was not applied after restarting the Flatpak version: by default, `flatpak-builder` moved the `*.mo` files into a separate `.Locale` extension, which contains only the system's languages and is not mounted at `/app/share/locale`, so Appseal could not find the translations and stayed in English. `"separate-locales": false` is added to the manifest, and the translations now live inside the application itself. The lookup of the translation directory is no longer tied to Russian.
- The tests no longer fail with `Errno 107` when cleaning up the temporary directory: the test D-Bus bus is started without system services (gvfs and others), and FUSE mount points are unmounted before the directory is removed.
- The wrapper no longer declares the unused variable `fc_ok` when the file chooser portal is off but the D-Bus bus is needed for something else (shellcheck SC2034).

## [0.1.0] — 2026-12-02

First public release.

### Architectures and verification
- `x86_64` and `aarch64` are supported: the seccomp filter is built for the machine's architecture. On other architectures applications run without the filter, and a warning is written to the log (covered by a test).
- The seccomp and wrapper tests are no longer tied to `x86_64`: system call numbers are taken from the table of the current architecture.
- The command-line test no longer depends on the system language (it used to pass only in a Russian locale).
- CI runs the tests on `x86_64` and `aarch64`, builds the Flatpak for both architectures and saves the packages as artifacts. Checking the translation template in CI requires the `appstream` package (the `metainfo.its` rules for `xgettext`).
- Documentation: the build is described in `docs/BUILDING.md`, and development notes are in `docs/history/`.

### Localization

- **The interface is translated into 13 languages** with `gettext`: Russian, Portuguese, English, German, French, Polish, Arabic, Ukrainian, Turkish, Spanish, Japanese, Chinese (Simplified `zh_CN` and Traditional `zh_TW`). The source language of the strings in the code is now English (`_("...")`), and Russian is an ordinary translation, `po/ru.po`.
- **The default language is the system language** (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`, with GNU gettext rules). `pt_BR`/`pt_PT` → `pt`; `zh_HK`/`zh_MO` → `zh_TW`; `zh_SG` and `zh` → `zh_CN`; an unknown language → English.
- **Language selection in the window**: "All AppImages" → "Shared settings" → "Language" (language names are written in their own language, and the first item is "Follow system"). The value is stored in `settings.json` (`language`, an empty string means follow the system) and applies after a restart.
- Arabic: the right-to-left direction of the interface is set by the program's language, not by the system's.
- Command-line messages, `.desktop` files (`Name`, `Comment`, `Keywords`) and AppStream metadata are translated too: the `*.desktop.in` and `*.metainfo.xml.in` templates are built with `i18n.merge_file`.
- Size units (`B`/`KB`/…) are translated with the `size unit` context (in French: `o`/`Ko`/…).
- Texts assembled from f-strings are rewritten as `{name}` templates so that the word order can be changed in a translation.
- Not translated (they stay in Russian): the `appseal --diagnose` report, the logs (`log.*`) and the texts inside the generated wrapper scripts.
- Tests: `tests/test_i18n.py` checks that the catalogs are complete, the placeholders, that `po/appseal.pot` is up to date, the language selection, and that the code has no Russian strings outside `_()`; `tests/test_gui.py` builds the window in every language. They need `msgfmt`.
- Instructions for translators: `docs/TRANSLATING.md`.

### Strict defaults

- **Toggles**: if a switch is returned to the inherited value, the override is removed and the "reset" arrow disappears (it used to remain).
- **Dark theme with "Portal: appearance settings" on**: GTK3/WebKitGTK (Tauri applications such as compressO) do not read the color scheme from the portal, and the host's dconf is not visible in the sandbox, so the application stayed light. Now, with `color-scheme = prefer-dark`, the wrapper passes `GTK_THEME=<your theme>:dark` (if you have not set the variable) and, with a private HOME, maintains `gtk-3.0/settings.ini` with `gtk-application-prefer-dark-theme=1`: the file is marked `# appseal-managed`, is removed when you return to the light scheme, and a foreign `settings.ini` (or the application's own) is never overwritten. Wrapper version: 12.
- **The "Videos", "Music" and "Documents" folders** (`filesystem_videos`, `filesystem_music`, `filesystem_documents`, off by default). Applications such as compressO save the result *next to* the source file; this is impossible through the document portal — the output stays a hidden `.xdp-…` file and does not get a real name. The solution: turn on the needed folder and turn off "Portal: file chooser". Wrapper version: 9.
- **Private HOME by default** (`filesystem_home: false`): personal files, keys and browser profiles are not visible to the application. "Downloads" stays available. For applications that need the whole `~`, the "Home folder" switch is turned on with one click. Profiles that already exist store only your changes, so the new value applies to them as well.
- **File chooser portal** (`portal_filechooser`, on by default): the "Open/Save" dialogs are shown by the system, and the application receives only the selected files through the document portal (`$XDG_RUNTIME_DIR/doc`). For this, the D-Bus proxy is started in its own `bwrap` with `/.flatpak-info`, and `bwrapinfo.json` is written for the application (this is how the portal recognizes the application, as in Flatpak); `GTK_USE_PORTAL=1` is set inside. If there is no document portal or `xdg-dbus-proxy`, the application starts without it, with no errors.
- **Files from the command line**: with a private HOME, paths and `file://` addresses passed to the application (double click, "Open With", dragging onto the launcher) are connected into the sandbox automatically — only those files, not the whole folder.
- Wrapper format version 8: old wrappers are updated when the window starts.

### Temporary files on disk

- **AppImage extraction and `/var/tmp` now live on disk, not in RAM.** On every launch, the wrapper creates the folder `~/.cache/appseal/tmp/<PID>`, mounts it as `/var/tmp` and sets `TMPDIR=/var/tmp` (the AppImage runtime extracts itself into `$TMPDIR`). Heavy images (video editors, games) no longer take up memory.
- The folder is removed on exit; leftovers of crashed launches (the process no longer exists) are cleaned up at the next launch. If the cache is not writable, the wrapper quietly falls back to memory.
- The "Temporary files on disk" switch (on by default) is in the "Features" group. `/tmp` stays in memory.
- The wrapper no longer does `exec`: it waits for the application and cleans up after it (one cleanup together with the D-Bus proxy); the exit code and signals are preserved. Wrapper format version 7: old wrappers update themselves.

### Convenience and documentation

- **AppImage search folders** are edited in the window ("All AppImages"); they are stored in `~/.config/appseal/settings.json`.
- **"Launch log"**: the path can be selected and copied, there is an "Open" button; if an application crashes, the notification has an "Open log" button.
- **"App data"**: the size of the private home folder and a "Delete…" button with confirmation.
- The documentation (`docs/history/SUMMARY.md`, `docs/history/PERSISTENCE_FIX.md`, `docs/BUILDING.md`) is brought in line with the code: the identifier is based on the name without the version, not on the name and size.

### Default protection and launch fixes

#### Default protection
- **The sandbox turns itself on**: every executable AppImage found gets a menu entry in Appseal when the window starts (or with `appseal --sync`). Separate activation is no longer needed. The "Protect all AppImages automatically" switch is in "All AppImages"; protection can be turned off for an individual application, and the automation will not bring it back.
- **Bypassing menu entries are hidden**: entries of AppImageLauncher, Gear Lever and the like that launch the file directly get `NoDisplay=true`; the original is saved in `~/.local/share/appseal/hidden-entries/<id>/` and restored when protection is turned off. Files are not deleted, system entries are not touched, and entries recreated by the manager are hidden again.
- Protected applications show a shield icon in the list. Non-executable files are not protected automatically (no `chmod` without asking).
- `appseal --sync` does the same without a window (for autostart).

#### Fixed
- **Launch diagnostics**: `appseal --diagnose FILE.AppImage` checks the connection to X11 (socket, authorization file, a real handshake with the server) and Wayland outside the sandbox, inside the sandbox and inside the sandbox without seccomp. It is needed when an application crashes with "Failed to initialize GTK": the report shows at which step it breaks.
- **Finding the cause**: `appseal --diagnose --run FILE.AppImage` launches the application in several sandbox variants (without seccomp, without IPC/PID isolation, with a shared /tmp and runtime directory, "almost no sandbox") and shows which restriction breaks the launch. The application window opens and closes several times in the process.
- **"Failed to initialize GTK" (CompressO and others)**: when launched through `flatpak-spawn --host`, `DISPLAY`, `WAYLAND_DISPLAY`, `XAUTHORITY` and `XDG_RUNTIME_DIR` might not reach the host environment. The wrapper now finds them itself (sockets in `/tmp/.X11-unix`, `wayland-N`, `.mutter-Xwaylandauth.*`, `xauth_*`) and writes a diagnostic line to the log. Wrapper format version 4; old wrappers update automatically. The cause of the failure for a specific user is not confirmed; if the error remains, the first line of the launch log is needed.
- Added `tools/diagnose.py`: it goes through the sandbox variants and shows which one breaks the display/GTK. A user's log showed that the display variables do reach the sandbox (`:0`, `wayland-0`, the authorization file), so the original hypothesis was not confirmed; the cause of the GTK error in CompressO remains unknown.
- **Extra `dbus-daemon`/`dbus-launch` processes** stayed after an application was closed: GTK started them itself inside the sandbox. Now, without an allowed bus, `DBUS_SESSION_BUS_ADDRESS` points to a nonexistent unix socket. (The intermediate value `disabled:` broke Tauri applications: "unsupported transport 'disabled'" in `tauri-plugin-single-instance`; fixed.)
- Tauri applications with the single-instance plugin (for example, CompressO) contact the session bus at startup. In a sandbox without D-Bus they crash; for them, ownership of the plugin's name must be allowed in the D-Bus section (`org.<application ID with _ instead of . and ->.SingleInstance`).

### Permission model v2, instant apply, stronger isolation

#### Interface (as in Flatseal)
- **Instant apply**: there is no "Apply" button; every change is saved after ~0.5 s and immediately regenerates the wrapper if integration is on. Unsaved changes are discarded when you switch applications or close the window.
- **"All AppImages"**: shared settings inherited by all applications; for an application you can see that a value is inherited.
- **Reset and undo**: a "Reset" button for an application (with confirmation) and an undo arrow for every changed permission.
- **New sections**: session/system D-Bus (custom names, "listen/call"), environment variables, custom folders (read/write, chosen through a dialog), portals, strict `/etc`, nested sandbox.
- **Search** in the list; the real **names and icons** of applications are taken from the AppImage itself (`.desktop` + icon), extracted in the background inside a separate sandbox and cached.

#### Permission model v2 and identification
- The profile file stores only the differences from the defaults (`{"version": 2, "overrides": {...}}`); layers: built-in → shared → application. v1 profiles are read and migrated automatically (the old file is kept as `*.migrated`).
- The application ID no longer depends on the file size: it is based on the name without the version, architecture and service suffixes. Updating `App-1.0.AppImage` → `App-1.1.AppImage` keeps the settings; the old wrapper and menu entry are carried over.

#### Launch coverage
- `appseal --run FILE [ARGUMENTS…]` — launch in the sandbox according to the profile.
- `io.github.tamikhui.Appseal.Run.desktop` — the handler for AppImage MIME types; the "Open AppImages with Appseal" button sets it as the default. A direct launch of the file from the file manager that bypasses Appseal cannot be intercepted.

#### Isolation
- **seccomp** filter (built without libseccomp): `keyctl`, `bpf`, `perf_event_open`, `kexec_*`, module loading and the like are always blocked; with the nested sandbox off, also `unshare`, `setns`, `mount*`, `chroot`, `pivot_root` and `clone` with namespace flags.
- **D-Bus filtering** through `xdg-dbus-proxy` (if installed): the session and system buses are provided only with explicitly allowed names; the Settings/Notification/OpenURI portals are allowed separately.
- **Strict `/etc`**: instead of the whole `/etc`, a whitelist is passed through (optional).
- AppImage metadata extraction runs in a sandbox without network and without HOME, with checks of symbolic links and file signatures.

#### Tests
- 69 backend tests (including real bwrap, dbus-daemon and xdg-dbus-proxy) and 14 window tests (`xvfb-run python3 -m unittest tests/test_gui.py`).

### Debugging and improvements

#### Fixed
- **Launching through bwrap did not work on Fedora/Arch**: the `/bin`, `/lib` and `/lib64` symlinks were missing, so ELF binaries could not find the loader (`ld-linux`). They are now reproduced from the host.
- **Crash with "Home folder" off**: the AppImage itself was not mounted into the sandbox (`execvp ...: No such file`). It is now always visible (read-only).
- **Crash because of missing paths** (`wayland-0`, `/dev/dri`, `pulse`, `~/Downloads` ...): bwrap exited with an error. `--*-bind-try` is now used.
- **A wrapper created inside Flatpak contained `flatpak-spawn --host`**, which does not exist on the host where the wrapper is launched from the menu. The wrapper is now a self-contained bash script, and `WAYLAND_DISPLAY`, `XDG_RUNTIME_DIR` and `XAUTHORITY` are determined at launch time.
- **The "Pictures" switch did nothing**; the USB switch too. Both now work.
- **The "Downloads"/"Pictures" folders were hardcoded as `~/Downloads`/`~/Pictures`** — on a Russian system these are `~/Загрузки`/`~/Изображения`. They are now read from `user-dirs.dirs`.
- **The host's shared `/tmp`** was passed into the sandbox — it is now a private `tmpfs`; `/tmp` used to be missing entirely when HOME was enabled.
- **DNS did not work** on systems where `/etc/resolv.conf` is a symlink into `/run` (systemd-resolved, NetworkManager).
- **Without FUSE an AppImage did not start** — `APPIMAGE_EXTRACT_AND_RUN=1` is added.
- **"Run" called `bwrap` directly** (it does not exist inside Flatpak) and always reported "Started", even if the application crashed. Now the launch goes through the wrapper on the host, the output is written to `~/.cache/appseal/logs/<id>.log`, and a non-zero exit code is shown in a notification.
- **Launching Appseal again opened a second window** — the existing one is now raised.
- `Permissions.from_dict` could overwrite class methods (`{"save": 1}`) and did not check types; broken JSON was silently replaced with the defaults — it is now saved as `*.corrupt-<time>`. Profile writes are atomic.
- `cleanup_desktop_entries.py` / `reset_desktop_entries.sh` looked for files with a wrong pattern and found nothing. Replaced with `tools/cleanup_entries.py`.
- Metadata: the description in metainfo had been copied from Flatseal (about Flatpak), the `StartupWMClass` in the .desktop file was wrong; `build-dir` was missing from `skip` in the Flatpak manifest.

#### Added
- A new icon (a seal with a shield): the background was cut out of the JPEG, transparency restored, sizes 16–512 + 1024. The mistaken PNG in `hicolor/scalable` is removed.
- A private HOME for the application when the home folder is off (settings are stored in `~/.local/share/appseal/appdata/<id>`).
- Automatic repair of the wrapper when an AppImage is moved (from the saved profile, without duplicates).
- A list refresh button, "Remove integration", a "Select an AppImage" placeholder, notifications instead of a status line.
- Copies of the same AppImage in different folders are shown as one entry.
- Case-insensitive search for `*.AppImage`; the localized downloads folder.
- Automated tests (`tests/`, `meson test`), including running a real bwrap.

#### Intentionally unchanged
- The file name scheme `appseal-<name>-<hash6>`. (The ID formula was changed later, see the "Permission model v2" section; old profiles are migrated automatically.)

## Prehistory (before 0.1.0): Flatseal-Style Persistence Fix

### 2026-10-23

#### Fixed
- **Desktop entry duplication when moving AppImage files** (#issue)
  - Changed AppImage identity calculation from path-based to content-based
  - Moving an AppImage now updates the existing menu entry instead of creating a new one
  - Settings persist across file moves, matching Flatseal behavior

#### Changed
- `src/appimage_manager.py::hash_path()` now uses `filename:filesize` instead of `full_path` for ID generation
  - Stable identity: same file in different locations → same ID
  - Version detection: different file size → new ID (expected behavior)
  - Robust: fallback to filename-only if stat fails

#### Technical Details

**Old behavior:**
```python
hash_path("/home/user/Downloads/app.AppImage")  # → "abc123..."
hash_path("/home/user/Apps/app.AppImage")       # → "def456..." (different!)
# Result: duplicate menu entries
```

**New behavior:**
```python
hash_path("/home/user/Downloads/app.AppImage")  # → "abc123..." (app.AppImage:12345678)
hash_path("/home/user/Apps/app.AppImage")       # → "abc123..." (same!)
# Result: single entry, settings preserved
```

#### Migration

Users with existing duplicate entries should:
1. Update to this version
2. Rebuild and restart Appseal
3. Optionally clean up old entries:
   ```bash
   python3 tools/cleanup_entries.py  # List duplicates
   rm ~/.local/share/applications/appseal-*.desktop
   ```
4. Restart Appseal to regenerate entries with stable IDs

#### Files Modified
- `src/appimage_manager.py` (lines 5-16)

#### Files Added
- `docs/history/PERSISTENCE_FIX.md` - Detailed explanation
- `docs/BUILDING.md` - Build guide (system terminal)
- `tests/test_appseal.py` - Hash logic test script
- `tools/cleanup_entries.py` - Duplicate cleanup utility
- `CHANGELOG.md` - This file

#### Testing
Run automated test:
```bash
python3 -m unittest discover -s tests -v
```

Manual test:
1. Add AppImage via Appseal
2. Configure permissions
3. Move AppImage to different directory
4. Restart Appseal
5. Verify: same entry, same settings, no duplicate

#### References
- Behavior inspired by Flatseal's stable app identification
- Follows XDG Desktop Entry Specification
