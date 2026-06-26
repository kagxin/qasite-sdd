"""Markdown rendering and sanitization utilities."""

import bleach
from markdown_it import MarkdownIt

_ALLOWED_TAGS = [
    "p", "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li", "code", "pre", "blockquote",
    "a", "strong", "em", "br", "hr", "img",
    "table", "thead", "tbody", "tr", "th", "td",
]

_ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "img": ["src", "alt", "title"],
}

_md = MarkdownIt("commonmark", {"html": True}).enable("table")


def render_markdown(text: str) -> str:
    """Parse markdown text and return sanitized HTML.

    Uses markdown-it-py for parsing and bleach for sanitization,
    allowing only safe tags and attributes.
    """
    html = _md.render(text)
    clean = bleach.clean(
        html,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        strip=True,
    )
    return clean
