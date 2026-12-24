"""Validate release tutorial images and pin their public links to a commit."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TAG_PATTERN = re.compile(r"v\d+\.\d+\.\d+(?:-[A-Za-z0-9][A-Za-z0-9.-]*)?\Z")
IMAGE_PATTERN = re.compile(r"!\[([^\]\n]+)\]\((\.\./tutorials/([^/]+)/(\S+?\.png))\)")


def prepare(tag: str, repository: str, sha: str) -> str:
    if not TAG_PATTERN.fullmatch(tag):
        raise ValueError(f"Invalid release tag: {tag}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("Invalid GitHub repository")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("A full 40-character Git commit SHA is required")
    source = ROOT / "releases" / f"{tag}.md"
    notes = source.read_text(encoding="utf-8")
    matches = list(IMAGE_PATTERN.finditer(notes))
    if len(matches) < 2 or len({m.group(2) for m in matches}) < 2:
        raise ValueError("A release must have at least two distinct versioned tutorial images")
    if notes.count("![") != len(matches):
        raise ValueError("Each release image must use a relative versioned PNG link")
    for match in matches:
        if match.group(3) != tag or not re.fullmatch(r"[A-Za-z0-9_-]+\.png", match.group(4)):
            raise ValueError(f"Unexpected tutorial path: {match.group(2)}")
        image = ROOT / "tutorials" / tag / match.group(4)
        if not image.is_file() or image.stat().st_size < 24 or image.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Missing or invalid tutorial PNG: {image.name}")
    prefix = f"https://raw.githubusercontent.com/{repository}/{sha}/docs/tutorials/"
    return IMAGE_PATTERN.sub(lambda m: f"![{m.group(1)}]({prefix}{m.group(3)}/{m.group(4)})", notes)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: prepare_release_notes.py TAG OWNER/REPO COMMIT_SHA OUTPUT.md")
    result = prepare(*sys.argv[1:4])
    Path(sys.argv[4]).write_text(result, encoding="utf-8")
    print(f"Validated and prepared {result.count('![')} tutorial images")
