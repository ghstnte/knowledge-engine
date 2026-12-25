"""Create a new file in the private vault repo on GitHub.

This module uses the GitHub Contents API. It only creates files.
It does not update or delete them yet.
"""

import base64
import os

import httpx

GITHUB_API = "https://api.github.com"


def vault_repo_from_env():
    """Split GITHUB_VAULT_REPO, such as "ada/vault", into owner and repo."""
    owner, repo = os.environ["GITHUB_VAULT_REPO"].split("/")
    return owner, repo


def create_file(path, markdown, message, owner=None, repo=None, token=None):
    """Create one markdown file in the vault and return its html_url.

    When owner and repo are not given, they come from GITHUB_VAULT_REPO.
    When token is not given, it comes from GITHUB_TOKEN.
    Raises httpx.HTTPStatusError when GitHub answers with an error.
    """
    if owner is None or repo is None:
        owner, repo = vault_repo_from_env()
    if token is None:
        token = os.environ["GITHUB_TOKEN"]

    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    # GitHub wants the file's bytes as Base64 text.
    content = base64.b64encode(markdown.encode("utf-8")).decode("ascii")
    body = {"message": message, "content": content}

    response = httpx.put(url, headers=headers, json=body)
    response.raise_for_status()
    return response.json()["content"]["html_url"]
