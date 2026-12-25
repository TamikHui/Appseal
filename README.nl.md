<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal-pictogram">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Bepaal zelf waartoe uw AppImages toegang hebben.</strong><br>
  Een grafische sandboxbeheerder voor AppImage op Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Nieuwste release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Verkrijgbaar op FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later-licentie"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Nederlands** · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal is een grafische beheerder van machtigingen voor **AppImage-toepassingen**. Elke AppImage wordt via [bubblewrap](https://github.com/containers/bubblewrap) gestart met de machtigingen die u kiest.

Zie het als [Flatseal](https://github.com/tchx84/Flatseal), maar dan voor AppImage: Flatseal beheert Flatpak-machtigingen; Appseal geeft u per toepassing controle over de AppImage-sandbox.

<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal-toepassingslijst en machtigingsinstellingen">
  <img src="screen2.png" width="32%" alt="Gedeelde instellingen en instellingen per toepassing">
  <img src="screen3.png" width="32%" alt="Aanvullende sandboxopties">
</p>

## Appseal verkrijgen

- **[Installeren via FlatPark](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — bekijk de app-pagina in de catalogus.
- **[Nieuwste release downloaden](https://github.com/TamikHui/Appseal/releases)** — vooraf gebouwde Flatpak-pakketten voor `x86_64` en `aarch64`.

## Waarom Appseal?

- **Beheer elke toepassing afzonderlijk.** Stel machtigingen per AppImage in of gebruik gedeelde standaardinstellingen voor alle AppImages.
- **Houd uw thuismap privé.** Geef alleen toegang tot de mappen die een toepassing nodig heeft: Downloads, Afbeeldingen, Video’s, Muziek, Documenten of de volledige thuismap.
- **Kies toegang tot apparaten en het bureaublad.** Beheer netwerk, X11/Wayland-sockets, audio (PulseAudio/PipeWire), GPU, KVM, USB en camera’s.
- **Configureer desktopportals.** Beheer de bestandskiezer, vormgeving, meldingen, het openen van links en toegang tot D-Bus-diensten.
- **Voeg extra isolatie toe.** Gebruik een seccomp-systeemaanroepfilter, een geïsoleerde `/tmp` en geneste sandboxen.
- **Pas wijzigingen direct toe.** Appseal houdt startscripts in `~/.local/bin` en items in het toepassingsmenu actueel.
- **Behoud instellingen wanneer bestanden worden verplaatst.** Profielen zijn gekoppeld aan de toepassing, niet aan de huidige map.
- **Beschikbaar in 20 talen.** Standaard wordt de systeemtaal gebruikt.
- **Responsieve interface.** Het venster past zich aan schermen vanaf 360 px breed aan, ook aan smalle en mobiele schermen.

## Installatie

Ondersteunde architecturen: `x86_64` en `aarch64` (ARM64). Op de host moeten `bubblewrap` en `xdg-dbus-proxy` (vereist voor portals) zijn geïnstalleerd.

### Vanuit een vooraf gebouwd pakket

Download het pakket voor uw processor via [GitHub Releases](https://github.com/TamikHui/Appseal/releases) en installeer het:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # gewone pc's en laptops
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Controleer uw architectuur met `uname -m`. Flatpak downloadt de GNOME-runtime automatisch via Flathub. Voer het volgende uit om een download te controleren:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### Vanuit de broncode

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # Flatpak bouwen, installeren en starten (tests worden niet uitgevoerd)
```

Zie [docs/BUILDING.md](docs/BUILDING.md) voor meer informatie over bouwen (in het Russisch).

## Hoe het werkt

Appseal start toepassingen niet rechtstreeks. Voor elke AppImage maakt het een wrapperscript (`~/.local/bin/appseal-<name>-<hash>`) en een `.desktop`-bestand. De wrapper stelt de argumenten voor `bwrap` samen op basis van de ingestelde machtigingen en start vervolgens de AppImage. Profielen worden opgeslagen in `~/.config/appseal/profiles/`.

## Beveiliging en vertrouwen

Appseal gebruikt bubblewrap om AppImage-processen te isoleren. **Het Appseal-Flatpakpakket zelf heeft ruime machtigingen nodig** — `--filesystem=home` en `--talk-name=org.freedesktop.Flatpak` — om `bwrap` op de host te kunnen uitvoeren en startprogramma’s en profielen te beheren.

Deze machtigingen worden aan Appseal zelf verleend. Door Appseal te installeren vertrouwt u Appseal dus deze machtigingen toe, los van de toegangsrechten die u aan elke AppImage in de sandbox geeft. Bekijk vóór de installatie de machtigingen en de [broncode](https://github.com/TamikHui/Appseal).

## Talen

Russisch, Braziliaans Portugees, Europees Portugees, Italiaans, Engels, Duits, Frans, Pools, Arabisch, Oekraïens, Turks, Spaans, Japans, Koreaans, Nederlands, Vietnamees, vereenvoudigd Chinees en traditioneel Chinees. Zweeds en Fins zijn ook beschikbaar.

- **Automatisch:** Appseal gebruikt de systeemtaal (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Als er geen vertaling voor beschikbaar is, wordt de interface in het Engels weergegeven.
- **Handmatig:** Alle AppImages → Gedeelde instellingen → Taal. Taalnamen worden in hun eigen taal weergegeven. De keuze wordt actief nadat Appseal opnieuw is gestart; met ‘Systeemstandaard’ keert u terug naar de automatische selectie.
- Arabisch wordt van rechts naar links weergegeven.
- Berichten van `appseal --run` en de samenvatting van `--sync` zijn vertaald. Afzonderlijke foutmeldingen van `--sync` nog niet. Het rapport van `--diagnose` en Appseals eigen berichten in logboeken en gegenereerde wrapperscripts zijn momenteel alleen in het Engels beschikbaar.

Zie [docs/TRANSLATING.md](docs/TRANSLATING.md) om een vertaling toe te voegen of te verbeteren.

## Bekende beperkingen

- **Opslaan naast het bronbestand.** Met ‘Portal: bestandskiezer’ ontvangt de toepassing alleen het gekozen bestand en kan ze er geen nieuw bestand naast maken. Het resultaat blijft dan een verborgen bestand `.xdp-…`. Schakel voor zulke apps (zoals compressO) de benodigde map, bijvoorbeeld Video’s, in en schakel de bestandskiezerportal uit, of kies een uitvoermap in de instellingen van de app.
- **Donker thema in GTK3/WebKitGTK.** Deze apps lezen het kleurenschema niet uit de portal. Daarom geeft Appseal bij ingeschakelde optie ‘Portal: vormgeving’ het donkere schema door via `GTK_THEME` en het bestand `gtk-3.0/settings.ini`.
- Het project is getest op Fedora Atomic. Op andere distributies kan het gedrag verschillen; bugmeldingen zijn welkom.
- **Knop ‘Weergeven in map’.** Toepassingen zoals compressO en andere Tauri/Electron-apps vragen de host om een bestand te markeren via `org.freedesktop.FileManager1`. Dit is standaard geblokkeerd in de sandbox: schakel ‘Bestandsbeheer: weergeven in map’ in. Het venster van de bestandsbeheerder wordt op de host geopend en kan het bestand daarom alleen via het echte pad vinden. Als de app het resultaat in de privémap heeft opgeslagen (`~/.local/share/appseal/appdata/<id>`), wordt mogelijk de verkeerde locatie geopend. Kies in dat geval een beschikbare uitvoermap, bijvoorbeeld Video’s.
- **Telefoons.** De aanpasbaarheid is automatisch gecontroleerd (venster van 360 px, inklapbare panelen, de knop Terug en alle talen), maar nog niet op een echte telefoon. Aanraakbediening, het schermtoetsenbord en het gebruik onder Phosh moeten op een apparaat worden getest.
- **Andere architecturen.** Het systeemaanroepfilter (seccomp) wordt alleen gebouwd voor `x86_64` en `aarch64`. Op bijvoorbeeld `riscv64` of 32-bits ARM draaien toepassingen zonder dit filter: de schakelaar ‘Systeemaanroepfilter’ doet dan niets en er verschijnt een waarschuwing in het logboek.

## Tests

Tests zijn bedoeld voor ontwikkelaars en worden niet uitgevoerd tijdens een normale installatie.

```bash
./build.sh test       # alleen tests
./build.sh check      # tests, daarna bouwen en installeren
```

Integratietests gebruiken de echte `bwrap` en `xdg-dbus-proxy` en worden overgeslagen als deze ontbreken. Tests voor vertalingen en vensters vereisen `msgfmt` (het pakket `gettext`); voor het controleren van de vertaaltemplate zijn ook de regels `metainfo.its` (het pakket `appstream`) nodig. In CI worden de tests uitgevoerd op `x86_64` en `aarch64`.

## Licentie

GPL-3.0-or-later; zie [LICENSE](LICENSE). Wijzigingen staan in [CHANGELOG.md](CHANGELOG.md) (in het Russisch).
