"""Portable language preference and offline message catalogs. No Qt imports."""
from functools import lru_cache
import json
import os
from pathlib import Path
import tempfile

NAMES = {"ru": "Русский", "en": "English", "fr": "Français", "pt-BR": "Português",
         "es": "Español", "de": "Deutsch", "ar": "العربية", "zh": "中文"}
BASE = Path(__file__).resolve().parent
_current = "ru"


def normalize(code):
    value = str(code).lower().replace("_", "-").split("-")[0]
    return "pt-BR" if value == "pt" else value


def preference():
    return Path(os.environ.get("STUDIO_LANGUAGE_FILE", BASE.parents[1] / "_e" / "language.txt"))


def preferred(default="ru"):
    try:
        code = normalize(preference().read_text(encoding="utf-8").strip())
        return code if code in NAMES else default
    except (OSError, UnicodeError):
        return default


def use_language(code, persist=False):
    global _current
    code = normalize(code)
    if code not in NAMES:
        return False
    _current = code
    if persist:
        path = preference()
        temp = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", dir=str(path.parent), delete=False) as file:
                temp = Path(file.name)
                file.write(code)
            temp.replace(path)
        except OSError:
            if temp and temp.exists():
                try:
                    temp.unlink()
                except OSError:
                    pass
            return False
    return True


@lru_cache(maxsize=8)
def catalog(language):
    if language == "ru" or language not in NAMES:
        return {}
    try:
        return json.loads((BASE / "translations" / (language + ".json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def tr(source, language=None):
    language = language or _current
    if not source or language == "ru":
        return source
    key = source.strip()
    if not key:
        return source
    value = catalog(language).get(key) or catalog("en").get(key)
    if not value:
        return source
    return source[:len(source)-len(source.lstrip())] + value + source[len(source.rstrip()):]


def register_fonts(database):
    # In Qt's software platform plugin native fallback fonts may not be enumerated.
    for name in ("arial.ttf", "msyh.ttc"):
        path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / name
        if path.is_file():
            database.addApplicationFont(str(path))
