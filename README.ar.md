<p align="center">
  <img src="data/icons/hicolor/512x512/apps/io.github.tamikhui.Appseal.png" width="112" alt="Appseal icon">
</p>

<h1 align="center">Appseal</h1>

<p align="center">
  <strong>تحكّم في الموارد التي يمكن لتطبيقات AppImage الوصول إليها.</strong><br>
  مدير رسومي لصناديق العزل لتطبيقات AppImage على Linux.
</p>

<p align="center">
  <a href="https://github.com/TamikHui/Appseal/releases"><img src="https://img.shields.io/github/v/release/TamikHui/Appseal?label=release" alt="Latest release"></a>
  <a href="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml"><img src="https://github.com/TamikHui/Appseal/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/"><img src="https://img.shields.io/badge/Get%20it%20on-FlatPark-4a86cf?logo=flatpak&logoColor=white" alt="Get it on FlatPark"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg" alt="GPL-3.0-or-later license"></a>
</p>

[English](README.md) · [Русский](README.ru.md) · [Português (Brasil)](README.pt_BR.md) · [Português (Portugal)](README.pt_PT.md) · [Italiano](README.it.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [简体中文](README.zh_CN.md) · [繁體中文](README.zh_TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [Svenska](README.sv.md) · [Suomi](README.fi.md) · [Polski](README.pl.md) · [Türkçe](README.tr.md) · **العربية**

<div dir="rtl" align="right">

أداة رسومية لإدارة أذونات العزل لتطبيقات AppImage، على غرار [Flatseal](https://github.com/tchx84/Flatseal).
يُشغَّل كل تطبيق AppImage عبر [bubblewrap](https://github.com/containers/bubblewrap)، ولا يحصل إلا على الأذونات التي تمنحها له.


<p align="center">
  <img src="screen1.png" width="32%" alt="قائمة تطبيقات Appseal والأذونات">
  <img src="screen2.png" width="32%" alt="الإعدادات المشتركة وإعدادات كل تطبيق">
  <img src="screen3.png" width="32%" alt="خيارات إضافية لصندوق العزل في Appseal">
</p>

<p align="center">
  <strong><a href="https://flatpark.org/apps/io.github.tamikhui.Appseal/">التثبيت من FlatPark</a> · <a href="https://github.com/TamikHui/Appseal/releases">تنزيل أحدث إصدار</a></strong>
</p>

## الميزات

- أذونات مستقلة لكل تطبيق، إلى جانب إعدادات مشتركة ضمن «كل تطبيقات AppImage». إذا تطابقت قيمة أحد التطبيقات مع القيمة المشتركة، يُزال التجاوز تلقائيًا.
- مجلد شخصي خاص افتراضيًا. يمكنك منح الوصول بشكل منفصل إلى مجلدات التنزيلات والصور والفيديو والموسيقى والمستندات، أو إلى المجلد الشخصي بالكامل `~`.
- دعم الشبكة ومقابس X11/Wayland والصوت (PulseAudio/PipeWire) ووحدة معالجة الرسوميات (GPU) وKVM وUSB والكاميرات.
- بوابات سطح المكتب مع تصفية D-Bus: منتقي الملفات، والمظهر (السمة)، والإشعارات، وفتح الروابط، وأسماء الخدمات المخصصة.
- مرشّح لاستدعاءات النظام (seccomp)، ومجلد `/tmp` معزول، وخيار استخدام صناديق رمل متداخلة.
- تُطبَّق التغييرات فورًا. ويتولى Appseal تحديث سكربت التشغيل في `~/.local/bin` ومدخل التطبيق في قائمة التطبيقات.
- تبقى الإعدادات محفوظة عند نقل ملف AppImage إلى مجلد آخر.
- الواجهة متاحة بـ 20 لغة، وتُستخدم لغة النظام افتراضيًا (راجع [اللغات](#اللغات)).
- نافذة متكيفة: تعمل على الشاشات التي لا يقل عرضها عن 360 بكسل، بما فيها الهواتف. على الشاشات الضيقة تظهر قائمة التطبيقات والإعدادات بالتتابع، وعلى الشاشات الواسعة تظهر جنبًا إلى جنب.

## اللغات

الروسية، والبرتغالية البرازيلية، والبرتغالية الأوروبية، والإيطالية، والإنجليزية، والألمانية، والفرنسية، والبولندية، والعربية، والأوكرانية، والتركية، والإسبانية، واليابانية، والصينية المبسطة، والصينية التقليدية。 وتتوفر أيضًا الكورية والهولندية والفيتنامية. وتتوفر أيضًا السويدية والفنلندية.

- **الاختيار الافتراضي:** يستخدم Appseal لغة النظام (`LANGUAGE` و`LC_ALL` و`LC_MESSAGES` و`LANG`). إذا لم تتوفر ترجمة للغة المحددة، تظهر الواجهة بالإنجليزية.
- **الاختيار اليدوي:** «كل تطبيقات AppImage» ← «الإعدادات المشتركة» ← «اللغة». تُعرض أسماء اللغات بلغاتها الأصلية. يسري الاختيار بعد إعادة تشغيل Appseal؛ اختر «افتراضي النظام» للعودة إلى الاختيار التلقائي.
- تُعرض الواجهة العربية من اليمين إلى اليسار.
- رسائل الأمر `appseal --run` مترجمة، وكذلك ملخص الأمر `--sync`؛ أما رسائل الأخطاء الفردية للأمر `--sync` فلم تُترجم بعد. تقرير `--diagnose` ورسائل Appseal الخاصة في السجلات وسكربتات التشغيل المُنشأة متاحة حاليًا بالإنجليزية فقط.

لإضافة ترجمة أو تصحيحها، راجع [docs/TRANSLATING.md](docs/TRANSLATING.md).

## التثبيت

المعالجات المدعومة: `x86_64` و`aarch64` (ARM64). يجب أن يتوفر على النظام المضيف كل من `bubblewrap` و`xdg-dbus-proxy` (الأخير مطلوب لدعم البوابات).

**استخدام حزمة جاهزة (الطريقة الأسهل).** نزّل الملف المناسب لمعالجك من صفحة [الإصدارات (Releases)](https://github.com/TamikHui/Appseal/releases)، ثم ثبّته:

```bash
flatpak install --user ./appseal-<version>-x86_64.flatpak    # أجهزة الكمبيوتر والمحمولة العادية
flatpak install --user ./appseal-<version>-aarch64.flatpak   # ARM64
```

نفّذ `uname -m` لمعرفة معمارية جهازك. ينزّل Flatpak بيئة تشغيل GNOME من Flathub تلقائيًا. للتحقق من الملف الذي نزّلته: `sha256sum -c SHA256SUMS --ignore-missing`.

**البناء من المصدر:**

```bash
git clone https://github.com/TamikHui/Appseal.git
cd Appseal
./build.sh run        # بناء Flatpak وتثبيته وتشغيله (من دون تشغيل الاختبارات)
```

لمزيد من المعلومات حول البناء، راجع [docs/BUILDING.md](docs/BUILDING.md) (بالروسية).

## كيف يعمل

لا يشغّل Appseal التطبيقات مباشرةً. بل ينشئ لكل ملف AppImage سكربتًا وسيطًا للتشغيل (`~/.local/bin/appseal-<name>-<hash>`) وملف `.desktop`. يجمع السكربت خيارات `bwrap` وفقًا للأذونات التي ضبطتها، ثم يشغّل التطبيق. تُحفظ ملفات التعريف في `~/.config/appseal/profiles/`.

## القيود المعروفة

- **الحفظ بجانب الملف المصدر.** عند تفعيل «البوابة: منتقي الملفات»، لا يحصل التطبيق إلا على الملف الذي اخترته، ولا يمكنه إنشاء ملف جديد بجانبه؛ لذلك تبقى النتيجة ملفًا مخفيًا باسم `.xdp-…`. في التطبيقات التي تعمل بهذه الطريقة (مثل compressO)، امنح الوصول إلى المجلد المطلوب، مثل «الفيديو»، وعطّل بوابة منتقي الملفات، أو اختر مجلد الإخراج من إعدادات التطبيق نفسه.
- **المظهر الداكن في GTK3/WebKitGTK.** لا تقرأ هذه التطبيقات نظام الألوان من البوابة؛ لذلك، عند تفعيل «البوابة: المظهر»، يمرّر Appseal المظهر الداكن عبر `GTK_THEME` وملف `gtk-3.0/settings.ini`.
- اختُبر المشروع على Fedora Atomic. قد يختلف سلوكه على توزيعات Linux الأخرى؛ نرحّب بالإبلاغ عن الأخطاء.
- **زر «إظهار في المجلد».** تطلب التطبيقات (مثل compressO وتطبيقات Tauri/Electron الأخرى) من النظام المضيف تمييز ملف عبر `org.freedesktop.FileManager1`. يُحظر ذلك افتراضيًا داخل العزل؛ لتفعيله، شغّل خيار «مدير الملفات: إظهار في المجلد». تُفتح نافذة مدير الملفات على النظام المضيف، ولذلك لا يمكنه العثور على الملف إلا عبر مساره الفعلي. إذا حفظ التطبيق النتيجة في مجلده الشخصي الخاص (`~/.local/share/appseal/appdata/<id>`)، فقد يُفتح موقع غير صحيح. في هذه الحالة اختر مجلد إخراج متاحًا، مثل «الفيديو».
- **الهواتف.** جرى التحقق آليًا من تكيف الواجهة (نافذة بعرض 360 بكسل، وطيّ اللوحات، وزر الرجوع، وجميع اللغات)، لكن لم تُختبر بعد على هاتف حقيقي. ما زالت هناك حاجة إلى اختبار اللمس ولوحة المفاتيح على الشاشة والتشغيل ضمن Phosh على جهاز فعلي.
- **المعماريات الأخرى.** يُبنى مرشّح استدعاءات النظام (seccomp) لمعمارِيتي `x86_64` و`aarch64` فقط. على سبيل المثال، تعمل التطبيقات على `riscv64` أو ARM ذي 32 بت من دون هذا المرشّح؛ ولن يكون مفتاح «مرشّح استدعاءات النظام» فعالًا، وسيظهر تحذير في السجل.

## أمان Appseal نفسه

لتشغيل `bwrap` على النظام المضيف، يحتاج إصدار Flatpak إلى الصلاحيتين `--filesystem=home` و`--talk-name=org.freedesktop.Flatpak`. هاتان صلاحيتان واسعتان، لذا فأنت تمنح ثقتك لـ Appseal نفسه، وليس للتطبيقات الموجودة داخل صندوق العزل فحسب.

## الاختبارات

الاختبارات مخصصة للمطورين ولا تُشغَّل أثناء التثبيت العادي.

```bash
./build.sh test       # الاختبارات فقط
./build.sh check      # تشغيل الاختبارات، ثم البناء والتثبيت
```

تشغّل اختبارات التكامل برنامجي `bwrap` و`xdg-dbus-proxy` الفعليين، ويتم تخطيها إذا لم يكونا مثبتين. تحتاج اختبارات الترجمة والنافذة إلى `msgfmt` (حزمة `gettext`)؛ كما يتطلب فحص قالب الترجمة قواعد `metainfo.its` (حزمة `appstream`). تُشغّل اختبارات CI على معماريتي `x86_64` و`aarch64`.

## الترخيص

الترخيص GPL-3.0-or-later؛ راجع [LICENSE](LICENSE). التغييرات مدرجة في [CHANGELOG.md](CHANGELOG.md) (بالروسية).

</div>
