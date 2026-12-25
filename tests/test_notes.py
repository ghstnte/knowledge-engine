"""Build the markdown file for one inbox note.

The titles, texts, and URLs here are synthetic sample data.
"""

import re
from datetime import date

from knowledge_engine.notes import make_slug, note_markdown, note_path, yaml_string

CREATED = date(2026, 1, 15)


def frontmatter_keys(markdown):
    """Return the keys between the two --- lines, in order."""
    lines = markdown.splitlines()
    end = lines.index("---", 1)
    return [line.split(":")[0] for line in lines[1:end]]


def test_slug_is_lowercase_words_joined_by_dashes():
    assert make_slug("Hello, World! My First Note") == "hello-world-my-first-note"


def test_slug_keeps_only_the_first_six_words():
    title = "one two three four five six seven eight"
    assert make_slug(title) == "one-two-three-four-five-six"


def test_slug_falls_back_to_note_when_title_has_no_letters():
    assert make_slug("!!! ???") == "note"


def test_note_path_has_the_inbox_filename_shape():
    path = note_path("A Sample Note", CREATED)
    assert path == "00-inbox/2026-01-15-a-sample-note.md"
    assert re.fullmatch(r"00-inbox/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md", path)


def test_frontmatter_has_exactly_these_keys():
    markdown = note_markdown("A Sample Note", "Some text.", None, CREATED)
    assert markdown.startswith("---\n")
    assert frontmatter_keys(markdown) == ["type", "source", "tags", "created"]


def test_note_without_url_uses_telegram_as_source():
    markdown = note_markdown("A Sample Note", "Some text.", None, CREATED)
    assert markdown == (
        "---\n"
        'type: "inbox"\n'
        'source: "telegram"\n'
        "tags: []\n"
        "created: 2026-01-15\n"
        "---\n"
        "\n"
        "# A Sample Note\n"
        "\n"
        "Some text.\n"
    )


def test_note_with_url_uses_it_as_source_and_ends_with_it():
    url = "https://example.com/article"
    markdown = note_markdown("A Sample Note", "Read this.", url, CREATED)
    assert markdown == (
        "---\n"
        'type: "inbox"\n'
        'source: "https://example.com/article"\n'
        "tags: []\n"
        "created: 2026-01-15\n"
        "---\n"
        "\n"
        "# A Sample Note\n"
        "\n"
        "Read this.\n"
        "\n"
        "https://example.com/article\n"
    )


def test_yaml_string_wraps_text_in_double_quotes():
    assert yaml_string("inbox") == '"inbox"'


def test_yaml_string_escapes_backslashes_and_double_quotes():
    # r"..." strings keep each backslash as typed, so they are easier to read.
    assert yaml_string(r'a\b "c"') == r'"a\\b \"c\""'


def test_url_with_yaml_special_characters_is_quoted_in_source():
    url = "https://example.com/page?q=a: b #top"
    markdown = note_markdown("A Sample Note", "Read this.", url, CREATED)
    assert 'source: "https://example.com/page?q=a: b #top"\n' in markdown
