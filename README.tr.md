<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>AppImage uygulamalarınızın erişebileceği kaynakları denetleyin.</strong><br>
  Linux için grafiksel AppImage korumalı alan yöneticisi.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · **Türkçe** · [العربية](README.ar.md)

Appseal, [Flatseal](https://github.com/tchx84/Flatseal) tarzında, AppImage uygulamalarının korumalı alan izinlerini yönetmek için grafiksel bir araçtır. Her AppImage, [bubblewrap](https://github.com/containers/bubblewrap) üzerinden yalnızca sizin verdiğiniz izinlerle başlatılır.


<p align="center">
  <img src="screen1.png" width="32%" alt="Appseal uygulama listesi ve izinler">
  <img src="screen2.png" width="32%" alt="Ortak ve uygulamaya özel ayarlar">
  <img src="screen3.png" width="32%" alt="Appseal ek korumalı alan seçenekleri">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">FlatPark üzerinden yükle</a> · <a href="https://github.com/TamikHui/Appseal/releases">En son sürümü indir</a></strong>
</p>

## Özellikler

- Uygulama başına izinler ve tüm AppImage’lar için ortak ayarlar. Bir değer ortak ayarla aynıysa, uygulamaya özel geçersiz kılma otomatik olarak kaldırılır.
- Varsayılan olarak özel bir ev klasörü kullanılır. İsterseniz İndirilenler, Resimler, Videolar, Müzik, Belgeler klasörlerine veya tüm `~` dizinine ayrı ayrı erişim verebilirsiniz.
- Ağ, X11/Wayland soketleri, ses (PulseAudio/PipeWire), GPU, KVM, USB ve kameralar.
- D-Bus filtrelemeli portallar: dosya seçici, görünüm (tema), bildirimler, bağlantı açma ve özel hizmet adları.
- Sistem çağrısı filtresi (seccomp), yalıtılmış `/tmp` ve iç içe korumalı alan seçenekleri.
- Değişiklikler anında uygulanır. Appseal, `~/.local/bin` konumundaki başlatma betiğini ve uygulama menüsü girdisini sizin için güncel tutar.
- Bir AppImage’ı başka bir klasöre taşıdığınızda ayarları korunur.
- Arayüz 20 dilde kullanılabilir; varsayılan olarak sistem dili seçilir (bkz. [Diller](#diller)).
- Uyarlanabilir pencere: telefonlar dâhil, en az 360 px genişliğindeki ekranlarda çalışır. Dar ekranda uygulama listesi ve ayarlar alt alta, geniş ekranda yan yana gösterilir.

## Diller

Rusça, Brezilya Portekizcesi, Avrupa Portekizcesi, İtalyanca, İngilizce, Almanca, Fransızca, Lehçe, Arapça, Ukraynaca, Türkçe, İspanyolca, Japonca, Basitleştirilmiş Çince ve Geleneksel Çince. Korece, Felemenkçe ve Vietnamca da kullanılabilir. İsveççe ve Fince de kullanılabilir.

- **Varsayılan:** Appseal sistem dilini (`LANGUAGE`, `LC_ALL`, `LC_MESSAGES`, `LANG`) kullanır. Bu dil için çeviri yoksa arayüz İngilizce gösterilir.
- **Elle seçme:** Tüm AppImage’lar → Ortak ayarlar → Dil. Dil adları kendi dillerinde gösterilir. Seçim, Appseal yeniden başlatıldıktan sonra geçerli olur; otomatik seçime dönmek için «Sistem varsayılanı» seçeneğini kullanın.
- Arapça arayüz sağdan sola görüntülenir.
- `appseal --run` komutunun yazdırdığı iletiler ve `--sync` özeti çevrilmiştir; ancak `--sync` komutunun tek tek hata iletileri henüz çevrilmemiştir. `--diagnose` raporu ile Appseal’ın günlüklerde ve oluşturulan sarmalayıcı betiklerdeki kendi iletileri şu anda yalnızca İngilizcedir.

Çeviri eklemek veya düzeltmek için [docs/TRANSLATING.md](docs/TRANSLATING.md) dosyasına bakın.

## Kurulum

Desteklenen işlemci mimarileri: `x86_64` ve `aarch64` (ARM64). Ana sistemde `bubblewrap` ve `xdg-dbus-proxy` (portallar için gereklidir) kurulu olmalıdır.

**Önceden derlenmiş paketten (en kolay yöntem).** [Releases](https://github.com/TamikHui/Appseal/releases) sayfasından işlemci mimarinize uygun dosyayı indirin ve kurun:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # standart masaüstü ve dizüstü bilgisayarlar
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

Mimariniz için `uname -m` komutunu çalıştırın. Flatpak, GNOME çalışma ortamını Flathub’dan otomatik olarak indirir. İndirilen dosyayı doğrulamak için: `sha256sum -c SHA256SUMS --ignore-missing`.

**Kaynak koddan:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # Flatpak'i derler, kurar ve başlatır (testler çalıştırılmaz)
```

Derleme hakkında daha fazla bilgi: [docs/BUILDING.md](docs/BUILDING.md) (Rusça).

## Nasıl çalışır?

Appseal uygulamaları doğrudan başlatmaz. Her AppImage için bir sarmalayıcı betik (`~/.local/bin/appseal-<name>-<hash>`) ve bir `.desktop` dosyası oluşturur. Betik, izinlerinize göre `bwrap` bağımsız değişkenlerini hazırlar ve AppImage’ı başlatır. Profiller `~/.config/appseal/profiles/` konumunda saklanır.

## Bilinen sınırlamalar

- **Kaynak dosyanın yanına kaydetme.** «Portal: dosya seçici» açıkken uygulama yalnızca seçtiğiniz dosyayı alır ve yanına yeni bir dosya oluşturamaz; bu nedenle sonuç gizli bir `.xdp-…` dosyası olarak kalır. Bu tür uygulamalarda (örneğin compressO) gereken klasöre (örneğin Videolar) erişim verip dosya seçici portalını kapatın veya uygulamanın kendi ayarlarından bir çıktı klasörü seçin.
- **GTK3/WebKitGTK koyu teması.** Bu uygulamalar renk şemasını portaldan okumaz. Bu nedenle «Portal: görünüm» açıkken Appseal koyu şemayı `GTK_THEME` ve `gtk-3.0/settings.ini` dosyası üzerinden iletir.
- Proje Fedora Atomic üzerinde test edilmiştir. Diğer dağıtımlarda farklı davranışlar görülebilir; hata bildirimleri memnuniyetle karşılanır.
- **«Klasörde göster» düğmesi.** Uygulamalar (compressO ve diğer Tauri/Electron uygulamaları), `org.freedesktop.FileManager1` üzerinden ana sistemin dosya yöneticisinden bir dosyayı vurgulamasını isteyebilir. Bu özellik korumalı alanda varsayılan olarak engellenir; kullanmak için «Dosya yöneticisi: klasörde göster» seçeneğini açın. Dosya yöneticisi ana sistemde açılır ve dosyayı yalnızca gerçek yolu üzerinden bulabilir. Uygulama sonucu kendi özel ev klasörüne (`~/.local/share/appseal/appdata/<id>`) kaydettiyse yanlış konum açılabilir. Böyle durumlarda kullanılabilir klasörlerden birini (örneğin Videolar) çıktı konumu olarak seçin.
- **Telefonlar.** Uyarlanabilir arayüz otomatik testlerle (360 px pencere, panellerin daraltılması, Geri düğmesi ve tüm diller) doğrulanmıştır; ancak gerçek bir telefonda test edilmemiştir. Dokunmatik kullanım, ekran klavyesi ve Phosh üzerinde çalışma gerçek bir cihazda sınanmalıdır.
- **Diğer mimariler.** Sistem çağrısı filtresi (seccomp) yalnızca `x86_64` ve `aarch64` için derlenir. Örneğin `riscv64` veya 32 bit ARM sistemlerinde uygulamalar bu filtre olmadan çalışır: «Sistem çağrısı filtresi» anahtarının etkisi olmaz ve günlüğe bir uyarı yazılır.

## Appseal’ın kendi güvenliği

Ana sistemde `bwrap` çalıştırabilmek için Flatpak sürümünün `--filesystem=home` ve `--talk-name=org.freedesktop.Flatpak` izinlerine ihtiyacı vardır. Bunlar kapsamlı izinlerdir; dolayısıyla yalnızca korumalı alandaki uygulamalara değil, Appseal’ın kendisine de güvenmeniz gerekir.

## Testler

Testler geliştiriciler içindir ve normal kurulum sırasında çalıştırılmaz.

```bash
./build.sh test       # yalnızca testleri çalıştırır
./build.sh check      # testleri çalıştırır, ardından derler ve kurar
```

Entegrasyon testleri gerçek `bwrap` ve `xdg-dbus-proxy` programlarını çalıştırır; bunlar yoksa ilgili testler atlanır. Yerelleştirme ve pencere testleri için `msgfmt` (`gettext` paketi), çeviri şablonunu denetlemek için ayrıca `metainfo.its` kuralları (`appstream` paketi) gerekir. CI testleri `x86_64` ve `aarch64` mimarilerinde çalıştırır.

## Lisans

GPL-3.0-or-later; ayrıntılar için [LICENSE](LICENSE) dosyasına bakın. Değişiklikler [CHANGELOG.md](CHANGELOG.md) dosyasında listelenmiştir (Rusça).
