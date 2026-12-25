"""Localization tests: catalog completeness, language selection, the language setting and source hygiene."""
import ast
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HERE))

import i18n  # noqa: E402
import appseal_paths as paths  # noqa: E402
import settings  # noqa: E402
from i18n_helpers import PO_DIR, compiled_localedir, parse_po  # noqa: E402

PLACEHOLDER = re.compile(r"\{[a-z_]+\}")
TRANSLATED_MODULES = ("window.py", "editors.py", "appseal.py")
CYRILLIC = re.compile(r"[А-Яа-яЁё]")


def linguas():
    return [l.strip() for l in (PO_DIR / "LINGUAS").read_text().splitlines() if l.strip() and not l.startswith("#")]


class CatalogTests(unittest.TestCase):
    def test_every_requested_language_is_present(self):
        wanted = {"ru", "pt_BR", "pt_PT", "it", "en", "de", "fr", "pl", "ar", "uk", "tr", "es", "ja", "ko", "nl", "vi", "fi", "sv", "zh_CN", "zh_TW"}
        self.assertEqual(set(i18n.LANGUAGES), wanted)
        self.assertEqual(set(linguas()), wanted - {i18n.SOURCE_LANGUAGE})

    def test_language_names_are_written_in_their_own_language(self):
        self.assertEqual(i18n.LANGUAGES["ru"], "Русский")
        self.assertEqual(i18n.LANGUAGES["ja"], "日本語")
        self.assertEqual(i18n.LANGUAGES["ko"], "한국어")
        self.assertEqual(i18n.LANGUAGES["nl"], "Nederlands")
        self.assertEqual(i18n.LANGUAGES["vi"], "Tiếng Việt")
        self.assertEqual(i18n.LANGUAGES["fi"], "Suomi")
        self.assertEqual(i18n.LANGUAGES["sv"], "Svenska")
        self.assertEqual(i18n.LANGUAGES["pt_BR"], "Português (Brasil)")
        self.assertEqual(i18n.LANGUAGES["pt_PT"], "Português (Portugal)")
        self.assertEqual(i18n.LANGUAGES["it"], "Italiano")
        self.assertEqual(i18n.LANGUAGES["zh_CN"], "简体中文")
        self.assertEqual(i18n.LANGUAGES["zh_TW"], "繁體中文")
        self.assertEqual(i18n.LANGUAGES["ar"], "العربية")
        self.assertEqual(len(set(i18n.LANGUAGES.values())), len(i18n.LANGUAGES))

    def test_catalogs_are_complete_and_consistent(self):
        template = parse_po(PO_DIR / "appseal.pot")
        self.assertGreater(len(template), 100)
        keys = {(ctx, mid) for ctx, mid, _s, _f in template}
        for lang in linguas():
            with self.subTest(lang=lang):
                entries = parse_po(PO_DIR / f"{lang}.po")
                self.assertEqual({(c, m) for c, m, _s, _f in entries}, keys, "the set of strings does not match appseal.pot")
                for ctx, msgid, msgstr, flags in entries:
                    self.assertTrue(msgstr.strip(), f"{lang}: no translation for '{msgid}'")
                    self.assertNotIn("fuzzy", flags, f"{lang}: '{msgid}' is marked fuzzy")
                    self.assertEqual(sorted(PLACEHOLDER.findall(msgid)), sorted(PLACEHOLDER.findall(msgstr)),
                                     f"{lang}: the placeholders differ in '{msgid}'")
                    # toasts and labels are parsed as Pango markup: special characters are not allowed in translations
                    self.assertFalse(set("<>&") & set(msgstr), f"{lang}: markup in '{msgid}'")

    def test_translations_actually_differ_from_english(self):
        # at least the overwhelming majority of strings are really translated, not copied
        template = {(c, m) for c, m, _s, _f in parse_po(PO_DIR / "appseal.pot")}
        for lang in linguas():
            same = [m for c, m, s, _f in parse_po(PO_DIR / f"{lang}.po") if s == m]
            self.assertLess(len(same), len(template) * 0.2, f"{lang}: too many untranslated strings: {same[:5]}")

    def test_pot_is_up_to_date_with_sources(self):
        xgettext = shutil.which("xgettext")
        if not xgettext:
            self.skipTest("no xgettext")
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "x.pot"
            subprocess.run([xgettext, "--from-code=UTF-8", "--keyword=_", "--keyword=N_", "--keyword=C_:1c,2",
                            "-f", "po/POTFILES.in", "-o", str(out)], cwd=ROOT, check=True)
            fresh = {(c, m) for c, m, _s, _f in parse_po(out)}
        stored = {(c, m) for c, m, _s, _f in parse_po(PO_DIR / "appseal.pot")}
        self.assertEqual(fresh, stored, "po/appseal.pot is out of date: run `meson compile -C build appseal-pot`")

    def test_potfiles_exist(self):
        for line in (PO_DIR / "POTFILES.in").read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                self.assertTrue((ROOT / line.strip()).is_file(), line)


@unittest.skipUnless(compiled_localedir(), "no msgfmt")
class RuntimeTests(unittest.TestCase):
    def tearDown(self):
        i18n.setup("en")

    def test_each_language_loads_and_translates(self):
        for lang in linguas():
            with self.subTest(lang=lang):
                self.assertEqual(i18n.setup(lang, compiled_localedir()), lang)
                self.assertNotEqual(i18n._("Cancel"), "Cancel")
                self.assertEqual(i18n.current_language(), lang)

    def test_source_language_keeps_english(self):
        self.assertEqual(i18n.setup("en", compiled_localedir()), "en")
        self.assertEqual(i18n._("Cancel"), "Cancel")

    def test_known_phrases(self):
        i18n.setup("ru", compiled_localedir())
        self.assertEqual(i18n._("Cancel"), "Отмена")
        self.assertEqual(i18n.C_("size unit", "KB"), "КБ")
        i18n.setup("de", compiled_localedir())
        self.assertEqual(i18n._("Cancel"), "Abbrechen")

    def test_placeholders_survive_formatting(self):
        i18n.setup("pl", compiled_localedir())
        text = i18n._("{name}: exited with code {code}").format(name="X", code=3)
        self.assertIn("X", text)
        self.assertIn("3", text)
        self.assertNotIn("{", text)

    def test_empty_string_is_not_replaced_by_catalog_header(self):
        i18n.setup("ru", compiled_localedir())
        self.assertEqual(i18n._(""), "")

    def test_unknown_message_is_returned_as_is(self):
        i18n.setup("ru", compiled_localedir())
        self.assertEqual(i18n._("Wayland"), "Wayland")

    def test_missing_catalog_falls_back_to_english(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(i18n.setup("de", tmp), "en")
            self.assertEqual(i18n._("Cancel"), "Cancel")

    def test_unsupported_system_language_falls_back_to_english(self):
        # we have no Swahili: the interface stays English instead of breaking
        for env in ({"LANG": "sw_KE.UTF-8"}, {"LANG": "sw_TZ.UTF-8", "LANGUAGE": "sw"}):
            with self.subTest(env=env):
                self.assertIsNone(i18n.resolve(i18n.system_languages(env)))
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(i18n.setup("", tmp), "en")

    def test_follows_system_language_by_default(self):
        old = {k: os.environ.get(k) for k in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")}
        try:
            for k in old:
                os.environ.pop(k, None)
            os.environ["LANG"] = "fr_FR.UTF-8"
            self.assertEqual(i18n.setup("", compiled_localedir()), "fr")
            os.environ["LANG"] = "xx_XX.UTF-8"
            self.assertEqual(i18n.setup("", compiled_localedir()), "en")
        finally:
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

    def test_explicit_choice_wins_over_system_language(self):
        old = os.environ.get("LANG")
        os.environ["LANG"] = "fr_FR.UTF-8"
        try:
            self.assertEqual(i18n.setup("ja", compiled_localedir()), "ja")
        finally:
            os.environ.pop("LANG", None) if old is None else os.environ.__setitem__("LANG", old)


class ResolveTests(unittest.TestCase):
    def test_locale_names(self):
        cases = {
            "ru_RU.UTF-8": "ru", "ru": "ru", "pt_BR.UTF-8": "pt_BR", "pt_PT": "pt_PT", "pt": "pt_BR", "it_IT.UTF-8": "it", "en_GB.UTF-8": "en",
            "de_AT.UTF-8": "de", "fr_CA": "fr", "es_MX.UTF-8": "es", "ar_EG.UTF-8": "ar", "uk_UA.UTF-8": "uk",
            "tr_TR": "tr", "ja_JP.UTF-8": "ja", "ko_KR.UTF-8": "ko", "nl_NL.UTF-8": "nl", "vi_VN.UTF-8": "vi", "fi_FI.UTF-8": "fi", "sv_SE.UTF-8": "sv", "pl_PL": "pl",
            "zh_CN.UTF-8": "zh_CN", "zh_SG": "zh_CN", "zh": "zh_CN", "zh_Hans_CN": "zh_CN",
            "zh_TW.UTF-8": "zh_TW", "zh_HK.UTF-8": "zh_TW", "zh_MO": "zh_TW", "zh_Hant": "zh_TW",
            "pt-BR": "pt_BR", "pt-PT": "pt_PT", "ru_RU@euro": "ru",
        }
        for name, want in cases.items():
            with self.subTest(name=name):
                self.assertEqual(i18n.resolve([name]), want)

    def test_unsupported_and_c_locales_give_none(self):
        for name in ("xx_XX.UTF-8", "xx", "", "C", "POSIX", "C.UTF-8"):
            with self.subTest(name=name):
                self.assertIsNone(i18n.resolve([name]))

    def test_priority_list_skips_unsupported_but_stops_at_c(self):
        self.assertEqual(i18n.resolve(["xx_XX", "de_DE.UTF-8", "ru"]), "de")
        self.assertIsNone(i18n.resolve(["C", "ru"]))

    def test_system_languages_follow_gnu_rules(self):
        self.assertEqual(i18n.system_languages({"LANG": "ru_RU.UTF-8"}), ["ru_RU.UTF-8"])
        self.assertEqual(i18n.system_languages({"LANG": "ru_RU.UTF-8", "LANGUAGE": "uk:ru"}),
                         ["uk", "ru", "ru_RU.UTF-8"])
        self.assertEqual(i18n.system_languages({"LC_ALL": "de_DE.UTF-8", "LANG": "ru_RU.UTF-8"}), ["de_DE.UTF-8"])
        self.assertEqual(i18n.system_languages({"LANG": "C", "LANGUAGE": "de"}), [])   # LANGUAGE has no effect with C
        self.assertEqual(i18n.system_languages({}), [])

    def test_rtl(self):
        self.assertEqual(i18n.RTL_LANGUAGES, {"ar"})


class SettingsLanguageTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._old = os.environ.get("XDG_CONFIG_HOME")
        os.environ["XDG_CONFIG_HOME"] = self._tmp.name
        self._cfg = paths.config_dir
        paths.config_dir = lambda: pathlib.Path(self._tmp.name)

    def tearDown(self):
        paths.config_dir = self._cfg
        os.environ.pop("XDG_CONFIG_HOME", None) if self._old is None else os.environ.__setitem__("XDG_CONFIG_HOME", self._old)
        self._tmp.cleanup()

    def test_default_is_follow_system(self):
        self.assertEqual(settings.language(), "")

    def test_roundtrip_and_other_settings_untouched(self):
        settings.set_auto_protect(False)
        settings.set_language("zh_TW")
        self.assertEqual(settings.language(), "zh_TW")
        self.assertFalse(settings.auto_protect())
        settings.set_language("")
        self.assertEqual(settings.language(), "")

    def test_unknown_language_is_rejected_and_garbage_is_ignored(self):
        with self.assertRaises(ValueError):
            settings.set_language("klingon")
        settings.set_language("de")
        path = settings.paths.config_dir() / "settings.json"
        path.write_text('{"language": "klingon", "auto_protect": false}', encoding="utf-8")
        self.assertEqual(settings.language(), "")
        path.write_text('{"language": 5}', encoding="utf-8")
        self.assertEqual(settings.language(), "")

    def test_legacy_portuguese_setting_defaults_to_brazilian_portuguese(self):
        path = settings.paths.config_dir() / "settings.json"
        path.write_text('{"language": "pt"}', encoding="utf-8")
        self.assertEqual(settings.language(), "pt_BR")


class SourceHygieneTests(unittest.TestCase):
    def _trees(self):
        for name in TRANSLATED_MODULES:
            src = (SRC / name).read_text(encoding="utf-8")
            yield name, ast.parse(src)

    def test_no_hardcoded_russian_ui_strings(self):
        """In translated modules, Russian is allowed only in comments, docstrings and log.*()."""
        for name, tree in self._trees():
            parent = {}
            for n in ast.walk(tree):
                for c in ast.iter_child_nodes(n):
                    parent[id(c)] = n
            for n in ast.walk(tree):
                if not (isinstance(n, ast.Constant) and isinstance(n.value, str) and CYRILLIC.search(n.value)):
                    continue
                p = parent.get(id(n))
                if isinstance(p, ast.Expr):                       # a docstring
                    continue
                if (isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute)
                        and isinstance(p.func.value, ast.Name) and p.func.value.id == "log"):
                    continue
                self.fail(f"{name}:{n.lineno}: a Russian string outside _(): {n.value[:50]!r}")

    def test_underscore_is_never_rebound(self):
        """`_` is the translation function: the name must not be assigned (otherwise it becomes local inside a function)."""
        for name, tree in self._trees():
            parent = {}
            for n in ast.walk(tree):
                for c in ast.iter_child_nodes(n):
                    parent[id(c)] = n
            for n in ast.walk(tree):
                bad = (isinstance(n, ast.Name) and n.id == "_" and isinstance(n.ctx, ast.Store)) or \
                      (isinstance(n, ast.arg) and n.arg == "_")
                if not bad:
                    continue
                cur, in_lambda = parent.get(id(n)), False
                while cur is not None:
                    if isinstance(cur, ast.Lambda):
                        in_lambda = True
                        break
                    if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Module)):
                        break
                    cur = parent.get(id(cur))
                if not in_lambda:
                    self.fail(f"{name}:{getattr(n, 'lineno', '?')}: the name `_` is rebound")

    def test_translatable_calls_use_literals(self):
        """xgettext sees only string literals: _(variable) in translated modules is an error."""
        allowed_vars = {"title", "subtitle", "desc"}            # values of tables marked with N_()
        for name, tree in self._trees():
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_" and n.args:
                    a = n.args[0]
                    ok = isinstance(a, ast.Constant) or (isinstance(a, ast.Name) and a.id in allowed_vars)
                    self.assertTrue(ok, f"{name}:{n.lineno}: _() received a non-literal")

    def test_every_source_module_that_uses_i18n_is_installed(self):
        listed = (SRC / "meson.build").read_text(encoding="utf-8")
        self.assertIn("'i18n.py'", listed)

    def test_flatpak_keeps_translations_inside_the_app(self):
        # Without this, flatpak-builder moves the *.mo files into a separate .Locale extension (only the system's
        # languages, a different mount path), and the language chosen in the window is not applied after a restart.
        import json
        manifest = json.loads((ROOT / "io.github.tamikhui.Appseal.json").read_text(encoding="utf-8"))
        self.assertIs(manifest.get("separate-locales"), False)

    def test_localedir_is_found_for_any_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            mo = pathlib.Path(tmp) / "uk" / "LC_MESSAGES"
            mo.mkdir(parents=True)
            (mo / f"{i18n.DOMAIN}.mo").write_bytes(b"")
            old = os.environ.get("APPSEAL_LOCALEDIR")
            os.environ["APPSEAL_LOCALEDIR"] = tmp
            try:
                self.assertEqual(i18n.find_localedir(), pathlib.Path(tmp))
            finally:
                if old is None:
                    os.environ.pop("APPSEAL_LOCALEDIR", None)
                else:
                    os.environ["APPSEAL_LOCALEDIR"] = old


if __name__ == "__main__":
    unittest.main()
