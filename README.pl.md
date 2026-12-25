<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Kontroluj, do czego mają dostęp Twoje aplikacje AppImage.</strong><br>
  Graficzny menedżer piaskownicy dla AppImage w systemie Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · **Polski** · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Graficzny menedżer piaskownicy dla AppImage, wzorowany na [Flatseal](https://github.com/tchx84/Flatseal).
Każdy AppImage jest uruchamiany przez [bubblewrap](https://github.com/containers/bubblewrap) i otrzymuje dokładnie te uprawnienia, które mu przyznasz.


<p align="center">
  <img src="screen1.png" width="32%" alt="Lista aplikacji i uprawnienia Appseal">
  <img src="screen2.png" width="32%" alt="Ustawienia wspólne i osobne dla aplikacji">
  <img src="screen3.png" width="32%" alt="Dodatkowe opcje piaskownicy Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Zainstaluj z FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Pobierz najnowsze wydanie</a></strong>
</p>

## Funkcje

- Uprawnienia dla każdej aplikacji osobno oraz wspólne ustawienia dla „Wszystkich AppImage”. Jeśli wartość jest taka sama jak wspólna, indywidualne nadpisanie jest automatycznie usuwane.
- Domyślnie prywatny katalog domowy. Możesz osobno udostępnić foldery Pobrane, Obrazy, Wideo, Muzyka, Dokumenty albo cały katalog `~`.
- Obsługa sieci, gniazd X11/Wayland, dźwięku (PulseAudio/PipeWire), GPU, KVM, USB i kamer.
- Portale z filtrowaniem D-Bus: wybór plików, wygląd (motyw), powiadomienia, otwieranie odnośników oraz własne nazwy usług.
- Filtr wywołań systemowych (seccomp), izolowany katalog `/tmp` i możliwość wyboru zagnieżdżonych piaskownic.
- Zmiany są stosowane natychmiast. Appseal sam aktualizuje skrypt uruchamiający w `~/.local/bin` oraz wpis w menu aplikacji.
- Ustawienia pozostają zachowane po przeniesieniu AppImage do innego folderu.
- Interfejs w 20 językach; domyślnie używany jest język systemu (zob. [Języki](#języki)).
- Adaptacyjne okno: działa na ekranach o szerokości od 360 px, także na telefonach. Na wąskim ekranie lista aplikacji i ustawienia są wyświetlane kolejno, a na szerokim — obok siebie.

## Języki

Rosyjski, brazylijski portugalski, europejski portugalski, włoski, angielski, niemiecki, francuski, polski, arabski, ukraiński, turecki, hiszpański, japoński, chiński uproszczony i chiński tradycyjny. Dostępne są również koreański, niderlandzki i wietnamski. Dostępne są również szwedzki i fiński.

- **Domyślnie:** Appseal korzysta z języka systemu (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Jeśli tłumaczenie dla niego nie istnieje, interfejs jest wyświetlany po angielsku.
- **Wybór ręczny:** Wszystkie AppImage → Ustawienia wspólne → Język. Nazwy języków są wyświetlane w ich własnych językach. Zmiana zaczyna obowiązywać po ponownym uruchomieniu Appseal; opcja „Jak w systemie” przywraca automatyczny wybór.
- Interfejs arabski jest wyświetlany od prawej do lewej.
- Komunikaty wyświetlane przez `appseal --run` są przetłumaczone, podobnie jak podsumowanie `--sync`; poszczególne komunikaty o błędach `--sync` nie są jeszcze przetłumaczone. Raport `--diagnose` oraz własne komunikaty Appseal w dziennikach i generowanych skryptach opakowujących są obecnie dostępne tylko po angielsku.

Informacje o dodawaniu i poprawianiu tłumaczeń: [docs/TRANSLATING.md](docs/TRANSLATING.md).

## Instalacja

Obsługiwane architektury procesora: `x86_64` i `aarch64` (ARM64). W systemie hosta muszą być zainstalowane `bubblewrap` oraz `xdg-dbus-proxy` (ten drugi jest wymagany do obsługi portali).

**Z gotowego pakietu (najprościej).** Pobierz plik odpowiedni dla swojej architektury ze strony [Releases](https://github.com/TamikHui/Appseal/releases), a następnie zainstaluj go:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # zwykłe komputery i laptopy
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Uruchom `uname -m`, aby sprawdzić architekturę. Flatpak sam pobierze środowisko GNOME z Flathub. Aby zweryfikować pobrany plik: `sha256sum -c SHA256SUMS --ignore-missing`.

**Z kodu źródłowego:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # buduje Flatpak, instaluje i uruchamia go (bez uruchamiania testów)
```

Więcej informacji o budowaniu: [docs/BUILDING.md](docs/BUILDING.md) (po rosyjsku).

## Jak to działa

Appseal nie uruchamia aplikacji bezpośrednio. Dla każdego AppImage tworzy skrypt opakowujący (`~/.local/bin/appseal-<name>-<hash>`) oraz plik `.desktop`. Skrypt składa argumenty `bwrap` na podstawie przyznanych uprawnień, a następnie uruchamia AppImage. Profile są przechowywane w `~/.config/appseal/profiles/`.

## Znane ograniczenia

- **Zapisywanie obok pliku źródłowego.** Przy włączonym „Portal: wybór plików” aplikacja otrzymuje tylko wybrany plik i nie może utworzyć nowego obok niego, dlatego wynik pozostaje ukrytym plikiem `.xdp-…`. W przypadku takich aplikacji (na przykład compressO) włącz potrzebny folder, np. Wideo, i wyłącz portal wyboru plików albo wskaż folder docelowy w ustawieniach samej aplikacji.
- **Ciemny motyw w GTK3/WebKitGTK.** Te aplikacje nie odczytują schematu kolorów z portalu, dlatego gdy włączony jest „Portal: wygląd”, Appseal przekazuje im ciemny schemat przez `GTK_THEME` i plik `gtk-3.0/settings.ini`.
- Projekt był testowany na Fedora Atomic. Na innych dystrybucjach działanie może się różnić; zgłoszenia błędów są mile widziane.
- **Przycisk „Pokaż w folderze”.** Aplikacje (compressO oraz inne aplikacje Tauri/Electron) proszą system hosta o zaznaczenie pliku za pośrednictwem `org.freedesktop.FileManager1`. W piaskownicy jest to domyślnie zablokowane — włącz opcję „Menedżer plików: pokaż w folderze”. Okno menedżera plików otwiera się na hoście, więc plik może zostać odnaleziony tylko po jego rzeczywistej ścieżce. Jeśli aplikacja zapisała wynik w swoim prywatnym katalogu domowym (`~/.local/share/appseal/appdata/<id>`), otworzy się niewłaściwa lokalizacja. W takim przypadku wybierz folder docelowy z dostępnych folderów (np. Wideo).
- **Telefony.** Działanie układu adaptacyjnego zostało sprawdzone automatycznie (okno 360 px, zwijanie paneli, przycisk Wstecz i wszystkie języki), ale nie na prawdziwym telefonie. Obsługa dotyku, klawiatura ekranowa i działanie w Phosh wymagają jeszcze sprawdzenia na urządzeniu.
- **Inne architektury.** Filtr wywołań systemowych (seccomp) jest kompilowany tylko dla `x86_64` i `aarch64`. Na przykład na `riscv64` lub 32-bitowym ARM aplikacje działają bez tego filtra: przełącznik „Filtr wywołań systemowych” nie działa, a w dzienniku pojawia się ostrzeżenie.

## Bezpieczeństwo samego Appseal

Aby uruchamiać `bwrap` na hoście, wersja Flatpak wymaga uprawnień `--filesystem=home` i `--talk-name=org.freedesktop.Flatpak`. Są to szerokie uprawnienia, dlatego ufasz z nimi samemu Appseal, a nie tylko aplikacjom działającym w piaskownicy.

## Testy

Testy są przeznaczone dla programistów i nie są uruchamiane podczas zwykłej instalacji.

```bash
./build.sh test       # tylko testy
./build.sh check      # testy, a następnie budowanie i instalacja
```

Testy integracyjne uruchamiają rzeczywiste `bwrap` i `xdg-dbus-proxy`; jeśli brakuje tych programów, odpowiednie testy są pomijane. Testy lokalizacji i okna wymagają `msgfmt` (pakietu `gettext`); sprawdzanie szablonu tłumaczeń wymaga również reguł `metainfo.its` (pakietu `appstream`). W CI testy są uruchamiane na architekturach `x86_64` i `aarch64`.

## Licencja

GPL-3.0-or-later, zob. [LICENSE](LICENSE). Lista zmian znajduje się w [CHANGELOG.md](CHANGELOG.md) (po rosyjsku).
