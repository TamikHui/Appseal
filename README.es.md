<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>Controla a qué pueden acceder tus aplicaciones AppImage.</strong><br>
  Gestor gráfico de entornos aislados para AppImage en Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>


[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · **Español** · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · [العربية](README.ar.md)

Un gestor gráfico de sandbox para AppImage, en el espíritu de [Flatseal](https://github.com/tchx84/Flatseal).
Cada AppImage se inicia mediante [bubblewrap](https://github.com/containers/bubblewrap) con exactamente los permisos que usted le haya dado.


<p align="center">
  <img src="screen1.png" width="32%" alt="Lista de aplicaciones y permisos de Appseal">
  <img src="screen2.png" width="32%" alt="Ajustes compartidos y por aplicación">
  <img src="screen3.png" width="32%" alt="Opciones adicionales del entorno aislado de Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">Instalar desde FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">Descargar la última versión</a></strong>
</p>

## Características

- Permisos por aplicación y ajustes comunes en «Todos los AppImage». Si un valor coincide con el común, la excepción se elimina sola.
- Carpeta personal privada por defecto. Puede abrir por separado Descargas, Imágenes, Vídeos, Música, Documentos o todo `~`.
- Red, sockets X11/Wayland, audio (PulseAudio/PipeWire), GPU, KVM, USB, cámaras.
- Portales con filtrado de D-Bus: selector de archivos, apariencia (tema), notificaciones, apertura de enlaces y nombres de servicio propios.
- Filtro de llamadas al sistema (seccomp), `/tmp` aislado y elección de sandboxes anidados.
- Los cambios se aplican al instante. Appseal mantiene el script de arranque en `~/.local/bin` y la entrada del menú de aplicaciones.
- Los ajustes se conservan al mover el AppImage a otra carpeta.
- Interfaz en 20 idiomas; por defecto se usa el idioma del sistema (véase [Idiomas](#idiomas)).
- Ventana adaptable: funciona en pantallas desde 360 px, también en teléfonos. En una pantalla estrecha, la lista de aplicaciones y los ajustes se muestran por turnos; en una ancha, uno junto al otro.

## Idiomas

Ruso, portugués de Brasil, portugués de Portugal, italiano, inglés, alemán, francés, polaco, árabe, ucraniano, turco, español, japonés, chino simplificado y chino tradicional. También están disponibles el coreano, el neerlandés y el vietnamita. El sueco y el finés también están disponibles.

- **Por defecto:** Appseal usa el idioma del sistema (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`). Si no hay traducción para él, la interfaz queda en inglés.
- **Elección manual:** Todos los AppImage → Ajustes comunes → Idioma. Los nombres de los idiomas se muestran en su propio idioma. La elección surte efecto tras reiniciar; «Predeterminado del sistema» restablece la selección automática.
- El árabe se muestra de derecha a izquierda.
- Los mensajes que muestra `appseal --run` se traducen, al igual que el resumen de `--sync`; los mensajes de error individuales de `--sync` aún no están traducidos. El informe `--diagnose` y los propios mensajes de Appseal en los registros y en los scripts envoltorio generados solo están disponibles en inglés por ahora.

Para añadir o corregir una traducción, consulte [docs/TRANSLATING.md](docs/TRANSLATING.md) (en ruso, con un resumen en inglés).

## Instalación

Procesadores admitidos: `x86_64` y `aarch64` (ARM64). El sistema necesita `bubblewrap` y `xdg-dbus-proxy` (este último es necesario para los portales).

**Desde un paquete ya compilado (lo más fácil).** Descargue el archivo para su procesador desde la página [Releases](https://github.com/TamikHui/Appseal/releases) e instálelo:

```bash
flatpak install --user ./appseal-<versión>-x86_64.flatpak    # PC y portátiles habituales
flatpak install --user ./appseal-<versión>-aarch64.flatpak   # ARM64
```

Con `uname -m` puede ver su arquitectura. Flatpak descarga por sí mismo el runtime de GNOME desde Flathub. Para comprobar la descarga: `sha256sum -c SHA256SUMS --ignore-missing`.

**Desde el código fuente:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # compila el Flatpak, lo instala y lo inicia (no se ejecutan las pruebas)
```

Más sobre la compilación: [docs/BUILDING.md](docs/BUILDING.md) (en ruso).

## Cómo funciona

Appseal no inicia las aplicaciones por sí mismo. Para cada AppImage escribe un script de arranque (`~/.local/bin/appseal-<nombre>-<hash>`) y un archivo `.desktop`. El script monta los argumentos de `bwrap` según sus permisos e inicia el AppImage. Los perfiles se guardan en `~/.config/appseal/profiles/`.

## Limitaciones conocidas

- **Guardar junto al archivo original.** Con «Portal: selector de archivos», la aplicación recibe solo el archivo elegido y no puede crear uno nuevo a su lado; el resultado queda como un archivo oculto `.xdp-…`. Para estas aplicaciones (por ejemplo, compressO), active la carpeta que necesite, como «Vídeos», y desactive el portal del selector de archivos, o elija la carpeta de salida en los ajustes de la propia aplicación.
- **Tema oscuro en GTK3/WebKitGTK.** Estas aplicaciones no leen el esquema de colores del portal, así que, con «Portal: apariencia» activado, Appseal les pasa el esquema oscuro mediante `GTK_THEME` y el archivo `gtk-3.0/settings.ini`.
- El proyecto se ha probado en Fedora Atomic. En otras distribuciones puede haber diferencias; se agradece que informe de los errores.
- **Botón «Mostrar en la carpeta».** Las aplicaciones (compressO y otras basadas en Tauri/Electron) piden al sistema que resalte un archivo mediante `org.freedesktop.FileManager1`. En la sandbox esto está bloqueado por defecto: active «Gestor de archivos: mostrar en la carpeta». La ventana del gestor de archivos se abre en el sistema, por lo que solo encuentra el archivo por su ruta real. Si la aplicación guardó el resultado en su carpeta personal privada (`~/.local/share/appseal/appdata/<id>`), se abrirá un lugar equivocado. En esos casos, elija una carpeta de salida entre las disponibles (por ejemplo, «Vídeos»).
- **Teléfonos.** La adaptación se ha comprobado de forma automática (ventana de 360 px, paneles plegables, botón Atrás, todos los idiomas), pero no en un teléfono real. El control táctil, el teclado en pantalla y el uso en Phosh deben probarse en un dispositivo.
- **Otras arquitecturas.** El filtro de llamadas al sistema (seccomp) solo se compila para `x86_64` y `aarch64`. En `riscv64` o ARM de 32 bits, por ejemplo, las aplicaciones se ejecutan sin él: el interruptor «Filtro de llamadas al sistema» no hace nada y aparece un aviso en el registro.

## Seguridad del propio Appseal

Para ejecutar `bwrap` en el sistema, la versión Flatpak necesita `--filesystem=home` y `--talk-name=org.freedesktop.Flatpak`. Son permisos amplios, y usted confía en el propio Appseal, no solo en las aplicaciones dentro de la sandbox.

## Pruebas

Las pruebas son para desarrolladores y no se ejecutan en una instalación normal.

```bash
./build.sh test       # solo las pruebas
./build.sh check      # pruebas, luego compilación e instalación
```

Las pruebas de integración ejecutan los `bwrap` y `xdg-dbus-proxy` reales y se omiten si no están. Las pruebas de localización y de la ventana necesitan `msgfmt` (paquete `gettext`); la comprobación de la plantilla de traducciones también requiere las reglas `metainfo.its` (paquete `appstream`). En CI las pruebas se ejecutan en `x86_64` y `aarch64`.

## Licencia

GPL-3.0-or-later, véase [LICENSE](LICENSE). Los cambios se enumeran en [CHANGELOG.md](CHANGELOG.md) (en ruso).
