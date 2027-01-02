"""Render policy templates while keeping configuration values inert."""

import logging
import re
from pathlib import Path
from urllib.parse import quote, urlsplit

from jinja2 import FileSystemLoader, StrictUndefined, TemplateError
from jinja2.sandbox import SandboxedEnvironment
from markdown_it import MarkdownIt
from markupsafe import Markup

from quiz_engine.config import PrivacySettings

logger = logging.getLogger(__name__)


class _SafeMarkdown(str):
    """Markdown constructed by the renderer, never supplied by configuration."""


def _literal(value: object) -> object:
    # Numeric entities preserve the visible characters without allowing Markdown
    # or HTML metacharacters in a configuration value to create markup.
    if isinstance(value, _SafeMarkdown):
        return value
    if isinstance(value, str):
        return "".join(f"&#{ord(character)};" for character in value)
    return value


def _external_link(value: str) -> _SafeMarkdown:
    label = _literal(value)
    try:
        parsed = urlsplit(value)
        valid = (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and not any(character.isspace() for character in value)
        )
    except ValueError:
        valid = False
    if not valid:
        return _SafeMarkdown(str(label))
    destination = quote(value, safe=":/?&=#%+;@-._~")
    return _SafeMarkdown(f"[{label}]({destination})")


def _email_link(value: str) -> _SafeMarkdown:
    label = _literal(value)
    if not re.fullmatch(r"[^\s@<>\"']+@[^\s@<>\"']+", value):
        return _SafeMarkdown(str(label))
    return _SafeMarkdown(f"[{label}](mailto:{quote(value, safe='@._+-')})")


def render_policy(settings: PrivacySettings, locale: str) -> tuple[Markup, bool]:
    directory = Path(settings.directory)
    language = "en" if locale == "en" else "fr"
    filename = "policy.en.md" if language == "en" else "policy.md"
    fallback = language == "en" and not (directory / filename).is_file()
    if fallback:
        filename = "policy.md"
    environment = SandboxedEnvironment(
        loader=FileSystemLoader(directory),
        autoescape=False,
        auto_reload=True,
        undefined=StrictUndefined,
        finalize=_literal,
    )
    environment.filters["external_link"] = _external_link
    environment.filters["email_link"] = _email_link
    values = {
        key: value
        if value != ""
        else ("[TO COMPLETE]" if language == "en" else "[À RENSEIGNER]")
        for key, value in settings.values.items()
    }
    values.update(
        standalone_mode=settings.standalone_mode,
        backup_enabled=settings.backup_enabled,
        email_provider_enabled=settings.email_provider_enabled,
    )
    try:
        markdown = environment.get_template(filename).render(values)
        html = (
            MarkdownIt("commonmark", {"html": False}).enable("table").render(markdown)
        )
    except (OSError, TemplateError, ValueError):
        logger.exception("Unable to render privacy policy")
        raise
    return Markup(html), fallback
