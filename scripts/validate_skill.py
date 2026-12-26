#!/usr/bin/env python3
"""Validate the packaged skill without the private research corpus.

Checks structure, YAML-like frontmatter, internal Markdown links, cited work
codes, TSV integrity, evidence counts, and a few privacy/package hygiene rules.
This proves packaging consistency only; it cannot prove every prose claim true.
"""
from __future__ import annotations

import ast
import csv
import datetime as dt
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = [
    "SKILL.md", "README.md", "FIDELITY.md", "LICENSE",
    "references/models.md", "references/voice.md", "references/casebook.md",
    "references/tensions.md", "references/source-index.tsv",
    "references/research/00-method.md", "references/research/01-evidence-map.md",
    "references/research/02-timeline.md", "references/research/holdout.md",
    "references/research/evaluation.md", "references/research/03-corpus-reading.md",
    "examples/demo-conversation.md", "examples/video-script-demo.md",
    "scripts/build_source_index.py", "scripts/audit_quotes.py",
    "scripts/validate_skill.py",
]

EXPECTED_NAME = "cucu-growth-universe"
HEADER = [
    "code", "date", "direct_video_id", "duration_s", "public_digg",
    "public_comment", "public_share", "public_collect", "title",
    "evidence_status", "url",
]
MEDIA = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4a", ".mp3", ".wav",
         ".flac", ".ogg", ".srt", ".vtt", ".jpg", ".jpeg", ".png", ".gif", ".webp"}


def main() -> int:
    errors: list[str] = []
    checks: list[str] = []

    def need(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)
        else:
            checks.append(message)

    for rel in REQUIRED:
        need((ROOT / rel).is_file(), f"exists: {rel}")
    if errors:
        fails(errors)
        return 1

    # Frontmatter and main contract.
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    need(text.startswith("---\n"), "SKILL.md starts with frontmatter")
    fm = text.split("---", 2)
    need(len(fm) >= 3, "SKILL.md has closing frontmatter fence")
    lines = fm[1].strip().splitlines() if len(fm) >= 3 else []
    fields = dict(line.split(": ", 1) for line in lines if ": " in line)
    need(fields.get("name") == EXPECTED_NAME, "frontmatter name is cucu-growth-universe")
    desc = fields.get("description", "")
    need(0 < len(desc) <= 1024, f"description is 1..1024 chars (actual {len(desc)})")
    need(all(s in desc for s in ["醋醋", "她会怎么看", "不自动触发"]),
         "description names the creator, viewpoint trigger, and negative trigger")
    body = fm[2]
    need(body.count("## 六个核心模型") == 1, "SKILL.md has one six-model section")
    model_rows = re.findall(r"^\| ([1-6])\. .+\|$", body, flags=re.M)
    need(model_rows == [str(i) for i in range(1, 7)], "SKILL.md has model rows 1 through 6")
    for phrase in ["非本人", "非官方", "ASR", "模拟创作", "不要替", "不伪造"]:
        # Do not require exact second-person spelling; use a small synonym set below.
        pass
    need("非本人、非官方" in body, "SKILL.md carries provenance disclaimer")
    need("ASR" in body and "编辑提炼" in body, "SKILL.md separates evidence and editorial synthesis")
    need("模拟创作" in body, "SKILL.md marks first-person ghostwriting as simulation")
    need("不伪造" in body or "不冒用" in body, "SKILL.md has source/identity guardrail")
    need(len(text) < 30000, f"SKILL.md stays lightweight (<30KB; actual {len(text.encode('utf-8'))} bytes)")
    need(len(body.splitlines()) < 250, "SKILL.md stays reasonably scannable")
    need("让出处长在正文里，而且要有密度" in body and "6–10 处可点击的行内 Markdown 超链接" in body
         and "300 字以内至少 3 处" in body and "不能集中在开头和结尾" in body
         and "不要只在末尾堆一串链接或贴裸 URL" in body
         and "短答一般 3–5 处就够" in body and "别为凑数把一串链接硬塞进一句长句" in body,
         "SKILL.md requires dense, distributed inline hyperlinks anchored to main points")
    need("行内" in desc and "超链接" in desc and "通常 6–10 处" in desc and "锚文本是自然语句" in desc,
         "description advertises dense inline clickable hyperlinks anchored on natural phrases")
    need("像她视频正文那样干货密、短句口语" in desc,
         "description advertises her video-body voice: dense practical value in short spoken lines")
    need("用到已知含商业合作的经验、效果或收益说法时" in body
         and "不能只借它的说服力却隐去广告语境" in body,
         "SKILL.md requires naming sponsorship context when borrowing evidence or claims, not only when recommending a brand")
    need("references/source-index.tsv" in body and "不得猜链接或编 ID" in body,
         "SKILL.md requires source-index lookup for links instead of invented IDs")
    need("用她视频正文的口气说话，别交咨询报告。" in body
         and "默认语气：视频正文里的她，不是面试官也不是顾问。" in body
         and "不为了显得干货多而编精确数字" in body
         and "一段里没有新信息、新动作或新坑，就删掉" in body,
         "SKILL.md makes her dense, colloquial video-body voice the default for advice, not only scripts")
    voice = (ROOT / "references/voice.md").read_text(encoding="utf-8")
    need("日常回答也用“视频正文”的声音" in voice and "干货要落地，不是堆字" in voice
         and "口癖只当盐" in voice and "不编统计数据、案例和收益" in voice,
         "voice.md operationalizes dense practical value without caricature or fabricated numbers")

    # Internal Markdown links (skip web links, mail, pure anchors).
    md_files = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)
    link_count = 0
    for md in md_files:
        s = md.read_text(encoding="utf-8")
        for raw in re.findall(r"\[[^\]]+\]\(([^)]+)\)", s):
            target = raw.strip().strip("<>").split("#", 1)[0]
            if not target or re.match(r"^[a-z]+:", target, flags=re.I):
                continue
            link_count += 1
            if not (md.parent / target).exists():
                errors.append(f"broken internal link: {md.relative_to(ROOT)} -> {raw}")
    checks.append(f"internal Markdown links resolve ({link_count} checked)")

    # Source index integrity.
    with (ROOT / "references/source-index.tsv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        need(reader.fieldnames == HEADER, "source-index.tsv header matches schema")
        rows = list(reader)
    need(len(rows) == 260, f"source index has 260 rows (actual {len(rows)})")
    codes = [r["code"] for r in rows]
    need(codes == [f"C{i:03}" for i in range(1, 261)], "source codes are contiguous C001..C260")
    need(len({r["direct_video_id"] for r in rows}) == 260, "video ids are unique")
    need(all(all((r.get(k) or "").strip() for k in HEADER) for r in rows), "index has no blank fields")
    need(all(re.fullmatch(r"\d{17,20}", r["direct_video_id"]) for r in rows), "video ids look numeric")
    need(all(r["url"] == "https://www.douyin.com/video/" + r["direct_video_id"] for r in rows),
         "each source URL matches its direct video id")
    dates: list[dt.date] = []
    for r in rows:
        try:
            dates.append(dt.date.fromisoformat(r["date"]))
        except ValueError:
            errors.append(f"invalid date in {r['code']}: {r['date']}")
        for k in ["duration_s", "public_digg", "public_comment", "public_share", "public_collect"]:
            try:
                val = float(r[k])
                if val < 0 or (k == "duration_s" and val <= 0):
                    errors.append(f"invalid {k} in {r['code']}: {r[k]}")
            except ValueError:
                errors.append(f"non-numeric {k} in {r['code']}: {r[k]}")
    if dates:
        need(min(dates).isoformat() == "2024-06-19" and max(dates).isoformat() == "2026-12-24",
             "index date range is 2024-06-19..2026-12-24")
    tiers = Counter(r["evidence_status"].split(":", 1)[0] for r in rows)
    need(tiers == {"deep-read": 20, "transcript-only": 101, "metadata-only": 139},
         f"evidence tiers total and counts match report (actual {dict(tiers)})")
    deep_codes = {r["code"] for r in rows if r["evidence_status"].startswith("deep-read")}
    casebook = (ROOT / "references/casebook.md").read_text(encoding="utf-8")
    models = (ROOT / "references/models.md").read_text(encoding="utf-8")
    need(all(c in casebook for c in deep_codes), "casebook covers every deep-read work code")
    need(all(c in models for c in deep_codes), "models.md cites every deep-read work code")

    # The link contract: every Douyin video link in the deliverable must map
    # back to a real row; advice demos put the links inside natural prose.
    valid_video_ids = {r["direct_video_id"] for r in rows}
    all_video_links = 0
    for md in md_files:
        s = md.read_text(encoding="utf-8")
        ids = re.findall(r"https://www\.douyin\.com/video/(\d+)", s)
        all_video_links += len(ids)
        bad_urls = sorted(set(ids) - valid_video_ids)
        if bad_urls:
            errors.append(f"unindexed Douyin video ids in {md.relative_to(ROOT)}: {bad_urls}")
    need(all_video_links >= 25, f"real Douyin source links are demonstrated densely (actual {all_video_links})")
    demo = (ROOT / "examples/demo-conversation.md").read_text(encoding="utf-8")
    script = (ROOT / "examples/video-script-demo.md").read_text(encoding="utf-8")
    footer = "注：以上为公开作品提炼的醋醋式视角，仅为视角来源，不代表本人实时意见。"
    need(demo.count(footer) == 2, "both simulated answers close with a short provenance note")
    first, sep, second = demo.partition("## 演示二")
    inline_pattern = re.compile(r"\[[^\]]+\]\((https://www\.douyin\.com/video/\d+)\)")
    first_links = inline_pattern.findall(first)
    second_links = inline_pattern.findall(second)
    need(bool(sep) and len(first_links) >= 7 and len(second_links) >= 7,
         "each simulated advice answer embeds at least seven inline source hyperlinks in its prose")
    need(len(set(first_links)) >= 5 and len(set(second_links)) >= 5,
         "each dense demo draws on at least five distinct original works rather than repeating one URL")
    need(not re.search(r"(?m)^> [-*] \[", demo),
         "simulated advice links are inline hyperlinks, not a separate bullet list at the end")
    need("## 依据作品（供回查，不朗读）" in script
         and script.index("## 依据作品（供回查，不朗读）") < script.index("## 资料注释（供编辑审稿，不朗读）"),
         "video script keeps source links outside the spoken text")

    # All work-code citations in prose must exist. Avoid asking the index itself.
    for md in md_files:
        if md == ROOT / "references/source-index.tsv":
            continue
        s = md.read_text(encoding="utf-8")
        bad = sorted({c for c in re.findall(r"\bC\d{3}\b", s) if c not in set(codes)})
        if bad:
            errors.append(f"unknown work codes in {md.relative_to(ROOT)}: {bad}")
    checks.append("all Cnnn citations in Markdown exist in source index")

    # Package hygiene: no raw media/subtitles, bytecode, or private contact address.
    bundled = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    forbidden = [p for p in bundled if p.suffix.lower() in MEDIA or "__pycache__" in p.parts or p.suffix == ".pyc"]
    need(not forbidden, "package contains no bundled media/subtitles/bytecode")
    # Research scripts keep local research paths in usage examples only. No network
    # or credential handling is part of the install-time flow.
    for md in md_files:
        s = md.read_text(encoding="utf-8")
        if md.name != "README.md" and re.search(r"[A-Za-z]:\\Users\\", s):
            errors.append(f"machine-specific user path leaked in {md.relative_to(ROOT)}")
    checks.append("no machine-specific user path in content documents")

    # Markdown fences should close; prose tables are checked lightly.
    for md in md_files:
        s = md.read_text(encoding="utf-8")
        need(s.count("```") % 2 == 0, f"code fences balanced: {md.relative_to(ROOT)}")
        need(not re.search(r"\b(?:TODO|FIXME|TBD)\b|待补充[。.]?$", s, flags=re.M),
             f"no unfinished markers: {md.relative_to(ROOT)}")

    # Python scripts parse and expose a CLI/help entry.
    for py in sorted((ROOT / "scripts").glob("*.py")):
        try:
            ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
            checks.append(f"Python parses: {py.name}")
        except SyntaxError as exc:
            errors.append(f"Python syntax error in {py.name}: {exc}")
        src = py.read_text(encoding="utf-8")
        if py.name != "validate_skill.py":
            need("argparse" in src and "add_argument" in src, f"{py.name} exposes argparse CLI")

    for phrase in ["MIT License", "original Skill text", "does not grant rights"]:
        need(phrase in (ROOT / "LICENSE").read_text(encoding="utf-8"), f"LICENSE contains: {phrase}")

    if errors:
        fails(errors)
        return 1
    print(f"PASS: {len(checks)} checks; {len(bundled)} files; 260 index rows; 6 models; 20 deep-read codes covered.")
    print("Scope: packaging/static consistency only, not factual truth or a blind behavioral benchmark.")
    return 0


def fails(errors: list[str]) -> None:
    print(f"FAIL: {len(errors)} problem(s)", file=sys.stderr)
    for e in errors:
        print(" -", e, file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
