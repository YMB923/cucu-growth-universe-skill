#!/usr/bin/env python3
"""Audit curly-quoted snippets in the main reference docs against ASR corpus.

This is a review aid, not a truth oracle: ASR may corrupt a real quote, and
editorial terms in quotation marks are not meant as citations. Run from the
skill directory with the private working corpus available:
  python scripts/audit_quotes.py --corpus D:\\cucu_growth_work
"""
import argparse
import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    return "".join(c for c in text if c.isalnum())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True, type=Path)
    ap.add_argument("--files", nargs="*", default=[
        "SKILL.md", "references/models.md", "references/voice.md",
        "references/casebook.md", "references/tensions.md", "examples/video-script-demo.md"])
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    transcripts = {}
    for f in (args.corpus / "transcripts" / "cucu").glob("*.json"):
        obj = json.loads(f.read_text(encoding="utf-8"))
        transcripts[norm(obj.get("title", "") + "\n" + obj.get("text", ""))] = obj["id"]
    if not transcripts:
        print("ERROR: no transcripts found under", args.corpus, file=sys.stderr)
        return 2
    rows = []
    for rel in args.files:
        p = ROOT / rel
        s = p.read_text(encoding="utf-8")
        for m in re.finditer(r"“([^”\n]{4,120})”", s):
            snippet = m.group(1).strip()
            needle = norm(snippet)
            if len(needle) < 4:
                continue
            hit = next((k for k in transcripts if needle in k), None)
            line = s[:m.start()].count("\n") + 1
            rows.append((rel, line, snippet, transcripts[hit] if hit else "", hit is not None))
    matched = [r for r in rows if r[4]]
    missed = [r for r in rows if not r[4]]
    print(f"curly-quoted snippets >=4 chars: {len(rows)}; exact normalized ASR/title match: {len(matched)}; not matched: {len(missed)}")
    if args.verbose:
        for rel, line, snip, vid, ok in rows:
            print(("OK " if ok else "?? "), f"{rel}:{line}", vid, snip)
    else:
        for rel, line, snip, vid, ok in missed:
            print("UNMATCHED", f"{rel}:{line}", snip)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
