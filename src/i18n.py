"""Локализация Appseal (gettext).

Исходный язык интерфейса — английский: строки в коде пишутся по-английски и оборачиваются в `_()`.
Переводы лежат в `po/*.po`; при установке они превращаются в
`<prefix>/share/locale/<язык>/LC_MESSAGES/appseal.mo`.

По умолчанию язык берётся из системы (LANGUAGE, LC_ALL, LC_MESSAGES, LANG, как у GNU gettext).
Пользователь может выбрать другой в настройках: ключ `language` в settings.json,
пустая строка означает «как в системе».

    _("text")            — перевод в момент вызова (для всего, что строится при работе программы);
    N_("text")           — только пометка для xgettext: перевод делается позже, в точке использования
                           (для таблиц на уровне модуля);
    C_("context", "text") — перевод с контекстом (msgctxt).
"""
import gettext
import os
import pathlib

DOMAIN = "appseal"

# Код языка -> его название на нём самом. Порядок — как в списке выбора в окне.
# "en" — язык исходных строк, отдельного .po у него нет.
LANGUAGES = {
    "ru": "Русский",
    "pt": "Português",
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "pl": "Polski",
    "ar": "العربية",
    "uk": "Українська",
    "tr": "Türkçe",
    "es": "Español",
    "ja": "日本語",
    "zh_CN": "简体中文",
    "zh_TW": "繁體中文",
}
SOURCE_LANGUAGE = "en"
RTL_LANGUAGES = frozenset({"ar"})

# Системная локаль -> наш код, когда точного совпадения нет.
_ALIASES = {
    "zh": "zh_CN",
    "zh_SG": "zh_CN",
    "zh_HK": "zh_TW",
    "zh_MO": "zh_TW",
}

_translation = gettext.NullTranslations()
_current = SOURCE_LANGUAGE


# ------------------------------------------------------------ функции перевода

def _(message):
    """Перевод строки на текущий язык. Пустая строка остаётся пустой (а не заголовком каталога)."""
    return _translation.gettext(message) if message else message


def N_(message):
    """Пометка для xgettext без перевода на месте."""
    return message


def C_(context, message):
    """Перевод с контекстом."""
    return _translation.pgettext(context, message)


# ----------------------------------------------------------- выбор языка

def _normalize(name: str) -> str:
    """'ru_RU.UTF-8@euro' -> 'ru_RU'; 'pt-BR' -> 'pt_BR'."""
    return name.split(".", 1)[0].split("@", 1)[0].strip().replace("-", "_")


def _match(name: str):
    """Наш код языка для одной локали ('pt_BR' -> 'pt', 'zh_HK' -> 'zh_TW') или None."""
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
    """Первый поддерживаемый язык из списка локалей по приоритету; None, если таких нет."""
    for cand in candidates:
        name = _normalize(cand)
        if name in ("C", "POSIX"):
            break                          # явный C — это английский, дальше не смотрим
        code = _match(name) if name else None
        if code:
            return code
    return None


def system_languages(env=None):
    """Языки системы по приоритету. Как у GNU gettext: LANGUAGE действует, только если локаль не C."""
    env = os.environ if env is None else env
    locale_name = next((env[v] for v in ("LC_ALL", "LC_MESSAGES", "LANG") if env.get(v)), "")
    if not locale_name or _normalize(locale_name) in ("C", "POSIX"):
        return []
    names = [n for n in env.get("LANGUAGE", "").split(":") if n]
    return names + [locale_name]


def system_language():
    """Поддерживаемый язык системы или None (тогда интерфейс английский)."""
    return resolve(system_languages())


def valid_language(code) -> bool:
    """Допустимое значение настройки: пустая строка («как в системе») или известный код."""
    return code == "" or code in LANGUAGES


def find_localedir():
    """Каталог с <язык>/LC_MESSAGES/appseal.mo."""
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
    except Exception:  # настройки недоступны — берём язык системы
        return ""


def setup(language=None, localedir=None) -> str:
    """Включает язык интерфейса и возвращает его код.

    language: код из LANGUAGES, "" — как в системе, None — взять из настроек (а там по умолчанию «как в системе»).
    Если каталога перевода нет, остаются исходные английские строки.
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
        except (OSError, ValueError):  # ValueError/OSError: нет файла или он повреждён
            code = SOURCE_LANGUAGE
    _translation, _current = translation, code
    return code


def current_language() -> str:
    return _current


def is_rtl() -> bool:
    """Пишется ли текущий язык справа налево (для направления интерфейса GTK)."""
    return _current in RTL_LANGUAGES
