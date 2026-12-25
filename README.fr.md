<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Contrôlez les ressources auxquelles vos AppImages peuvent accéder.</strong><br>
  Gestionnaire graphique de sandbox pour AppImage sous Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · **Français** · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Un gestionnaire graphique de bacs à sable pour AppImage, dans l’esprit de [Flatseal](https://github.com/tchx84/Flatseal).
Chaque AppImage est lancé via [bubblewrap](https://github.com/containers/bubblewrap) avec exactement les autorisations que vous lui accordez.


<p align="center">
  <img src="screen1.png" width="32%" alt="Liste des applications et autorisations d’Appseal">
  <img src="screen2.png" width="32%" alt="Paramètres partagés et par application">
  <img src="screen3.png" width="32%" alt="Options supplémentaires de sandbox d’Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Installer depuis FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Télécharger la dernière version</a></strong>
</p>

## Fonctionnalités

- Autorisations par application et paramètres communs sous « Tous les AppImage ». Si une valeur correspond au paramètre commun, la surcharge est automatiquement supprimée.
- Dossier personnel privé par défaut. Vous pouvez autoriser séparément l’accès à Téléchargements, Images, Vidéos, Musique, Documents ou à l’ensemble de `~`.
- Réseau, sockets X11/Wayland, audio (PulseAudio/PipeWire), GPU, KVM, USB et caméras.
- Portails avec filtrage D-Bus : sélecteur de fichiers, apparence (thème), notifications, ouverture de liens et noms de services personnalisés.
- Filtre des appels système (seccomp), `/tmp` isolé et possibilité de choisir des bacs à sable imbriqués.
- Les modifications prennent effet immédiatement. Appseal gère pour vous le script de lancement dans `~/.local/bin` et l’entrée correspondante dans le menu des applications.
- Les paramètres sont conservés lorsque vous déplacez un AppImage dans un autre dossier.
- Interface disponible en 20 langues ; la langue du système est utilisée par défaut (voir [Langues](#langues)).
- Fenêtre adaptative : fonctionne sur les écrans à partir de 360 px de largeur, y compris les téléphones. Sur un écran étroit, la liste des applications et les paramètres s’affichent l’un après l’autre ; sur un écran large, ils sont côte à côte.

## Langues

Russe, portugais brésilien, portugais européen, italien, anglais, allemand, français, polonais, arabe, ukrainien, turc, espagnol, japonais, chinois simplifié et chinois traditionnel. Le coréen, le néerlandais et le vietnamien sont également disponibles. Le suédois et le finnois sont également disponibles.

- **Par défaut :** Appseal utilise la langue du système (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Si aucune traduction n’est disponible pour cette langue, l’interface s’affiche en anglais.
- **Choix manuel :** Tous les AppImages → Paramètres communs → Langue. Les noms des langues sont affichés dans leur propre langue. Le choix prend effet après le redémarrage ; « Selon le système » rétablit la sélection automatique.
- L’arabe s’affiche de droite à gauche.
- Les messages affichés par `appseal --run` sont traduits, tout comme le récapitulatif de `--sync` ; les messages d’erreur individuels de `--sync` ne sont pas encore traduits. Le rapport `--diagnose` ainsi que les messages propres à Appseal dans les journaux et les scripts wrapper générés sont actuellement disponibles uniquement en anglais.

Pour ajouter ou corriger une traduction, consultez [docs/TRANSLATING.md](docs/TRANSLATING.md) (en anglais).

## Installation

Processeurs pris en charge : `x86_64` et `aarch64` (ARM64). Sur l’hôte, `bubblewrap` et `xdg-dbus-proxy` doivent être installés (ce dernier est nécessaire aux portails).

**Depuis un paquet précompilé (le plus simple).** Téléchargez le fichier correspondant à votre processeur depuis la page des [versions](https://github.com/TamikHui/Appseal/releases), puis installez-le :

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # PC et ordinateurs portables classiques
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Exécutez `uname -m` pour connaître votre architecture. Flatpak télécharge automatiquement l’environnement d’exécution GNOME depuis Flathub. Pour vérifier un téléchargement : `sha256sum -c SHA256SUMS --ignore-missing`.

**Depuis les sources :**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # construit le paquet Flatpak, l’installe et lance l’application (sans exécuter les tests)
```

Pour en savoir plus sur la compilation : [docs/BUILDING.md](docs/BUILDING.md) (en russe).

## Fonctionnement

Appseal ne lance pas directement les applications. Pour chaque AppImage, il crée un script wrapper (`~/.local/bin/appseal-<name>-<hash>`) et un fichier `.desktop`. Le script construit les arguments de `bwrap` à partir des autorisations choisies, puis lance l’AppImage. Les profils sont stockés dans `~/.config/appseal/profiles/`.

## Limites connues

- **Enregistrement à côté du fichier source.** Avec « Portail : sélecteur de fichiers », l’application ne reçoit que le fichier que vous avez sélectionné et ne peut pas en créer un nouveau à côté ; le résultat reste donc dans un fichier caché `.xdp-…`. Pour ces applications (par exemple compressO), autorisez le dossier nécessaire, comme Vidéos, puis désactivez le portail du sélecteur de fichiers, ou choisissez un dossier de sortie dans les paramètres propres à l’application.
- **Thème sombre dans GTK3/WebKitGTK.** Ces applications ne récupèrent pas le thème de couleurs via le portail. Lorsque « Portail : apparence » est activé, Appseal leur transmet donc le thème sombre via `GTK_THEME` et le fichier `gtk-3.0/settings.ini`.
- Le projet a été testé sur Fedora Atomic. Le comportement peut varier sur les autres distributions ; les rapports de bogues sont les bienvenus.
- **Bouton « Afficher dans le dossier ».** Les applications (compressO et d’autres applications Tauri/Electron) demandent à l’hôte de mettre un fichier en évidence via `org.freedesktop.FileManager1`. Cette fonction est bloquée par défaut dans le bac à sable : activez « Gestionnaire de fichiers : afficher dans le dossier ». La fenêtre du gestionnaire de fichiers s’ouvre sur l’hôte ; elle ne peut donc retrouver le fichier qu’à partir de son chemin réel. Si l’application a enregistré son résultat dans son dossier personnel privé (`~/.local/share/appseal/appdata/<id>`), le mauvais emplacement s’ouvrira. Dans ce cas, choisissez un dossier de sortie parmi ceux proposés (par exemple Vidéos).
- **Téléphones.** L’adaptation a été vérifiée automatiquement (fenêtre de 360 px, panneaux escamotables, bouton Retour et toutes les langues), mais pas sur un véritable téléphone. La saisie tactile, le clavier à l’écran et l’exécution sous Phosh doivent encore être testés sur un appareil.
- **Autres architectures.** Le filtre des appels système (seccomp) est compilé uniquement pour `x86_64` et `aarch64`. Sur `riscv64` ou ARM 32 bits, par exemple, les applications s’exécutent sans ce filtre : l’interrupteur « Filtre des appels système » n’a aucun effet et un avertissement apparaît dans le journal.

## Sécurité d’Appseal lui-même

Pour exécuter `bwrap` sur l’hôte, la version Flatpak a besoin des autorisations `--filesystem=home` et `--talk-name=org.freedesktop.Flatpak`. Ces autorisations sont étendues : vous accordez votre confiance à Appseal lui-même, et pas uniquement aux applications contenues dans le bac à sable.

## Tests

Les tests sont destinés aux développeurs et ne sont pas exécutés lors d’une installation normale.

```bash
./build.sh test       # tests uniquement
./build.sh check      # tests, puis compilation et installation
```

Les tests d’intégration exécutent les véritables `bwrap` et `xdg-dbus-proxy` ; ils sont ignorés si ces outils sont absents. Les tests de localisation et de fenêtre nécessitent `msgfmt` (paquet `gettext`) ; la vérification du modèle de traduction nécessite également les règles `metainfo.its` (paquet `appstream`). Dans l’intégration continue (CI), les tests s’exécutent sur `x86_64` et `aarch64`.

## Licence

GPL-3.0-or-later, voir [LICENSE](LICENSE). Les modifications sont répertoriées dans [CHANGELOG.md](CHANGELOG.md) (en russe).
