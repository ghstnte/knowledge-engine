"""Turn an arXiv link into the paper's title and abstract.

Every failure returns None, so a caller can fall back to the
generic page-metadata path.
"""

import re
from dataclasses import dataclass
from html.parser import HTMLParser

import httpx

# arxiv.org/abs/<id> or arxiv.org/pdf/<id>, with an optional "www.",
# an optional version such as "v2", and an optional ".pdf" ending.
# A new-style id looks like 2301.12345. An old-style id looks like
# hep-th/9901001 or math.GT/0309136.
ARXIV_URL = re.compile(
    r"https?://(www\.)?arxiv\.org/(abs|pdf)/"
    r"(?P<id>\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?/\d{7})"
    r"(v\d+)?(\.pdf)?/?"
)
TIMEOUT_SECONDS = 10
MAX_BYTES = 100_000
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Firefox/128.0"}


@dataclass(frozen=True)
class ArxivPaper:
    title: str
    abstract: str
    abstract_url: str


def abstract_url(url):
    """Return https://arxiv.org/abs/<id> for an arXiv link, or None."""
    match = ARXIV_URL.fullmatch(url.strip())
    if match is None:
        return None
    return "https://arxiv.org/abs/" + match.group("id")


class PaperPageParser(HTMLParser):
    """Collect the meta tags and the text inside <blockquote class="abstract">."""

    def __init__(self):
        super().__init__()
        self.meta = {}
        self.in_abstract = False
        self.blockquote_text = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key and key not in self.meta:
                self.meta[key] = attrs.get("content") or ""
        classes = (attrs.get("class") or "").split()
        if tag == "blockquote" and "abstract" in classes:
            self.in_abstract = True

    def handle_endtag(self, tag):
        if tag == "blockquote":
            self.in_abstract = False

    def handle_data(self, data):
        if self.in_abstract:
            self.blockquote_text += data


def clean(text, label):
    """Squeeze runs of whitespace and drop a leading label like "Title:"."""
    text = " ".join(text.split())
    return text.removeprefix(label).strip()


def parse_paper(html, url):
    """Return an ArxivPaper from the abstract page html, or None."""
    parser = PaperPageParser()
    parser.feed(html)
    meta = parser.meta
    title = meta.get("citation_title") or meta.get("og:title") or ""
    abstract = (
        meta.get("citation_abstract")
        or meta.get("og:description")
        or parser.blockquote_text
    )
    title = clean(title, "Title:")
    abstract = clean(abstract, "Abstract:")
    if not title or not abstract:
        return None
    return ArxivPaper(title=title, abstract=abstract, abstract_url=url)


def download(url, transport):
    """Return at most MAX_BYTES of the page at url, as text."""
    body = b""
    client = httpx.Client(
        transport=transport,
        headers=HEADERS,
        timeout=TIMEOUT_SECONDS,
        follow_redirects=True,
    )
    # Stream the body so a huge page stops at MAX_BYTES.
    with client, client.stream("GET", url) as response:
        response.raise_for_status()
        for chunk in response.iter_bytes():
            body += chunk
            if len(body) >= MAX_BYTES:
                break
    return body[:MAX_BYTES].decode("utf-8", errors="replace")


def fetch_paper(url, transport=None):
    """Fetch the abstract page for an arXiv link and return an ArxivPaper.

    Returns None when url is not arXiv, or the fetch or parse fails.
    Tests pass a fake transport so no real request is sent.
    """
    page_url = abstract_url(url)
    if page_url is None:
        return None
    try:
        html = download(page_url, transport)
    except httpx.HTTPError:
        return None
    return parse_paper(html, page_url)
