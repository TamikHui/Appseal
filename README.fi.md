<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal-kuvake">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Hallitse, mihin AppImage-sovelluksillasi on pääsy.</strong><br>
  Graafinen AppImage-hiekkalaatikoiden hallintatyökalu Linuxille.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Viimeisin julkaisu"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Testit"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Saatavilla FlatParkissa"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later-lisenssi"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · **Suomi** · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Appseal on graafinen käyttöoikeuksien hallintatyökalu **AppImage-sovelluksille**. Se käynnistää jokaisen AppImagen [bubblewrapin](https://github.com/containers/bubblewrap) kautta käyttäen valitsemiasi käyttöoikeuksia.

Ajattele sitä [Flatsealina](https://github.com/tchx84/Flatseal), mutta AppImagelle: Flatseal hallitsee Flatpak-käyttöoikeuksia, kun taas Appseal antaa sinun hallita jokaisen AppImage-sovelluksen hiekkalaatikkoa erikseen.

<p align="center">
  <img src="screen1.png" width="32%" alt="Appsealin sovellusluettelo ja käyttöoikeusasetukset">
  <img src="screen2.png" width="32%" alt="Yhteiset ja sovelluskohtaiset asetukset">
  <img src="screen3.png" width="32%" alt="Hiekkalaatikon lisäasetukset">
</p>

## Hanki Appseal

- **[Asenna FlatParkista](https://flatpark.org/apps/io.github.tamikhui.Appseal/)** — avaa sovelluksen sivu luettelossa.
- **[Lataa uusin julkaisu](https://github.com/TamikHui/Appseal/releases)** — valmiiksi rakennetut Flatpak-paketit arkkitehtuureille `x86_64` ja `aarch64`.

## Miksi Appseal?

- **Hallitse jokaista sovellusta erikseen.** Aseta käyttöoikeudet AppImage-kohtaisesti tai käytä yhteisiä oletusarvoja kaikille AppImage-sovelluksille.
- **Pidä kotikansiosi yksityisenä.** Avaa vain sovelluksen tarvitsemat kansiot: Lataukset, Kuvat, Videot, Musiikki, Asiakirjat tai koko kotikansio.
- **Valitse laitteiden ja työpöydän käyttöoikeudet.** Hallitse verkkoa, X11/Wayland-socket-yhteyksiä, ääntä (PulseAudio/PipeWire), GPU:ta, KVM:ää, USB:tä ja kameroita.
- **Määritä työpöytäportaalit.** Hallitse tiedostonvalitsinta, ulkoasua, ilmoituksia, linkkien avaamista ja D-Bus-palveluiden käyttöä.
- **Lisää eristystä.** Käytä seccomp-järjestelmäkutsusuodatinta, eristettyä `/tmp`-hakemistoa ja sisäkkäisiä hiekkalaatikoita.
- **Ota muutokset käyttöön heti.** Appseal pitää käynnistyskomentosarjat kansiossa `~/.local/bin` sekä sovellusvalikon kohteet ajan tasalla.
- **Säilytä asetukset tiedostojen siirron yhteydessä.** Profiilit liittyvät sovellukseen, eivät sen nykyiseen kansioon.
- **Käyttöliittymä on saatavilla 20 kielellä.** Oletuksena käytetään järjestelmän kieltä.
- **Mukautuva käyttöliittymä.** Ikkuna mukautuu vähintään 360 px leveisiin näyttöihin, myös kapeisiin ja mobiilikokoisiin näyttöihin.

## Asennus

Tuetut arkkitehtuurit ovat `x86_64` ja `aarch64` (ARM64). Isäntäjärjestelmässä tarvitaan `bubblewrap` ja `xdg-dbus-proxy` (jälkimmäistä tarvitaan portaaleihin).

### Valmiista paketista

Lataa prosessorillesi sopiva paketti [GitHub Releases](https://github.com/TamikHui/Appseal/releases) -sivulta ja asenna se:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # tavalliset tietokoneet ja kannettavat
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Tarkista arkkitehtuuri komennolla `uname -m`. Flatpak lataa GNOME-ajoympäristön automaattisesti Flathubista. Tarkista ladattu tiedosto suorittamalla:

```bash
sha256sum -c SHA256SUMS --ignore-missing
```

### Lähdekoodista

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # rakenna Flatpak, asenna ja käynnistä (testejä ei suoriteta)
```

Katso lisätietoja rakentamisesta tiedostosta [docs/BUILDING.md](docs/BUILDING.md) (venäjäksi).

## Miten se toimii

Appseal ei käynnistä sovelluksia itse. Se luo jokaiselle AppImagelle käynnistyskomentosarjan (`~/.local/bin/appseal-<name>-<hash>`) ja `.desktop`-tiedoston. Komentosarja kokoaa `bwrap`-argumentit määrittämiesi käyttöoikeuksien perusteella ja käynnistää sitten AppImagen. Profiilit tallennetaan kansioon `~/.config/appseal/profiles/`.

## Tietoturva ja luottamus

Appseal eristää AppImage-prosessit bubblewrapin avulla. **Appseal-Flatpak-paketti itse tarvitsee laajat käyttöoikeudet** — `--filesystem=home` ja `--talk-name=org.freedesktop.Flatpak` — jotta se voi suorittaa `bwrap`-ohjelman isäntäjärjestelmässä ja hallita käynnistimiä sekä profiileja.

Nämä käyttöoikeudet myönnetään Appsealille itselleen. Appsealin asentaminen tarkoittaa siis, että luotat Appsealiin näiden oikeuksien haltijana sen lisäksi, että valitset kunkin hiekkalaatikossa ajettavan AppImage-sovelluksen käyttöoikeudet. Tarkista käyttöoikeudet ja [lähdekoodi](https://github.com/TamikHui/Appseal) ennen asennusta.

## Kielet

Venäjä, Brasilian portugali, Euroopan portugali, italia, englanti, saksa, ranska, puola, arabia, ukraina, turkki, espanja, japani, korea, hollanti, vietnam, ruotsi, suomi, yksinkertaistettu kiina ja perinteinen kiina.

- **Automaattinen:** Appseal käyttää järjestelmän kieltä (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Jos kielelle ei ole käännöstä, käyttöliittymä näytetään englanniksi.
- **Manuaalinen:** Kaikki AppImage-sovellukset → Yhteiset asetukset → Kieli. Kielten nimet näytetään kyseisellä kielellä. Valinta tulee voimaan, kun Appseal käynnistetään uudelleen; ”Järjestelmän oletus” palauttaa automaattisen valinnan.
- Arabia näytetään oikealta vasemmalle.
- Komennon `appseal --run` viestit ja komennon `--sync` yhteenveto on käännetty. Yksittäisiä `--sync`-virheilmoituksia ei ole vielä käännetty. `--diagnose`-raportti sekä Appsealin omat loki- ja luotuihin wrapper-komentosarjoihin kirjoittamat viestit ovat tällä hetkellä saatavilla vain englanniksi.

Katso [docs/TRANSLATING.md](docs/TRANSLATING.md), jos haluat lisätä käännöksen tai korjata sitä.

## Tunnetut rajoitukset

- **Tallentaminen lähdetiedoston viereen.** Kun ”Portaali: tiedostonvalitsin” on käytössä, sovellus saa vain valitsemasi tiedoston eikä voi luoda uutta tiedostoa sen viereen. Tulos jää tällöin piilotetuksi `.xdp-…`-tiedostoksi. Tällaisissa sovelluksissa (esimerkiksi compressO) ota käyttöön tarvittava kansio, kuten Videot, ja poista tiedostonvalitsinportaali käytöstä tai valitse tuloskansio sovelluksen omista asetuksista.
- **Tumma teema GTK3/WebKitGTK:ssa.** Nämä sovellukset eivät lue väriteemaa portaalista. Kun ”Portaali: ulkoasu” on käytössä, Appseal välittää niille tumman teeman `GTK_THEME`-muuttujan ja tiedoston `gtk-3.0/settings.ini` kautta.
- Projektia on testattu Fedora Atomicilla. Muut jakelut saattavat toimia eri tavalla; virheraportit ovat tervetulleita.
- **”Näytä kansiossa” -painike.** Sovellukset, kuten compressO ja muut Tauri/Electron-sovellukset, pyytävät isäntäjärjestelmää korostamaan tiedoston `org.freedesktop.FileManager1`-rajapinnan kautta. Tämä on hiekkalaatikossa oletusarvoisesti estetty: ota käyttöön ”Tiedostonhallinta: näytä kansiossa”. Tiedostonhallintaikkuna avataan isäntäjärjestelmässä, joten se löytää tiedoston vain sen todellisen polun perusteella. Jos sovellus tallensi tuloksen yksityiseen kotikansioonsa (`~/.local/share/appseal/appdata/<id>`), avautuva sijainti voi olla väärä. Valitse siinä tapauksessa jokin käytettävissä oleva tuloskansio, esimerkiksi Videot.
- **Puhelimet.** Mukautuvuus on tarkistettu automaattisesti (360 px:n ikkuna, paneelien kokoontaitto, Takaisin-painike ja kaikki kielet), mutta ei oikealla puhelimella. Kosketuskäyttö, näppäimistö näytöllä ja käyttö Phoshissa on testattava laitteella.
- **Muut arkkitehtuurit.** Järjestelmäkutsusuodatin (seccomp) rakennetaan vain arkkitehtuureille `x86_64` ja `aarch64`. Esimerkiksi `riscv64`- tai 32-bittisessä ARM-järjestelmässä sovellukset käynnistyvät ilman sitä: ”Järjestelmäkutsusuodatin”-kytkin ei vaikuta toimintaan ja lokiin ilmestyy varoitus.

## Testit

Testit on tarkoitettu kehittäjille, eikä niitä suoriteta tavallisen asennuksen yhteydessä.

```bash
./build.sh test       # vain testit
./build.sh check      # testit, sitten koonti ja asennus
```

Integraatiotestit käyttävät oikeita `bwrap`- ja `xdg-dbus-proxy`-ohjelmia, ja ne ohitetaan, jos ohjelmia ei ole asennettu. Lokalisointi- ja ikkunatestit tarvitsevat `msgfmt`-ohjelman (`gettext`-paketin); käännösmallin tarkistaminen tarvitsee lisäksi `metainfo.its`-säännöt (`appstream`-paketin). CI:ssä testit suoritetaan arkkitehtuureilla `x86_64` ja `aarch64`.

## Lisenssi

GPL-3.0-or-later, katso [LICENSE](LICENSE). Muutokset luetellaan tiedostossa [CHANGELOG.md](CHANGELOG.md) (venäjäksi).
