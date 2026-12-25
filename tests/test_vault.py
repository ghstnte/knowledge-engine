"""create_file sends one PUT to the GitHub Contents API.

httpx.put is replaced with a fake, so no test talks to GitHub.
The token and the repo name are fake.
"""

import httpx
import pytest

from knowledge_engine.vault import create_file

FAKE_TOKEN = "test-github-token"
FAKE_HTML_URL = "https://github.com/ada/vault/blob/main/inbox/hello.md"
EXPECTED_URL = "https://api.github.com/repos/ada/vault/contents/inbox/hello.md"


def fake_put(monkeypatch, status_code, answer):
    """Replace httpx.put with a recorder.

    The fake returns a response with status_code and the answer as JSON.
    It returns a list that fills with one dict for each call.
    """
    calls = []

    def record(url, headers, json):
        calls.append({"url": url, "headers": headers, "json": json})
        request = httpx.Request("PUT", url)
        return httpx.Response(status_code, json=answer, request=request)

    monkeypatch.setattr("knowledge_engine.vault.httpx.put", record)
    return calls


def test_create_file_puts_base64_markdown(monkeypatch):
    calls = fake_put(monkeypatch, 201, {"content": {"html_url": FAKE_HTML_URL}})

    html_url = create_file(
        "inbox/hello.md",
        "# Hello\n",
        "Add hello note",
        owner="ada",
        repo="vault",
        token=FAKE_TOKEN,
    )

    assert html_url == FAKE_HTML_URL
    assert len(calls) == 1
    call = calls[0]
    assert call["url"] == EXPECTED_URL
    assert call["headers"]["Authorization"] == "Bearer test-github-token"
    assert call["headers"]["Accept"] == "application/vnd.github+json"
    # "IyBIZWxsbwo=" is "# Hello\n" in Base64.
    assert call["json"] == {"message": "Add hello note", "content": "IyBIZWxsbwo="}


def test_create_file_reads_repo_and_token_from_env(monkeypatch):
    monkeypatch.setenv("GITHUB_VAULT_REPO", "ada/vault")
    monkeypatch.setenv("GITHUB_TOKEN", FAKE_TOKEN)
    calls = fake_put(monkeypatch, 201, {"content": {"html_url": FAKE_HTML_URL}})

    html_url = create_file("inbox/hello.md", "# Hello\n", "Add hello note")

    assert html_url == FAKE_HTML_URL
    call = calls[0]
    assert call["url"] == EXPECTED_URL
    assert call["headers"]["Authorization"] == "Bearer test-github-token"


def test_create_file_raises_when_github_refuses(monkeypatch):
    fake_put(monkeypatch, 422, {"message": "Invalid request."})

    with pytest.raises(httpx.HTTPStatusError):
        create_file(
            "inbox/hello.md",
            "# Hello\n",
            "Add hello note",
            owner="ada",
            repo="vault",
            token=FAKE_TOKEN,
        )
