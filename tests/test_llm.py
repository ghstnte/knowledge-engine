"""summarize asks Groq for a title, summary, and tags. httpx is faked."""

import json

import httpx

from knowledge_engine.llm import NoteSummary, summarize

FAKE_KEY = "test-groq-key"
GOOD_ANSWER = {
    "title": "Tide pools",
    "summary": "Tide pools hold small sea life. They fill at high tide.",
    "tags": ["ocean", "nature", "tides"],
}


def groq_reply(content, status_code=200):
    """Build a fake Groq response whose message text is content."""
    body = {"choices": [{"message": {"content": content}}]}
    return httpx.Response(status_code, json=body)


def fake_post(monkeypatch, response=None, error=None):
    """Replace httpx.post with a fake. Return the list of calls it records."""
    calls = []

    def post(url, **kwargs):
        calls.append({"url": url, **kwargs})
        if error is not None:
            raise error
        return response

    monkeypatch.setattr("knowledge_engine.llm.httpx.post", post)
    return calls


def fallback(title):
    return NoteSummary(title=title, summary="", tags=[], used_fallback=True)


def test_good_reply_returns_summary(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fake_post(monkeypatch, groq_reply(json.dumps(GOOD_ANSWER)))
    result = summarize("Notes about tide pools")
    assert result == NoteSummary(**GOOD_ANSWER, used_fallback=False)


def test_reply_inside_code_fence_is_parsed(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fenced = "```json\n" + json.dumps(GOOD_ANSWER) + "\n```"
    fake_post(monkeypatch, groq_reply(fenced))
    assert summarize("Notes about tide pools").title == "Tide pools"


def test_request_goes_to_groq_with_default_model(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    calls = fake_post(monkeypatch, groq_reply(json.dumps(GOOD_ANSWER)))
    summarize("Notes", url="https://example.com/a", page_title="A page")
    assert len(calls) == 1
    call = calls[0]
    assert call["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert call["headers"]["Authorization"] == "Bearer test-groq-key"
    assert call["json"]["model"] == "openai/gpt-oss-20b"
    assert call["json"]["response_format"] == {"type": "json_object"}
    assert "https://example.com/a" in call["json"]["messages"][1]["content"]


def test_missing_api_key_falls_back_without_a_call(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    calls = fake_post(monkeypatch)
    result = summarize("Some text", page_title="Fetched title")
    assert result == fallback("Fetched title")
    assert calls == []


def test_http_error_falls_back(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fake_post(monkeypatch, groq_reply("", status_code=500))
    assert summarize("First line\nSecond line") == fallback("First line")


def test_timeout_falls_back(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fake_post(monkeypatch, error=httpx.ReadTimeout("too slow"))
    assert summarize("\n  Hello  \n") == fallback("Hello")


def test_invalid_json_falls_back(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fake_post(monkeypatch, groq_reply("this is not json"))
    assert summarize("", url="https://example.com/x") == fallback("example.com")


def test_incomplete_json_falls_back(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    fake_post(monkeypatch, groq_reply(json.dumps({"title": "Only a title"})))
    assert summarize("") == fallback("Untitled note")
