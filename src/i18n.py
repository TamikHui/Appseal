"""Appseal localization (gettext).

The source language of the interface is English: strings in the code are written in English and wrapped in `_()`.
Translations live in `po/*.po`; on installation they are turned into
`<prefix>/share/locale/<language>/LC_MESSAGES/appseal.mo`.

By default the language is taken from the system (LANGUAGE, LC_ALL, LC_MESSAGES, LANG, as in GNU gettext).
The user can choose another one in the settings: the `language` key in settings.json,
an empty string means "follow the system".

    _("text")            — translation at call time (for everything built while the program runs);
    N_("text")           — only a mark for xgettext: the translation is done later, at the point of use
                           (for module-level tables);
    C_("context", "text") — translation with a context (msgctxt).
"""
import gettext
import os
import pathlib

DOMAIN = "appseal"

# Language code -> its name in that language. The order is the same as in the selection list in the window.
# "en" is the language of the source strings; it has no separate .po file.
LANGUAGES = {
    "ru": "Русский",
    "sv": "Svenska",
    "pt_BR": "Português (Brasil)",
    "pt_PT": "Português (Portugal)",
    "it": "Italiano",
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "fi": "Suomi",
    "pl": "Polski",
    "ar": "العربية",
    "uk": "Українська",
    "vi": "Tiếng Việt",
    "tr": "Türkçe",
    "es": "Español",
    "ja": "日本語",
    "ko": "한국어",
    "nl": "Nederlands",
    "zh_CN": "简体中文",
    "zh_TW": "繁體中文",
}
SOURCE_LANGUAGE = "en"
RTL_LANGUAGES = frozenset({"ar"})

# System locale -> our code, when there is no exact match.
_ALIASES = {
    "pt": "pt_BR",
    "zh": "zh_CN",
    "zh_SG": "zh_CN",
    "zh_HK": "zh_TW",
    "zh_MO": "zh_TW",
}

_translation = gettext.NullTranslations()
_current = SOURCE_LANGUAGE


# ------------------------------------------------------------ translation functions

def _(message):
    """Translates a string into the current language. An empty string stays empty (instead of becoming the catalog header)."""
    return _translation.gettext(message) if message else message


def N_(message):
    """A mark for xgettext, with no translation on the spot."""
    return message


def C_(context, message):
    """Translation with a context."""
    return _translation.pgettext(context, message)


# ----------------------------------------------------------- choosing the language

def _normalize(name: str) -> str:
    """'ru_RU.UTF-8@euro' -> 'ru_RU'; 'pt-BR' -> 'pt_BR'."""
    return name.split(".", 1)[0].split("@", 1)[0].strip().replace("-", "_")


def _match(name: str):
    """Our language code for one locale ('pt_BR' -> 'pt_BR', 'zh_HK' -> 'zh_TW'), or None."""
    if name in LANGUAGES:
        return name
    if name in _ALIASES:
        return _ALIASES[name]
    parts = name.split("_")
    base = parts[0].lower()
    if base == "zh":                       # zh_Hant_TW, zh_Hans_CN
        if "Hant" in parts[1:]:
            return "zh_TW"
        if "Hans" in parts[1:]:
            return "zh_CN"
    if base in LANGUAGES:
        return base
    return _ALIASES.get(base)


def resolve(candidates):
    """The first supported language from a priority list of locales; None if there is none."""
    for cand in candidates:
        name = _normalize(cand)
        if name in ("C", "POSIX"):
            break                          # an explicit C means English; we look no further
        code = _match(name) if name else None
        if code:
            return code
    return None


def system_languages(env=None):
    """The system's languages by priority. As in GNU gettext: LANGUAGE counts only if the locale is not C."""
    env = os.environ if env is None else env
    locale_name = next((env[v] for v in ("LC_ALL", "LC_MESSAGES", "LANG") if env.get(v)), "")
    if not locale_name or _normalize(locale_name) in ("C", "POSIX"):
        return []
    names = [n for n in env.get("LANGUAGE", "").split(":") if n]
    return names + [locale_name]


def system_language():
    """The system's supported language, or None (then the interface is English)."""
    return resolve(system_languages())


def valid_language(code) -> bool:
    """A valid setting value: an empty string ("follow the system") or a known code."""
    return code == "" or code in LANGUAGES


def find_localedir():
    """The directory with <language>/LC_MESSAGES/appseal.mo."""
    here = pathlib.Path(__file__).resolve().parent
    env = os.environ.get("APPSEAL_LOCALEDIR")
    candidates = [pathlib.Path(env)] if env else []
    candidates += [here.parent / "locale", pathlib.Path("/app/share/locale"),
                   pathlib.Path("/usr/local/share/locale"), pathlib.Path("/usr/share/locale")]
    for cand in candidates:
        if any(cand.glob(f"*/LC_MESSAGES/{DOMAIN}.mo")):
            return cand
    return candidates[0] if candidates else here.parent / "locale"


def _saved_language() -> str:
    try:
        import settings
        return settings.language()
    except Exception:  # the settings are unavailable: use the system language
        return ""


def setup(language=None, localedir=None) -> str:
    """Turns on the interface language and returns its code.

    language: a code from LANGUAGES, "" means follow the system, None means take it from the settings (where the default is "follow the system").
    If there is no translation catalog, the original English strings stay.
    """
    global _translation, _current
    if language is None:
        language = _saved_language()
    code = language if language in LANGUAGES else (system_language() or SOURCE_LANGUAGE)
    translation = gettext.NullTranslations()
    if code != SOURCE_LANGUAGE:
        mo = pathlib.Path(localedir or find_localedir()) / code / "LC_MESSAGES" / f"{DOMAIN}.mo"
        try:
            with open(mo, "rb") as fh:
                translation = gettext.GNUTranslations(fh)
        except (OSError, ValueError):  # ValueError/OSError: the file is missing or damaged
            code = SOURCE_LANGUAGE
    _translation, _current = translation, code
    return code


def current_language() -> str:
    return _current


def is_rtl() -> bool:
    """Whether the current language is written right to left (for the GTK interface direction)."""
    return _current in RTL_LANGUAGES
