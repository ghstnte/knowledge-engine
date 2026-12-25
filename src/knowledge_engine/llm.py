"""Ask Groq for a note's title, summary, and tags, or fall back.

This module never logs the prompt or the API key.
"""

import json
import os
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"
TIMEOUT_SECONDS = 30
INSTRUCTIONS = (
    "You file notes. Reply with only a JSON object with three keys: "
    '"title" (a short title), "summary" (2 to 4 sentences), '
    'and "tags" (a list of 3 to 6 short lowercase strings).'
)


@dataclass(frozen=True)
class NoteSummary:
    """What Groq wrote, or a fallback when used_fallback is True."""

    title: str
    summary: str
    tags: list[str]
    used_fallback: bool


def build_prompt(text, url, page_title, page_description):
    """Put the note text and any page details into one message."""
    lines = [f"Text: {text}"]
    if url:
        lines.append(f"URL: {url}")
    if page_title:
        lines.append(f"Page title: {page_title}")
    if page_description:
        lines.append(f"Page description: {page_description}")
    return "\n".join(lines)


def fallback_title(text, url, page_title):
    """Pick a simple title without Groq."""
    if page_title and page_title.strip():
        return page_title.strip()
    for line in text.splitlines():
        if line.strip():
            return line.strip()[:80]
    host = urlparse(url).hostname if url else None
    if host:
        return host
    return "Untitled note"


def ask_groq(prompt, api_key, model):
    """Send one chat request. Return the reply text, or None on failure."""
    try:
        response = httpx.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": INSTRUCTIONS},
                    {"role": "user", "content": prompt},
                ],
                "response_format": {"type": "json_object"},
            },
            timeout=TIMEOUT_SECONDS,
        )
    except httpx.HTTPError:
        return None
    if response.status_code != 200:
        return None
    try:
        return response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        return None


def strip_code_fence(content):
    """Remove a ``` line at the start and the end, if there is one."""
    lines = content.strip().splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines)


def parse_summary(content):
    """Turn the reply text into a NoteSummary, or None if it is not usable."""
    try:
        data = json.loads(strip_code_fence(content))
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    title = data.get("title")
    summary = data.get("summary")
    tags = data.get("tags")
    if not isinstance(title, str) or not title.strip():
        return None
    if not isinstance(summary, str) or not summary.strip():
        return None
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        return None
    return NoteSummary(title.strip(), summary.strip(), tags, used_fallback=False)


def summarize(
    text, url=None, page_title=None, page_description=None, model=DEFAULT_MODEL
):
    """Return a title, summary, and tags. Fall back if Groq cannot help."""
    fallback = NoteSummary(
        title=fallback_title(text, url, page_title),
        summary="",
        tags=[],
        used_fallback=True,
    )
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return fallback
    prompt = build_prompt(text, url, page_title, page_description)
    content = ask_groq(prompt, api_key, model)
    if not isinstance(content, str):
        return fallback
    result = parse_summary(content)
    if result is None:
        return fallback
    return result
