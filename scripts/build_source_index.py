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

# 首轮（研究快照）已有转写、但未进入 20 条定向深读的作品。
# 这是冻结的复核分层，不随后续补转录自动升级；详见 FIDELITY.md。
FROZEN_TRANSCRIPT_IDS = {
    "7417787351482518819", "7509706185986903335", "7512420046661684491", "7515370391252487482", "7516513560118807866",
    "7521295868034403643", "7538009532946582841", "7541347151659568441", "7545089217185975610", "7546518067279891772",
    "7550269634604895548", "7555074492478606650", "7555442922247277883", "7555790405351886140", "7563247250982456634",
    "7564731483018005818", "7565464760005037361", "7565825317349746789", "7566982352355385019", "7567307794900030906",
    "7567332310934133733", "7568429833664412667", "7570959832485082747", "7571406802781963945", "7573648913573796795",
    "7581399026295491897", "7581819643540606245", "7582152061702343994", "7582538155909172529", "7584395108432514341",
    "7592138089893863163", "7593796690625757626", "7594770397942780795", "7596270758537092517", "7602208959105251685",
    "7605159569040775345", "7605531281455763129", "7605924998016306427", "7609987777932973477", "7610721181403333370",
    "7611122056210329593", "7618833800386579569", "7621111609418634427", "7622975503981237937", "7627266908954268657",
    "7629702843296911801", "7631078628030024561", "7633022807953339386", "7634125960564503141", "7634473654385990331",
    "7637427344227541115", "7638137542001806265", "7643754037305765605", "7645213088325378042", "7647461573900640753",
    "7652303875135156666", "7652681620550210929", "7654505671313116859", "7654914633836889339", "7656723809597552313",
    "7656746161005953957", "7659362862964439665", "7660788530634298865", "7665250490443283057", "7666117413881048251",
    "7668527827374362865", "7670475141168779505", "7673816657262089658", "7674896861345715707", "7676419177758933425",
    "7676778645365158587", "7677602981700822117", "7678947236051612795", "7679002759089801402", "7679794755711376101",
    "7680141702333585073", "7680580045069644389", "7681176811167061937", "7685312626217792177", "7685337646205970917",
    "7687142978331265978", "7688418448716995065", "7688989093229367801", "7697682331486109297", "7699019158729706234",
    "7696809108183884913", "7700924946758775909", "7702408884510031867", "7706837136510994417", "7707980244498953210",
    "7711275944572678265", "7712919117632856187", "7714434897935647994", "7715899961301834617", "7716867606388658024",
    "7717937049366728827", "7720211574706707898", "7720603401880348793", "7721127796114134757", "7722100645176452602",
    "7722777098045517690",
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
    frozen_ids = DEEP_READ_IDS | FROZEN_TRANSCRIPT_IDS
    if len(DEEP_READ_IDS & FROZEN_TRANSCRIPT_IDS) or not frozen_ids.issubset(set(ids)):
        raise ValueError("frozen evidence-tier ids overlap or are missing from metadata")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        for i, x in enumerate(items, 1):
            code = f"C{i:03}"
            if str(x["id"]) in DEEP_READ_IDS:
                status = "deep-read: transcript analyzed + context checked"
            elif str(x["id"]) in FROZEN_TRANSCRIPT_IDS:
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
