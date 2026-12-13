# Translating

The source language of the strings in the code is English; translations live in `po/`.

## What is where

- `po/LINGUAS` — the list of languages (except English: it has no separate file).
- `po/POTFILES.in` — the files the strings are extracted from (`src/*.py`, `data/*.in`).
- `po/appseal.pot` — the template; `po/<language>.po` — the translations.
- `src/i18n.py` — the list of languages with their names in their own language (`LANGUAGES`), choosing the language from the system settings, and the functions `_()`, `N_()`, `C_()`.

## How to edit a translation

1. Open `po/<language>.po` and fix the `msgstr`. Keep placeholders such as `{path}`, `{count}`, `{error}` as they are: you may change their order, but not their names.
2. Translations must not contain the characters `<`, `>` and `&`: toasts and labels are parsed as Pango markup.
3. Strings with `msgctxt "size unit"` are size units (byte, KB, MB, GB).
4. Check the file: `msgfmt -c --statistics -o /dev/null po/<language>.po`.
5. Run `python3 -m unittest tests.test_i18n`: it checks that the catalog is complete and that the placeholders match.

## How to add a language

1. Add the code to `po/LINGUAS` and to `LANGUAGES` in `src/i18n.py` (the language name is written in that language). For right-to-left scripts, also add the code to `RTL_LANGUAGES`.
2. Run `msginit --no-translator -l <code> -i po/appseal.pot -o po/<code>.po` and translate all the strings.
3. For regional variants, use region-specific codes in `LINGUAS`, `LANGUAGES` and catalog names (for example, `pt_BR` and `pt_PT`). Add a generic alias in `_ALIASES` only when a sensible default is needed; Appseal maps unqualified `pt` to Brazilian Portuguese. The old saved value `pt` is migrated to `pt_BR`.
4. Update the list in `tests/test_i18n.py` (`test_every_requested_language_is_present`).

## How to add strings to the code

- Write them in English and wrap them in `_("...")`. Use `{name}` placeholders with `.format(...)`, not f-strings: an f-string cannot be translated.
- For module-level tables (like `SWITCHES` and `GROUPS` in `window.py`), use `N_("...")` and translate where the string ends up in a widget: `_(title)`.
- Never assign to the name `_` (neither `for x, _ in …` nor `_, y = …`): inside such a function, `_()` stops being the translation function. Use `_unused` or `_rest` instead. `tests/test_i18n.py` checks this.
- After making changes, update the template and the catalogs: `meson compile -C builddir appseal-pot appseal-update-po`. The test `test_pot_is_up_to_date_with_sources` will remind you if the template is out of date.
- The `--diagnose` report, the logs and the texts in the wrapper scripts (`sandbox.py`) are not translated yet.
