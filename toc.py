#!/usr/bin/env python3
"""md-toc-inserter: generate a table of contents for a Markdown file.

Scans headings (``#`` .. ``######``), builds a GitHub-flavoured TOC with
anchor links, and either prints it or inserts it into the file between
``<!-- TOC -->`` markers (replacing an existing TOC block on repeat runs).

Zero dependencies, Python 3.8+.

Usage:
    python toc.py README.md                 # print the TOC to stdout
    python toc.py README.md --in-place      # insert/replace TOC in the file
    python toc.py notes.md -o toc.md        # write TOC to a separate file
    python toc.py notes.md --max-depth 3    # only include H1-H3
    python toc.py notes.md --bullet "*"     # use * instead of - as bullet
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

TOC_START = "<!-- TOC -->"
TOC_END = "<!-- /TOC -->"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCED_RE = re.compile(r"^\s*(```|~~~)")
# GitHub anchor rules: lowercase, drop punctuation except - and _,
# spaces become -, collapse duplicate dashes is NOT done by GitHub.
ANCHOR_STRIP = re.compile(r"[^\w\- ]", re.UNICODE)


def slugify(text: str, seen: Counter) -> str:
    """Turn heading text into a GitHub-style anchor slug.

    Duplicate headings get ``-1``, ``-2`` ... suffixes, matching GitHub.
    """
    slug = ANCHOR_STRIP.sub("", text.strip().lower())
    slug = slug.replace(" ", "-")
    if not slug:
        slug = "section"
    n = seen[slug]
    seen[slug] += 1
    return f"{slug}-{n}" if n else slug


def extract_headings(lines, max_depth: int):
    """Yield (level, text) for headings outside fenced code blocks."""
    in_fence = False
    fence = ""
    for line in lines:
        m = FENCED_RE.match(line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence, fence = True, marker
            elif marker == fence:
                in_fence = False
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m and len(m.group(1)) <= max_depth:
            yield len(m.group(1)), m.group(2)


def build_toc(lines, max_depth: int = 6, bullet: str = "-") -> str:
    """Build the TOC text (no trailing blank line) for the given lines."""
    seen: Counter = Counter()
    out = []
    for level, text in extract_headings(lines, max_depth):
        indent = "  " * (level - 1)
        out.append(f"{indent}{bullet} [{text}](#{slugify(text, seen)})")
    return "\n".join(out)


def insert_toc(lines, toc: str):
    """Return file lines with the TOC block inserted/replaced.

    If a TOC block already exists, it is replaced in place. Otherwise the
    block is inserted after the first H1 heading (or at the top when there
    is no H1), followed by a blank line.
    """
    block = [TOC_START, toc, TOC_END, ""]
    try:
        start = lines.index(TOC_START + "\n")
        end = lines.index(TOC_END + "\n")
    except ValueError:
        start = end = None

    if start is not None and end is not None and end > start:
        return lines[:start] + [l + "\n" for l in block] + lines[end + 1:]

    for i, line in enumerate(lines):
        if HEADING_RE.match(line) and line.startswith("# "):
            return lines[: i + 1] + ["\n"] + [l + "\n" for l in block] + lines[i + 1:]
    return [l + "\n" for l in block] + ["\n"] + lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate and insert a table of contents for a Markdown file."
    )
    parser.add_argument("file", type=Path, help="Markdown file to process")
    parser.add_argument("--in-place", "-i", action="store_true",
                        help="Insert/replace the TOC inside the file")
    parser.add_argument("--output", "-o", type=Path, default=None,
                        help="Write the TOC to this file instead of stdout")
    parser.add_argument("--max-depth", type=int, default=6, choices=range(1, 7),
                        help="Deepest heading level to include (default: 6)")
    parser.add_argument("--bullet", default="-", choices=["-", "*", "+"],
                        help="Bullet character for TOC items (default: -)")
    args = parser.parse_args(argv)

    if not args.file.is_file():
        print(f"error: no such file: {args.file}", file=sys.stderr)
        return 2

    text = args.file.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    toc = build_toc(lines, args.max_depth, args.bullet)
    if not toc:
        print("error: no headings found", file=sys.stderr)
        return 1

    if args.in_place:
        args.file.write_text("".join(insert_toc(lines, toc)), encoding="utf-8")
        print(f"TOC updated in {args.file}")
    elif args.output:
        args.output.write_text(toc + "\n", encoding="utf-8")
        print(f"TOC written to {args.output}")
    else:
        print(toc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
