"""fetch_metadata reads a page title and description. No real network calls."""

import httpx

from knowledge_engine.metadata import MAX_BYTES, PageMetadata, fetch_metadata

URL = "https://example.com/post"
HTML = {"content-type": "text/html; charset=utf-8"}


def answer_with(response):
    """Build a fake transport that gives the same response to every request."""

    def handler(request):
        return response

    return httpx.MockTransport(handler)


def test_reads_og_title_and_og_description():
    page = (
        "<html><head><title>Plain title</title>"
        '<meta property="og:title" content="Tea &amp; Toast">'
        '<meta property="og:description" content="A short summary.">'
        "</head></html>"
    )
    transport = answer_with(httpx.Response(200, headers=HTML, text=page))
    result = fetch_metadata(URL, transport=transport)
    assert result == PageMetadata(title="Tea & Toast", description="A short summary.")


def test_falls_back_to_the_title_tag():
    page = "<html><head><title>  Plain &amp; simple  </title></head></html>"
    transport = answer_with(httpx.Response(200, headers=HTML, text=page))
    result = fetch_metadata(URL, transport=transport)
    assert result == PageMetadata(title="Plain & simple", description=None)


def test_sends_a_browser_like_user_agent():
    seen = []

    def handler(request):
        seen.append(request.headers["user-agent"])
        return httpx.Response(200, headers=HTML, text="<title>Hi</title>")

    fetch_metadata(URL, transport=httpx.MockTransport(handler))
    assert seen[0].startswith("Mozilla/5.0")


def test_timeout_returns_empty_metadata():
    def handler(request):
        raise httpx.ReadTimeout("too slow", request=request)

    result = fetch_metadata(URL, transport=httpx.MockTransport(handler))
    assert result == PageMetadata()


def test_non_html_response_returns_empty_metadata():
    response = httpx.Response(200, json={"title": "Not a web page"})
    result = fetch_metadata(URL, transport=answer_with(response))
    assert result == PageMetadata()


def test_non_200_status_returns_empty_metadata():
    response = httpx.Response(404, headers=HTML, text="<title>Not found</title>")
    result = fetch_metadata(URL, transport=answer_with(response))
    assert result == PageMetadata()


def test_stops_reading_after_max_bytes():
    page = "<html><head>" + " " * MAX_BYTES + "<title>Too far</title></head></html>"
    transport = answer_with(httpx.Response(200, headers=HTML, text=page))
    result = fetch_metadata(URL, transport=transport)
    assert result == PageMetadata()
