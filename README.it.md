<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="128" alt="Icona Appseal">
</p>

<h1 align="center">Appseal</h1>

[![tests](https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg)](https://github.com/TamikHui/Appseal/actions/workflows/tests.yml) [![Get it on FlatPark](https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white)](https://flatpark.org/apps/io.github.tamikhui.Appseal/)

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · **Italiano** · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [Українська](README.uk.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Un gestore grafico delle sandbox per AppImage, nello spirito di [Flatseal](https://github.com/tchx84/Flatseal).
Ogni AppImage viene avviato tramite [bubblewrap](https://github.com/containers/bubblewrap) con esattamente i permessi concessi.

## Funzionalità

- Permessi per singola applicazione e impostazioni condivise per tutti gli AppImage.
- Cartella home privata per impostazione predefinita. È possibile concedere separatamente l'accesso a Download, Immagini, Video, Musica, Documenti o all'intera cartella `~`.
- Rete, socket X11/Wayland, audio (PulseAudio/PipeWire), GPU, KVM, USB e fotocamere.
- Portali con filtraggio D-Bus: selezione file, aspetto (tema), notifiche e apertura dei link.
- Filtro delle chiamate di sistema (seccomp), `/tmp` isolata e sandbox annidate.
- Le modifiche vengono applicate immediatamente. Appseal mantiene aggiornati lo script di avvio in `~/.local/bin` e la voce nel menu delle applicazioni.
- Le impostazioni vengono conservate quando si sposta un AppImage in un'altra cartella.
- Interfaccia in 15 lingue; per impostazione predefinita viene usata la lingua del sistema (vedere [Lingue](#lingue)).
- Finestra adattiva: funziona su schermi larghi almeno 360 px, inclusi i telefoni.

## Lingue

Russo, portoghese brasiliano, portoghese europeo, italiano, inglese, tedesco, francese, polacco, arabo, ucraino, turco, spagnolo, giapponese, cinese semplificato e cinese tradizionale.

- **Predefinita:** Appseal usa la lingua del sistema (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Se non è disponibile una traduzione, l'interfaccia resta in inglese.
- **Scelta manuale:** Tutti gli AppImage → Impostazioni condivise → Lingua. I nomi delle lingue sono mostrati nella lingua corrispondente. La scelta diventa effettiva dopo il riavvio; «Predefinito del sistema» ripristina la selezione automatica.
- L'arabo viene visualizzato da destra a sinistra.

Per aggiungere o correggere una traduzione, vedere [docs/TRANSLATING.md](docs/TRANSLATING.md).

## Installazione

CPU supportate: `x86_64` e `aarch64` (ARM64). Il sistema host richiede `bubblewrap` e `xdg-dbus-proxy`.

Scaricare il pacchetto per la propria CPU dalla pagina [Releases](https://github.com/TamikHui/Appseal/releases) e installarlo:

```bash
flatpak install --user ./appseal-<versione>-x86_64.flatpak
flatpak install --user ./appseal-<versione>-aarch64.flatpak
```

**Dai sorgenti:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run
```

## Test

```bash
./build.sh test
./build.sh check
```

## Licenza

GPL-3.0-or-later, vedere [LICENSE](LICENSE).