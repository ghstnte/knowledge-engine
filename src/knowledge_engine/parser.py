"""Split a Telegram message into its comment text and its first URL.

This module does not fetch the URL.
"""

import re
from dataclasses import dataclass

# "http", an optional "s", then "://", then every character up to the
# next space or line break.
URL_PATTERN = re.compile(r"https?://\S+")


@dataclass(frozen=True)
class ParsedMessage:
    """The words of a message, and the first URL in it if there is one."""

    text: str
    url: str | None


def parse_text(text):
    """Return the text without its first URL, and that URL.

    url is None when the text has no http or https URL.
    """
    match = URL_PATTERN.search(text)
    if match is None:
        return ParsedMessage(text=text.strip(), url=None)

    before = text[: match.start()].strip()
    after = text[match.end() :].strip()
    comment = f"{before} {after}".strip()
    return ParsedMessage(text=comment, url=match.group())


def parse_message(message):
    """Parse the "text" field of one Telegram message.

    A message with no text, such as a photo, counts as empty text.
    """
    text = message.get("text")
    if not isinstance(text, str):
        text = ""
    return parse_text(text)
