<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Icona Appseal">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Controlla a quali risorse possono accedere i tuoi AppImage.</strong><br>
  Gestore grafico delle sandbox per AppImage su Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · **Italiano** · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Un gestore grafico delle sandbox per AppImage, nello spirito di [Flatseal](https://github.com/tchx84/Flatseal).
Ogni AppImage viene avviato tramite [bubblewrap](https://github.com/containers/bubblewrap) con esattamente i permessi concessi.


<p align="center">
  <img src="screen1.png" width="32%" alt="Elenco delle applicazioni e autorizzazioni di Appseal">
  <img src="screen2.png" width="32%" alt="Impostazioni condivise e per applicazione">
  <img src="screen3.png" width="32%" alt="Opzioni aggiuntive della sandbox di Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Installa da FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Scarica l’ultima versione</a></strong>
</p>

## Funzionalità

- Permessi per singola applicazione e impostazioni condivise per tutti gli AppImage.
- Cartella home privata per impostazione predefinita. È possibile concedere separatamente l'accesso a Download, Immagini, Video, Musica, Documenti o all'intera cartella `~`.
- Rete, socket X11/Wayland, audio (PulseAudio/PipeWire), GPU, KVM, USB e fotocamere.
- Portali con filtraggio D-Bus: selezione file, aspetto (tema), notifiche e apertura dei link.
- Filtro delle chiamate di sistema (seccomp), `/tmp` isolata e sandbox annidate.
- Le modifiche vengono applicate immediatamente. Appseal mantiene aggiornati lo script di avvio in `~/.local/bin` e la voce nel menu delle applicazioni.
- Le impostazioni vengono conservate quando si sposta un AppImage in un'altra cartella.
- Interfaccia in 20 lingue; per impostazione predefinita viene usata la lingua del sistema (vedere [Lingue](#lingue)).
- Finestra adattiva: funziona su schermi larghi almeno 360 px, inclusi i telefoni.

## Lingue

Russo, portoghese brasiliano, portoghese europeo, italiano, inglese, tedesco, francese, polacco, arabo, ucraino, turco, spagnolo, giapponese, cinese semplificato e cinese tradizionale. Sono disponibili anche coreano, olandese e vietnamita. Sono disponibili anche svedese e finlandese.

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

## Come funziona

Appseal non avvia direttamente le applicazioni. Per ogni AppImage crea uno script wrapper (`~/.local/bin/appseal-<nome>-<hash>`) e un file `.desktop`. Lo script compone gli argomenti di `bwrap` in base ai permessi configurati e avvia l'AppImage. I profili sono salvati in `~/.config/appseal/profiles/`.

## Limitazioni note

- **Salvare accanto al file originale.** Con «Portale: selettore di file», l'applicazione riceve solo il file selezionato e non può crearne uno nuovo accanto; il risultato rimane un file nascosto `.xdp-…`. Per queste applicazioni (ad esempio compressO), abilita la cartella necessaria, come Video, e disattiva il portale del selettore di file, oppure scegli una cartella di destinazione nelle impostazioni dell'applicazione.
- **Tema scuro in GTK3/WebKitGTK.** Queste applicazioni non leggono lo schema dei colori dal portale; quando «Portale: aspetto» è attivo, Appseal passa loro lo schema scuro tramite `GTK_THEME` e il file `gtk-3.0/settings.ini`.
- Il progetto è stato testato su Fedora Atomic. Altre distribuzioni potrebbero comportarsi diversamente; le segnalazioni di bug sono benvenute.
- **Pulsante «Mostra nella cartella».** Le applicazioni (compressO e altre app Tauri/Electron) chiedono al sistema host di evidenziare un file tramite `org.freedesktop.FileManager1`. Questa funzione è bloccata nella sandbox per impostazione predefinita: attiva «Gestore file: mostra nella cartella». La finestra del gestore file si apre sul sistema host e può trovare il file solo tramite il suo percorso reale. Se l'app ha salvato il risultato nella propria cartella home privata (`~/.local/share/appseal/appdata/<id>`), si aprirà la posizione sbagliata. In questi casi scegli una cartella di destinazione disponibile, ad esempio Video.
- **Telefoni.** L'adattabilità è stata verificata automaticamente (finestra da 360 px, pannelli comprimibili, pulsante Indietro e tutte le lingue), ma non su un telefono reale. L'input touch, la tastiera su schermo e l'esecuzione su Phosh devono essere testati su un dispositivo.
- **Altre architetture.** Il filtro delle chiamate di sistema (seccomp) è compilato solo per `x86_64` e `aarch64`. Su `riscv64` o ARM a 32 bit, ad esempio, le applicazioni vengono eseguite senza filtro: l'opzione «Filtro chiamate di sistema» non ha effetto e viene mostrato un avviso nel registro.

## Sicurezza di Appseal

Per eseguire `bwrap` sul sistema host, la versione Flatpak richiede `--filesystem=home` e `--talk-name=org.freedesktop.Flatpak`. Si tratta di permessi ampi, che vengono concessi ad Appseal stesso, non soltanto alle applicazioni eseguite nella sandbox.

Installare Appseal significa quindi fidarsi anche dell'applicazione con questi permessi. Prima dell'installazione, esamina i permessi e il [codice sorgente](https://github.com/TamikHui/Appseal).

## Test

```bash
./build.sh test
./build.sh check
```

## Licenza

GPL-3.0-or-later, vedere [LICENSE](LICENSE).