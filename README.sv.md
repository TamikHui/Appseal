<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal-ikon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Bestäm vad dina AppImage-program får komma åt.</strong><br>
  En grafisk sandlådehanterare för AppImage på Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Senaste version"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tester"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Hämta via FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="Licens GPL-3.0-or-later"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · **Svenska** · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal är en grafisk behörighetshanterare för **AppImage-program**. Varje AppImage startas via [bubblewrap](https://github.com/containers/bubblewrap) med de behörigheter du väljer.

Tänk dig [Flatseal](https://github.com/tchx84/Flatseal), fast för AppImage: Flatseal hanterar Flatpak-behörigheter, medan Appseal ger dig separat kontroll över sandlådan för varje AppImage-program.

<p align="center">
  <img src="screen1.png" width="32%" alt="Appseals programlista och behörighetsinställningar">
  <img src="screen2.png" width="32%" alt="Gemensamma inställningar och programspecifika inställningar">
  <img src="screen3.png" width="32%" alt="Ytterligare sandlådealternativ">
</p>

## Hämta Appseal

- **[Installera från FlatPark](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — öppna appens sida i katalogen.
- **[Hämta den senaste versionen](https://github.com/TamikHui/Appseal/releases)** — färdigbyggda Flatpak-paket för `x86_64` och `aarch64`.

## Varför Appseal?

- **Styr varje program separat.** Ange behörigheter för varje AppImage eller använd gemensamma standardinställningar för alla AppImages.
- **Håll din hemkatalog privat.** Öppna bara de kataloger programmet behöver: Hämtningar, Bilder, Videor, Musik, Dokument eller hela hemkatalogen.
- **Välj åtkomst till enheter och skrivbordet.** Hantera nätverk, X11/Wayland-socklar, ljud (PulseAudio/PipeWire), GPU, KVM, USB och kameror.
- **Konfigurera skrivbordsportaler.** Styr filväljare, utseende, aviseringar, länköppning och åtkomst till D-Bus-tjänster.
- **Lägg till extra isolering.** Använd ett seccomp-filter för systemanrop, en isolerad `/tmp` och nästlade sandlådor.
- **Tillämpa ändringar direkt.** Appseal håller startskript i `~/.local/bin` och poster i programmenyn uppdaterade.
- **Behåll inställningarna när filer flyttas.** Profilerna hör till programmet, inte till dess aktuella katalog.
- **Tillgängligt på 20 språk.** Som standard används systemspråket.
- **Anpassat gränssnitt.** Fönstret anpassas till skärmar som är minst 360 px breda, även smala skärmar och mobilstorlekar.

## Installation

Arkitekturerna `x86_64` och `aarch64` (ARM64) stöds. Värdsystemet behöver `bubblewrap` och `xdg-dbus-proxy` (det senare krävs för portaler).

### Från ett färdigbyggt paket

Hämta paketet för din processor från [GitHub Releases](https://github.com/TamikHui/Appseal/releases) och installera det:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # vanliga datorer och bärbara datorer
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Kör `uname -m` för att kontrollera arkitekturen. Flatpak hämtar GNOME-körtiden från Flathub automatiskt. Kontrollera en nedladdning med:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### Från källkod

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # bygg Flatpak, installera och starta (tester körs inte)
```

Se [docs/BUILDING.md](docs/BUILDING.md) för mer information om hur du bygger (på ryska).

## Så fungerar det

Appseal startar inte programmen direkt. För varje AppImage skapar det ett omslagsskript (`~/.local/bin/appseal-<name>-<hash>`) och en `.desktop`-fil. Skriptet bygger upp argumenten till `bwrap` utifrån de behörigheter du har ställt in och startar sedan AppImage. Profilerna sparas i `~/.config/appseal/profiles/`.

## Säkerhet och förtroende

Appseal använder bubblewrap för att isolera AppImage-processerna. **Själva Appseal-Flatpak-paketet behöver omfattande behörigheter** — `--filesystem=home` och `--talk-name=org.freedesktop.Flatpak` — så att det kan köra `bwrap` på värdsystemet och hantera startprogram och profiler.

Dessa behörigheter ges till Appseal självt. När du installerar Appseal innebär det därför att du litar på att Appseal får använda dem, utöver de behörigheter du väljer för varje AppImage i sandlådan. Granska behörigheterna och [källkoden](https://github.com/TamikHui/Appseal) innan du installerar.

## Språk

Ryska, brasiliansk portugisiska, europeisk portugisiska, italienska, engelska, tyska, franska, polska, arabiska, ukrainska, turkiska, spanska, japanska, koreanska, nederländska, vietnamesiska, svenska, finska, förenklad kinesiska och traditionell kinesiska.

- **Automatiskt:** Appseal använder systemspråket (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Om det saknas en översättning visas gränssnittet på engelska.
- **Manuellt:** Alla AppImages → Gemensamma inställningar → Språk. Språknamnen visas på respektive språk. Valet börjar gälla när Appseal startas om; välj ”Systemstandard” för att återgå till automatiskt språkval.
- Arabiska visas från höger till vänster.
- Meddelandena från `appseal --run` och sammanfattningen från `--sync` är översatta. Enskilda felmeddelanden från `--sync` är ännu inte översatta. Rapporten från `--diagnose` och Appseals egna meddelanden i loggar och genererade omslagsskript finns för närvarande bara på engelska.

Se [docs/TRANSLATING.md](docs/TRANSLATING.md) om du vill lägga till eller förbättra en översättning.

## Kända begränsningar

- **Spara bredvid källfilen.** Med ”Portal: filväljare” får programmet bara den valda filen och kan inte skapa en ny fil bredvid den. Resultatet blir då en dold fil med namnet `.xdp-…`. För sådana program (till exempel compressO) kan du aktivera den katalog som behövs, exempelvis Videor, och stänga av filväljarportalen eller välja en målkatalog i programmets egna inställningar.
- **Mörkt tema i GTK3/WebKitGTK.** Dessa program läser inte färgschemat från portalen. När ”Portal: utseende” är aktiverat skickar Appseal därför det mörka schemat via `GTK_THEME` och filen `gtk-3.0/settings.ini`.
- Projektet har testats på Fedora Atomic. Andra distributioner kan fungera annorlunda; felrapporter är välkomna.
- **Knappen ”Visa i katalog”.** Program som compressO och andra Tauri/Electron-appar ber värdsystemet att markera en fil via `org.freedesktop.FileManager1`. Detta blockeras som standard i sandlådan: aktivera ”Filhanterare: visa i katalog”. Filhanterarens fönster öppnas på värdsystemet och kan därför bara hitta filen via dess verkliga sökväg. Om programmet sparade resultatet i sin privata hemkatalog (`~/.local/share/appseal/appdata/<id>`) kan fel plats öppnas. Välj i så fall en tillgänglig målkatalog, till exempel Videor.
- **Telefoner.** Anpassningen har kontrollerats automatiskt (360 px-fönster, hopfällbara paneler, bakåtknappen och alla språk), men inte på en riktig telefon. Pekstyrning, skärmtangentbord och körning under Phosh bör testas på en enhet.
- **Andra arkitekturer.** Systemanropsfiltret (seccomp) byggs bara för `x86_64` och `aarch64`. På exempelvis `riscv64` eller 32-bitars ARM körs program utan filtret: reglaget ”Systemanropsfilter” gör då ingenting och en varning visas i loggen.

## Tester

Testerna är avsedda för utvecklare och körs inte vid en vanlig installation.

```bash
./build.sh test       # endast tester
./build.sh check      # tester, därefter bygg och installera
```

Integrationstesterna använder riktiga `bwrap` och `xdg-dbus-proxy` och hoppas över om de saknas. Tester för översättningar och fönster kräver `msgfmt` (paketet `gettext`); kontrollen av översättningsmallen kräver även reglerna `metainfo.its` (paketet `appstream`). I CI körs testerna på `x86_64` och `aarch64`.

## Licens

GPL-3.0-or-later, se [LICENSE](LICENSE). Ändringar listas i [CHANGELOG.md](CHANGELOG.md) (på ryska).
