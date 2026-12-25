"""Build the markdown file for one note in the vault's inbox.

This module only builds text. It does not write a file or call GitHub.
"""

import re

INBOX_FOLDER = "00-inbox"
MAX_SLUG_WORDS = 6


def make_slug(title):
    """Turn a title into a short slug, like "hello-world-my-first-note"."""
    # Each run of lowercase letters or digits counts as one word.
    words = re.findall(r"[a-z0-9]+", title.lower())
    if not words:
        return "note"
    return "-".join(words[:MAX_SLUG_WORDS])


def note_path(title, created):
    """Return the note's path in the vault, like 00-inbox/2026-01-15-my-note.md.

    created is a datetime.date. isoformat() writes it as YYYY-MM-DD.
    """
    return f"{INBOX_FOLDER}/{created.isoformat()}-{make_slug(title)}.md"


def note_markdown(title, text, url, created):
    """Return the whole note: frontmatter, a title heading, the text, the URL.

    url is None when the message had no link. Then the source is telegram.
    """
    if url:
        source = url
    else:
        source = "telegram"

    lines = [
        "---",
        "type: inbox",
        f"source: {source}",
        "tags: []",
        f"created: {created.isoformat()}",
        "---",
        "",
        f"# {title}",
        "",
        text,
    ]
    if url:
        lines.append("")
        lines.append(url)

    # Join the lines, and end the file with one newline.
    return "\n".join(lines) + "\n"
