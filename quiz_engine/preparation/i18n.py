"""Translate plugin interface text without changing game data."""

import gettext
import logging
from importlib import import_module, resources
from pathlib import Path
from struct import error as StructError

from starlette.requests import Request

logger = logging.getLogger(__name__)
LOCALES = ("fr", "en")
ENGINE_LOCALES = Path(__file__).resolve().parents[1] / "i18n" / "locales"


def request_locale(request: Request) -> str:
    selected = request.cookies.get("qe_language")
    if selected in LOCALES:
        return selected
    for item in request.headers.get("accept-language", "fr").split(","):
        language = item.split(";")[0].strip().lower().split("-")[0]
        if language in LOCALES:
            return language
    return "fr"


def plugin_text(registry, plugin_id: str, locale: str, text: str) -> str:
    plugin = registry.plugins.get(plugin_id)
    if plugin is not None:
        try:
            package = import_module(type(plugin).__module__.split(".")[0])
            root = resources.files(package)
            catalog = root.joinpath("locales", locale, "LC_MESSAGES", "messages.mo")
            with catalog.open("rb") as source:
                translated = gettext.GNUTranslations(source).gettext(text)
            if translated != text:
                return translated
        except (FileNotFoundError, ModuleNotFoundError, TypeError):
            pass
        except (OSError, EOFError, ValueError, UnicodeError, StructError):
            logger.warning("Invalid translation catalog for plugin %s", plugin_id)
    translate = gettext.translation(
        "messages", ENGINE_LOCALES, [locale], fallback=True
    ).gettext
    if text.startswith("Unknown field: ") and text.endswith("."):
        return translate("Unknown field: {field}.").format(field=text[15:-1])
    return translate(text)
