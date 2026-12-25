"""arXiv links become a paper title and abstract. httpx is always mocked."""

import httpx
import pytest

from knowledge_engine.arxiv import (
    MAX_BYTES,
    ArxivPaper,
    abstract_url,
    download,
    fetch_paper,
)

ABS_URL = "https://arxiv.org/abs/2301.12345"

# A tiny synthetic abstract page with the meta tags arXiv uses.
META_PAGE = """
<html><head>
<meta name="citation_title" content="Title:  A Fake   Paper">
<meta name="citation_abstract" content="Abstract: We study
  fake things.">
</head><body></body></html>
"""

# No meta tags, so the abstract comes from the blockquote.
BLOCKQUOTE_PAGE = """
<html><head><meta property="og:title" content="Another Fake Paper"></head>
<body><blockquote class="abstract mathjax">
<span class="descriptor">Abstract:</span> Old style   text.
</blockquote></body></html>
"""


def fake_transport(status, html):
    """Return an httpx transport that answers every request with html."""

    def handler(request):
        return httpx.Response(status, text=html)

    return httpx.MockTransport(handler)


@pytest.mark.parametrize(
    "url, expected",
    [
        ("https://arxiv.org/abs/2301.12345", ABS_URL),
        ("https://arxiv.org/pdf/2301.12345", ABS_URL),
        ("https://arxiv.org/pdf/2301.12345.pdf", ABS_URL),
        ("https://arxiv.org/abs/2301.12345v2", ABS_URL),
        ("https://arxiv.org/pdf/2301.12345v3.pdf", ABS_URL),
        ("https://www.arxiv.org/abs/2301.12345", ABS_URL),
        ("http://arxiv.org/abs/hep-th/9901001", "https://arxiv.org/abs/hep-th/9901001"),
        ("https://example.com/abs/2301.12345", None),
        ("https://arxiv.org/list/cs.AI/recent", None),
    ],
)
def test_abstract_url(url, expected):
    assert abstract_url(url) == expected


def test_fetch_paper_reads_meta_tags():
    paper = fetch_paper(
        "https://arxiv.org/pdf/2301.12345v2.pdf", fake_transport(200, META_PAGE)
    )
    assert paper == ArxivPaper(
        title="A Fake Paper",
        abstract="We study fake things.",
        abstract_url=ABS_URL,
    )


def test_fetch_paper_falls_back_to_blockquote():
    paper = fetch_paper(ABS_URL, fake_transport(200, BLOCKQUOTE_PAGE))
    assert paper.title == "Another Fake Paper"
    assert paper.abstract == "Old style text."


def test_non_arxiv_url_returns_none_without_fetching():
    def handler(request):
        raise AssertionError("no request should be sent")

    paper = fetch_paper("https://example.com/post", httpx.MockTransport(handler))
    assert paper is None


def test_server_error_returns_none():
    assert fetch_paper(ABS_URL, fake_transport(500, "oops")) is None


def test_network_error_returns_none():
    def handler(request):
        raise httpx.ConnectError("no network in tests")

    assert fetch_paper(ABS_URL, httpx.MockTransport(handler)) is None


def test_page_without_title_returns_none():
    assert fetch_paper(ABS_URL, fake_transport(200, "<p>empty</p>")) is None


def test_download_stops_at_max_bytes():
    html = download(ABS_URL, fake_transport(200, "x" * (MAX_BYTES * 3)))
    assert len(html) == MAX_BYTES
