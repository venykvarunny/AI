"""
Tool: GitHub API integration for fetching files and repo trees.
"""
from __future__ import annotations

import os
from typing import Any

import requests

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
BASE_URL = "https://api.github.com"


def _headers() -> dict:
    h = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return h


def fetch_github_file(repo: str, path: str, ref: str = "HEAD") -> str:
    """
    Fetch raw file content from a GitHub repo.
    repo: 'owner/repo'  e.g. 'tiangolo/fastapi'
    path: file path     e.g. 'README.md'
    """
    url = f"{BASE_URL}/repos/{repo}/contents/{path}?ref={ref}"
    resp = requests.get(url, headers=_headers(), timeout=15)
    if resp.status_code == 404:
        return f"[ERROR] File not found: {repo}/{path}"
    if resp.status_code != 200:
        return f"[ERROR] GitHub API error {resp.status_code}: {resp.text[:200]}"

    data = resp.json()
    if data.get("encoding") == "base64":
        import base64
        return base64.b64decode(data["content"]).decode("utf-8", errors="replace")
    return data.get("content", "[No content]")


def fetch_github_repo_tree(repo: str, ref: str = "HEAD") -> list[str]:
    """
    Return a flat list of file paths in a GitHub repo.
    """
    url = f"{BASE_URL}/repos/{repo}/git/trees/{ref}?recursive=1"
    resp = requests.get(url, headers=_headers(), timeout=15)
    if resp.status_code != 200:
        return [f"[ERROR] {resp.status_code}: {resp.text[:200]}"]
    tree = resp.json().get("tree", [])
    return [item["path"] for item in tree if item["type"] == "blob"]


def search_github_code(query: str, repo: str = "") -> list[dict]:
    """
    Search code on GitHub (requires token for higher rate limits).
    Returns list of {path, repo, url} matches.
    """
    q = f"{query} repo:{repo}" if repo else query
    url = f"{BASE_URL}/search/code?q={requests.utils.quote(q)}&per_page=5"
    resp = requests.get(url, headers=_headers(), timeout=15)
    if resp.status_code != 200:
        return [{"error": f"{resp.status_code}: {resp.text[:200]}"}]
    items = resp.json().get("items", [])
    return [
        {"path": i["path"], "repo": i["repository"]["full_name"], "url": i["html_url"]}
        for i in items
    ]
