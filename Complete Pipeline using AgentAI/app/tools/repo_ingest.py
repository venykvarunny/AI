"""
Repo ingestion helpers.

If the user provides a GitHub repo URL in "Extra Context", we fetch a curated,
size-capped snapshot of key repo files and feed it into the agent pipeline.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.tools.github_tools import fetch_github_file, fetch_github_repo_tree


@dataclass(frozen=True)
class GitHubRepoRef:
    repo: str  # owner/name
    ref: str = "HEAD"


_GITHUB_REPO_RE = re.compile(
    r"(?i)\bhttps?://github\.com/(?P<owner>[A-Za-z0-9_.-]+)/(?P<name>[A-Za-z0-9_.-]+)"
)
_GITHUB_TREE_RE = re.compile(
    r"(?i)\bhttps?://github\.com/(?P<owner>[A-Za-z0-9_.-]+)/(?P<name>[A-Za-z0-9_.-]+)"
    r"/tree/(?P<ref>[^/\s]+)"
)


def parse_github_repo_ref(text: str) -> GitHubRepoRef | None:
    """
    Extract owner/repo and optional /tree/<ref> from a string.
    Accepts full URLs like:
      https://github.com/owner/repo
      https://github.com/owner/repo/tree/main
    """
    if not text:
        return None

    m_tree = _GITHUB_TREE_RE.search(text)
    if m_tree:
        owner = m_tree.group("owner")
        name = m_tree.group("name")
        ref = m_tree.group("ref")
        return GitHubRepoRef(repo=f"{owner}/{name}", ref=ref)

    m = _GITHUB_REPO_RE.search(text)
    if not m:
        return None

    owner = m.group("owner")
    name = m.group("name")
    return GitHubRepoRef(repo=f"{owner}/{name}", ref="HEAD")


def _priority_score(path: str) -> int:
    p = path.lower()

    if p in ("readme.md", "readme.rst", "readme.txt"):
        return 0
    if p in ("pyproject.toml", "requirements.txt", "package.json", "pom.xml", "go.mod"):
        return 1
    if p in ("dockerfile", "compose.yml", "docker-compose.yml"):
        return 2
    if p.endswith((".yml", ".yaml")) and ("github/workflows" in p or "ci" in p):
        return 3
    if p.endswith((".md", ".txt")) and ("docs/" in p or "doc/" in p):
        return 4

    # likely entry points
    if p.endswith(("main.py", "app.py", "wsgi.py", "asgi.py", "index.js", "server.js")):
        return 5
    if p.endswith(("program.cs", "startup.cs")):
        return 5

    # source files
    if any(seg in p for seg in ("/src/", "/app/", "/backend/", "/api/")):
        return 6

    # everything else (deprioritized)
    return 50


def build_repo_snapshot(
    repo: str,
    ref: str = "HEAD",
    *,
    # Keep defaults conservative to avoid exceeding model context / TPM limits.
    max_files: int = 8,
    max_chars_total: int = 25_000,
    max_chars_per_file: int = 4_000,
) -> tuple[str, list[str]]:
    """
    Returns:
      (snapshot_markdown, fetched_paths)

    Snapshot format is plain text/markdown intended to be fed to the LLM.
    """
    paths = fetch_github_repo_tree(repo, ref=ref)
    if not paths:
        return f"[ERROR] No files found for repo: {repo} ({ref})", []
    if paths and isinstance(paths[0], str) and paths[0].startswith("[ERROR]"):
        return "\n".join(paths[:3]), []

    # filter obvious junk / huge binaries
    allow_ext = (
        ".py",
        ".js",
        ".ts",
        ".tsx",
        ".cs",
        ".java",
        ".go",
        ".md",
        ".txt",
        ".toml",
        ".json",
        ".yml",
        ".yaml",
        ".ini",
    )
    deny_substrings = ("/node_modules/", "/dist/", "/build/", "/.git/", "/.venv/", "/venv/")

    candidates = []
    for p in paths:
        pl = p.lower()
        if any(d in pl for d in deny_substrings):
            continue
        if pl.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip", ".gz", ".7z")):
            continue
        if pl.endswith(allow_ext) or pl.count(".") == 0:  # includes Dockerfile etc
            candidates.append(p)

    candidates.sort(key=lambda x: (_priority_score(x), len(x)))

    # Include a short file list for repo orientation, but avoid massive dumps.
    file_list = "\n".join(candidates[:80])
    chunks: list[str] = []
    header = f"GitHub Repo Snapshot: {repo} @ {ref}\n\nTop-level file list (first 80):\n{file_list}\n"
    used = len(header)
    chunks.append(header)

    # Prefer higher priority files first; sample a small set of sources after config/docs.
    selected = candidates[: max_files * 4]  # allow skipping errors
    fetched: list[str] = []

    for path in selected:
        if len(fetched) >= max_files or used >= max_chars_total:
            break

        content = fetch_github_file(repo, path, ref=ref)
        if content.startswith("[ERROR]"):
            continue

        if len(content) > max_chars_per_file:
            content = content[:max_chars_per_file] + "\n\n[TRUNCATED]\n"

        block = f"\n---\nFILE: {path}\n---\n{content}\n"
        if used + len(block) > max_chars_total:
            break

        chunks.append(block)
        fetched.append(path)
        used += len(block)

    if not fetched:
        return f"[ERROR] Could not fetch any files from {repo} ({ref}).", []

    footer = (
        f"\n---\nFetched {len(fetched)} files (size-capped). "
        "If you need more coverage, specify key paths in the input.\n"
    )
    if used + len(footer) <= max_chars_total:
        chunks.append(footer)

    return "".join(chunks), fetched

