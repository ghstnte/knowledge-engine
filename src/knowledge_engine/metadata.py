"""Fetch a web page and read its title and description.

A failed fetch never raises. It returns empty metadata, so the caller
can still save the note with the original text and URL.
"""

from dataclasses import dataclass
from html.parser import HTMLParser

import httpx

TIMEOUT_SECONDS = 5
MAX_BYTES = 100_000
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


@dataclass(frozen=True)
class PageMetadata:
    """What we learned about a page. None means we did not find it."""

    title: str | None = None
    description: str | None = None


class MetadataParser(HTMLParser):
    """Collect og:title, og:description, and the <title> text.

    HTMLParser turns entities such as &amp; into plain characters.
    """

    def __init__(self):
        super().__init__()
        self.og_title = None
        self.og_description = None
        self.title_text = ""
        self.inside_title = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.inside_title = True
        if tag == "meta":
            values = dict(attrs)
            if values.get("property") == "og:title":
                self.og_title = values.get("content")
            if values.get("property") == "og:description":
                self.og_description = values.get("content")

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):
        if self.inside_title:
            self.title_text += data


def tidy(text):
    """Squeeze runs of spaces and newlines. Return None for empty text."""
    if text is None:
        return None
    text = " ".join(text.split())
    if text == "":
        return None
    return text


def read_capped_body(response):
    """Read at most MAX_BYTES of the body, then stop downloading."""
    body = b""
    for chunk in response.iter_bytes():
        body += chunk
        if len(body) >= MAX_BYTES:
            break
    return body[:MAX_BYTES]


def parse_metadata(html):
    """Pick the title and description out of an HTML string."""
    parser = MetadataParser()
    parser.feed(html)
    title = tidy(parser.og_title) or tidy(parser.title_text)
    return PageMetadata(title=title, description=tidy(parser.og_description))


def fetch_metadata(url, transport=None):
    """Download url and return its PageMetadata, or empty metadata on failure.

    Tests pass a fake transport. Real callers leave it as None.
    """
    client = httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT_SECONDS,
        follow_redirects=True,
        transport=transport,
    )
    try:
        with client, client.stream("GET", url) as response:
            if response.status_code != 200:
                return PageMetadata()
            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type:
                return PageMetadata()
            body = read_capped_body(response)
    except (httpx.HTTPError, httpx.InvalidURL):
        return PageMetadata()
    html = body.decode("utf-8", errors="replace")
    return parse_metadata(html)
