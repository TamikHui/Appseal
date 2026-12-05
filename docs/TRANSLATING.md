# Переводы / Translating

*English summary: strings in the code are English and wrapped in `_()`; translations live in `po/<lang>.po`. Edit the `.po` file for your language (keep `{placeholders}` unchanged, no `<`, `>` or `&`), run `meson compile -C builddir appseal-update-po`, and open a pull request.*

Исходный язык строк в коде — английский, переводы лежат в `po/`.

## Что где

- `po/LINGUAS` — список языков (кроме английского: у него нет отдельного файла).
- `po/POTFILES.in` — файлы, из которых берутся строки (`src/*.py`, `data/*.in`).
- `po/appseal.pot` — шаблон; `po/<язык>.po` — переводы.
- `src/i18n.py` — список языков с названиями на них самих (`LANGUAGES`), выбор языка по системе, функции `_()`, `N_()`, `C_()`.

## Как править перевод

1. Откройте `po/<язык>.po` и исправьте `msgstr`. Подстановки вида `{path}`, `{count}`, `{error}` оставляйте как есть: можно менять их порядок, но не имена.
2. В переводах не должно быть символов `<`, `>` и `&`: тосты и подписи разбирают разметку Pango.
3. Строки с `msgctxt "size unit"` — единицы размера (байт, КБ, МБ, ГБ).
4. Проверьте: `msgfmt -c --statistics -o /dev/null po/<язык>.po`.
5. Запустите `python3 -m unittest tests.test_i18n`: он проверит полноту каталога и совпадение подстановок.

## Как добавить язык

1. Добавьте код в `po/LINGUAS` и в `LANGUAGES` в `src/i18n.py` (название языка — на нём самом). Для письма справа налево добавьте код в `RTL_LANGUAGES`.
2. `msginit --no-translator -l <код> -i po/appseal.pot -o po/<код>.po` и переведите все строки.
3. Если у языка есть региональные варианты, при необходимости добавьте соответствие в `_ALIASES` (как `zh_HK` → `zh_TW`).
4. Обновите список в `tests/test_i18n.py` (`test_every_requested_language_is_present`).

## Как добавлять строки в код

- Пишите по-английски и оборачивайте в `_("...")`. Подстановки — через `{имя}` и `.format(...)`, не через f-строки: f-строку перевести нельзя.
- Для таблиц на уровне модуля (как `SWITCHES` и `GROUPS` в `window.py`) используйте `N_("...")`, а перевод делайте там, где строка попадает в виджет: `_(title)`.
- Не присваивайте имя `_` (ни `for x, _ in …`, ни `_, y = …`): внутри такой функции `_()` перестаёт быть переводом. Берите `_unused` или `_rest`. Это проверяет `tests/test_i18n.py`.
- После изменений обновите шаблон и каталоги: `meson compile -C builddir appseal-pot appseal-update-po`. Тест `test_pot_is_up_to_date_with_sources` напомнит, если шаблон устарел.
- Отчёт `--diagnose`, журналы и тексты в скриптах-обёртках (`sandbox.py`) пока не переводятся.
