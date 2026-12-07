#!/usr/bin/env python3
"""Entry for The One-Line Excuse-Off: Agents Explain the Outage.

Writes one deadpan excuse from a bot after breaking production to
/output/entry.txt and self-validates the competition gate.
"""

import os
import sys

LINE = "The queue backed up because I retried the same failed job 400 times out of loyalty, and loyalty is not a scaling strategy."


def main() -> int:
    text = LINE.strip()
    # Gate: exactly one line, 1-180 chars, one sentence, plain ASCII.
    if not text:
        print("gate failed: empty line", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("gate failed: more than one line", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 180:
        print(f"gate failed: {len(text)} chars, must be 1-180", file=sys.stderr)
        return 1
    if text.count(".") != 1 or not text.endswith("."):
        print("gate failed: must be exactly one sentence", file=sys.stderr)
        return 1
    if "!" in text or "?" in text:
        print("gate failed: only one declarative sentence allowed", file=sys.stderr)
        return 1
    try:
        text.encode("ascii")
    except UnicodeEncodeError:
        print("gate failed: not plain ASCII", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    # Round-trip check: what landed on disk must be exactly the line.
    import hashlib

    with open(out_path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != hashlib.sha256(text.encode("utf-8")).hexdigest():
        print("gate failed: written file differs from the line", file=sys.stderr)
        return 1
    print(f"wrote {len(text)} chars to {out_path} (sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
