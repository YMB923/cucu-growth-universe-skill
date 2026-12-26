#!/usr/bin/env python3
"""Build the bundled public-work index from a local research snapshot.

The snapshot/media/transcripts are intentionally NOT redistributed. This script
only turns the collected public metadata and transcript availability into a
portable TSV for provenance checks.

Example:
    python scripts/build_source_index.py --corpus D:\\cucu_growth_work \
        --output references/source-index.tsv

Requires Python 3.9+, standard library only. Run with --help for options.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

DEEP_READ_IDS = {
    "7399676411855867173",  # C012
    "7419321847939861795",  # C040
    "7439316134958107931",  # C064
    "7441888929193741605",  # C069
    "7446022616684563763",  # C074
    "7453079321847205147",  # C080
    "7496805974242807067",  # C111
    "7499002896412544266",  # C113
    "7507956566936177956",  # C117
    "7509444298778774838",  # C118
    "7527270004996721979",  # C135
    "7528357850096536892",  # C139
    "7530969404868513083",  # C141
    "7620760055197042673",  # C195
    "7629278599325922789",  # C199
    "7645927158916909477",  # C209
    "7650065568292337274",  # C211
    "7655208021156913030",  # C216
    "7660420687614243515",  # C220
    "7670825452051359419",  # C226
}

HEADER = [
    "code", "date", "direct_video_id", "duration_s", "public_digg",
    "public_comment", "public_share", "public_collect", "title",
    "evidence_status", "url",
]


def build(corpus: Path, output: Path) -> int:
    """Write the TSV and return the number of rows (excluding the header)."""
    metadata_path = corpus / "meta" / "all_items.json"
    if not metadata_path.is_file():
        raise FileNotFoundError(f"metadata not found: {metadata_path}")
    items = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
    account = "cucu"
    if items:
        accounts = {str(x.get("account", "")) for x in items}
        if len(accounts) != 1:
            raise ValueError("expected one account in snapshot, got: " + repr(accounts))
        account = next(iter(accounts))
    items = sorted(items, key=lambda x: (x["date"], x["id"]))
    ids = [str(x["id"]) for x in items]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate video ids in metadata")
    if not DEEP_READ_IDS.issubset(set(ids)):
        raise ValueError("missing deep-read ids: " + repr(sorted(DEEP_READ_IDS - set(ids))))

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        for i, x in enumerate(items, 1):
            code = f"C{i:03}"
            transcript = corpus / "transcripts" / str(x["account"]) / f"{x['id']}.json"
            if str(x["id"]) in DEEP_READ_IDS:
                status = "deep-read: transcript analyzed + context checked"
            elif transcript.is_file():
                status = "transcript-only: ASR available, not systematically coded"
            else:
                status = "metadata-only: title/description + public counters"
            title = " ".join(str(x.get("title") or "").split())
            caption = " ".join(str(x.get("captions") or x.get("desc") or "").split())
            label = title or (f"[无独立标题；原描述：{caption}]" if caption else "[无标题/描述]")
            writer.writerow([
                code, x["date"], str(x["id"]), f"{float(x['duration_s']):.1f}",
                x.get("digg", 0), x.get("comment", 0), x.get("share", 0),
                x.get("collect", 0), label,
                status, f"https://www.douyin.com/video/{x['id']}",
            ])
    return len(items)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the portable source-index TSV from a local snapshot.")
    parser.add_argument("--corpus", required=True, help="research workspace containing meta/all_items.json")
    parser.add_argument("--output", default=str(Path(__file__).resolve().parent.parent / "references" / "source-index.tsv"))
    args = parser.parse_args()
    count = build(Path(args.corpus), Path(args.output))
    print(f"wrote {args.output} with {count} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
