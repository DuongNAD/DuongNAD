#!/usr/bin/env python3
"""Fetch the latest release tag of each project card that shows one into assets/releases.json.

generate_banner.py puts the tag in place of the "{release}" chip, so a new release shows on the
card after the next daily refresh. The REST endpoint works without a token for public
repositories; GITHUB_TOKEN raises the rate limit when set. A repository whose call fails keeps
its previous tag, and the file is not rewritten when nothing changed.

    python scripts/fetch-releases.py
"""
import json
import os
import urllib.request
from pathlib import Path

USER = "DuongNAD"
REPOS = ("OxideSwarm",)
DEST = Path(__file__).resolve().parent.parent / "assets" / "releases.json"


def latest_tag(payload: dict) -> str:
    tag = payload.get("tag_name")
    if not isinstance(tag, str) or not tag.strip():
        raise ValueError(f"no tag_name in release payload: {payload.get('message') or payload}")
    return tag.strip()


def fetch(repo: str) -> dict:
    request = urllib.request.Request(
        f"https://api.github.com/repos/{USER}/{repo}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": f"{USER}-profile-readme"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> None:
    old = json.loads(DEST.read_text(encoding="utf-8")) if DEST.is_file() else {}
    new = dict(old)
    for repo in REPOS:
        try:
            new[repo] = latest_tag(fetch(repo))
        except Exception as error:  # keep the previous tag; the card stays as it was
            print(f"{repo}: kept {old.get(repo)!r} ({error})")
    if new != old:
        DEST.write_text(json.dumps(new, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(new, sort_keys=True))


if __name__ == "__main__":
    main()
