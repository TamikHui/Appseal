<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Bestimmen Sie, worauf Ihre AppImages zugreifen dürfen.</strong><br>
  Grafische Sandbox-Verwaltung für AppImage unter Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · **Deutsch** · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Eine grafische Sandbox-Verwaltung für AppImage im Geist von [Flatseal](https://github.com/tchx84/Flatseal).
Jedes AppImage wird über [bubblewrap](https://github.com/containers/bubblewrap) mit genau den Berechtigungen gestartet, die Sie ihm erteilt haben.


<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal-Anwendungsliste und Berechtigungen">
  <img src="screen2.png" width="32%" alt="Gemeinsame und anwendungsspezifische Einstellungen">
  <img src="screen3.png" width="32%" alt="Weitere Appseal-Sandbox-Optionen">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Über FlatPark installieren</a> · <a href="https://github.com/TamikHui/Appseal/releases">Neueste Version herunterladen</a></strong>
</p>

## Funktionen

- Berechtigungen pro Anwendung und gemeinsame Einstellungen unter «Alle AppImages». Stimmt ein Wert mit dem gemeinsamen überein, wird die Abweichung automatisch entfernt.
- Standardmäßig ein privater Persönlicher Ordner. Downloads, Bilder, Videos, Musik, Dokumente oder das ganze `~` lassen sich einzeln freigeben.
- Netzwerk, X11-/Wayland-Sockets, Audio (PulseAudio/PipeWire), GPU, KVM, USB, Kameras.
- Portale mit D-Bus-Filterung: Dateiauswahl, Erscheinungsbild (Design), Benachrichtigungen, Öffnen von Links sowie eigene Dienstnamen.
- Systemaufruf-Filter (seccomp), isoliertes `/tmp` und die Wahl verschachtelter Sandboxes.
- Änderungen werden sofort übernommen. Appseal pflegt das Startskript in `~/.local/bin` und den Eintrag im Anwendungsmenü selbst.
- Die Einstellungen bleiben erhalten, wenn Sie ein AppImage in einen anderen Ordner verschieben.
- Oberfläche in 20 Sprachen; standardmäßig wird die Systemsprache verwendet (siehe [Sprachen](#sprachen)).
- Adaptives Fenster: funktioniert ab 360 px Bildschirmbreite, auch auf Smartphones. Auf schmalen Bildschirmen werden Anwendungsliste und Einstellungen nacheinander gezeigt, auf breiten nebeneinander.

## Sprachen

Russisch, brasilianisches Portugiesisch, europäisches Portugiesisch, Italienisch, Englisch, Deutsch, Französisch, Polnisch, Arabisch, Ukrainisch, Türkisch, Spanisch, Japanisch, vereinfachtes Chinesisch und traditionelles Chinesisch. Außerdem sind Koreanisch, Niederländisch und Vietnamesisch verfügbar. Schwedisch und Finnisch sind ebenfalls verfügbar.

- **Standard:** Appseal verwendet die Systemsprache (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Gibt es dafür keine Übersetzung, erscheint die Oberfläche auf Englisch.
- **Manuelle Wahl:** Alle AppImages → Gemeinsame Einstellungen → Sprache. Die Sprachnamen werden in der jeweiligen Sprache angezeigt. Die Wahl gilt nach einem Neustart; «Systemstandard» stellt die automatische Auswahl wieder her.
- Arabisch wird von rechts nach links dargestellt.
- Die von `appseal --run` ausgegebenen Meldungen werden übersetzt, ebenso die Zusammenfassung von `--sync`; einzelne Fehlermeldungen von `--sync` sind jedoch noch nicht übersetzt. Der Bericht von `--diagnose` sowie die Appseal-eigenen Meldungen in Protokollen und generierten Wrapper-Skripten sind derzeit nur auf Englisch verfügbar.

Wie Sie eine Übersetzung ergänzen oder korrigieren, steht in [docs/TRANSLATING.md](docs/TRANSLATING.md) (auf Russisch, mit englischer Kurzfassung).

## Installation

Unterstützte Prozessoren: `x86_64` und `aarch64` (ARM64). Auf dem Host müssen `bubblewrap` und `xdg-dbus-proxy` vorhanden sein (Letzteres wird für die Portale benötigt).

**Aus einem fertigen Paket (am einfachsten).** Laden Sie die Datei für Ihren Prozessor von der Seite [Releases](https://github.com/TamikHui/Appseal/releases) herunter und installieren Sie sie:

```bash
flatpak install --user ./appseal-<Version>-x86_64.flatpak    # übliche PCs und Notebooks
flatpak install --user ./appseal-<Version>-aarch64.flatpak   # ARM64
```

Ihre Architektur zeigt `uname -m`. Flatpak lädt die GNOME-Laufzeitumgebung selbst von Flathub herunter. Download prüfen: `sha256sum -c SHA256SUMS --ignore-missing`.

**Aus dem Quellcode:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # Flatpak bauen, installieren und starten (Tests laufen nicht)
```

Mehr zum Bauen: [docs/BUILDING.md](docs/BUILDING.md) (auf Russisch).

## Wie es funktioniert

Appseal startet Anwendungen nicht selbst. Für jedes AppImage schreibt es ein Startskript (`~/.local/bin/appseal-<Name>-<Hash>`) und eine `.desktop`-Datei. Das Skript stellt aus Ihren Berechtigungen die `bwrap`-Argumente zusammen und startet das AppImage. Die Profile liegen in `~/.config/appseal/profiles/`.

## Bekannte Einschränkungen

- **Speichern neben der Originaldatei.** Über «Portal: Dateiauswahl» erhält die Anwendung nur die gewählte Datei und kann daneben keine neue anlegen; das Ergebnis bleibt als versteckte Datei `.xdp-…` liegen. Für solche Anwendungen (zum Beispiel compressO) geben Sie den benötigten Ordner frei, etwa «Videos», und schalten das Dateiauswahl-Portal aus, oder wählen Sie den Ausgabeordner in den Einstellungen der Anwendung selbst.
- **Dunkles Design bei GTK3/WebKitGTK.** Diese Anwendungen lesen das Farbschema nicht aus dem Portal. Ist «Portal: Erscheinungsbild» eingeschaltet, übergibt Appseal ihnen deshalb das dunkle Schema über `GTK_THEME` und die Datei `gtk-3.0/settings.ini`.
- Das Projekt wurde auf Fedora Atomic getestet. Auf anderen Distributionen kann es Abweichungen geben; Fehlerberichte sind willkommen.
- **Schaltfläche «Im Ordner anzeigen».** Anwendungen (compressO und andere auf Basis von Tauri/Electron) bitten den Host über `org.freedesktop.FileManager1`, eine Datei hervorzuheben. In der Sandbox ist das standardmäßig gesperrt: Schalten Sie «Dateimanager: im Ordner anzeigen» ein. Das Dateimanager-Fenster öffnet sich auf dem Host und findet die Datei daher nur über den echten Pfad. Hat die Anwendung ihr Ergebnis in ihrem privaten Persönlichen Ordner (`~/.local/share/appseal/appdata/<id>`) gespeichert, öffnet sich der falsche Ort. Wählen Sie in solchen Fällen einen Ausgabeordner aus den verfügbaren (zum Beispiel «Videos»).
- **Smartphones.** Die Anpassung wurde automatisch geprüft (360-px-Fenster, einklappbare Bereiche, Zurück-Schaltfläche, alle Sprachen), aber nicht auf einem echten Smartphone. Touch-Bedienung, Bildschirmtastatur und Betrieb unter Phosh sollten auf einem Gerät getestet werden.
- **Andere Architekturen.** Der Systemaufruf-Filter (seccomp) wird nur für `x86_64` und `aarch64` gebaut. Auf `riscv64` oder 32-Bit-ARM laufen Anwendungen zum Beispiel ohne ihn: Der Schalter «Systemaufruf-Filter» bewirkt nichts, und im Protokoll erscheint eine Warnung.

## Sicherheit von Appseal selbst

Um `bwrap` auf dem Host auszuführen, braucht die Flatpak-Version `--filesystem=home` und `--talk-name=org.freedesktop.Flatpak`. Das sind weitreichende Rechte, und Sie vertrauen sie Appseal selbst an, nicht nur den Anwendungen in der Sandbox.

## Tests

Die Tests sind für Entwickler gedacht und laufen bei einer normalen Installation nicht.

```bash
./build.sh test       # nur die Tests
./build.sh check      # Tests, danach Bauen und Installieren
```

Die Integrationstests starten das echte `bwrap` und `xdg-dbus-proxy` und werden übersprungen, wenn diese fehlen. Für die Lokalisierungs- und Fenstertests wird `msgfmt` benötigt (Paket `gettext`); für die Prüfung der Übersetzungsvorlage zusätzlich die Regeln `metainfo.its` (Paket `appstream`). In der CI laufen die Tests auf `x86_64` und `aarch64`.

## Lizenz

GPL-3.0-or-later, siehe [LICENSE](LICENSE). Die Änderungen sind in [CHANGELOG.md](CHANGELOG.md) aufgelistet (auf Russisch).
