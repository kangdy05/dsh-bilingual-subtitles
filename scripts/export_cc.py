#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split a bilingual ASS subtitle into clean, non-overlapping CC tracks (.srt / .bcc).

Extracts:
  - upper track: Simplified Chinese (text before '\\N{override}')
  - lower track: Original language (text after '\\N{override}')

Overlays (Note / Title styles) are merged as a second line onto overlapping
upper-track dialogue cues so single-track CC players (Bilibili, YouTube, etc.)
never drop overlapping notes or violate non-overlap constraints.

Usage:
    python scripts/export_cc.py "final.bilingual.ass" -o "./cc_out" --orig-lang en
    python scripts/export_cc.py "final.bilingual.ass" -o "./cc_out" --orig-lang ja --bcc
"""
import argparse
import json
import re
from pathlib import Path

_ASS_TIME = re.compile(r"(\d+):(\d{2}):(\d{2})[.,](\d{1,3})")
_OVERRIDE = re.compile(r"\{[^}]*\}")
_CJK = re.compile(r"[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]")
OVERLAY_STYLES = {"Note", "Title"}
_MIN_GAP = 0.3


def _secs(h: str, m: str, s: str, frac: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(frac.ljust(3, "0")[:3]) / 1000.0


def _fmt_srt_time(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _clean(text: str) -> str:
    lines = [ln.strip() for ln in _OVERRIDE.sub("", text).replace("\\n", "\\N").split("\\N")]
    lines = [ln for ln in lines if ln]
    joiner = "" if lines and _CJK.search(lines[0]) else " "
    return joiner.join(lines).strip()


def _pick(text: str, part: str) -> str:
    if part == "all":
        return _clean(text)
    head, sep, tail = text.partition("\\N{")
    if not sep:
        return _clean(text) if part == "upper" else ""
    return _clean(head) if part == "upper" else _clean("{" + tail)


def _merge_overlays(cues: list[dict]) -> list[dict]:
    talk = sorted((c for c in cues if not c.get("overlay")), key=lambda c: c["from"])
    extra = []
    for note in sorted((c for c in cues if c.get("overlay")), key=lambda c: c["from"]):
        cursor = note["from"]
        for t in talk:
            if t["to"] <= note["from"] or t["from"] >= note["to"]:
                continue
            t["content"] += "\n" + note["content"]
            if t["from"] - cursor >= _MIN_GAP:
                extra.append({"from": cursor, "to": t["from"], "content": note["content"]})
            cursor = max(cursor, t["to"])
        if note["to"] - cursor >= _MIN_GAP:
            extra.append({"from": cursor, "to": note["to"], "content": note["content"]})
    return talk + extra


def parse_ass_track(raw: str, part: str) -> list[dict]:
    cues, fmt, in_events = [], None, False
    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("["):
            in_events = s.lower() == "[events]"
            continue
        if not in_events:
            continue
        if s.startswith("Format:"):
            fmt = [f.strip().lower() for f in s[7:].split(",")]
        elif s.startswith("Dialogue:") and fmt:
            vals = s[9:].lstrip().split(",", len(fmt) - 1)
            row = dict(zip(fmt, vals))
            a = _ASS_TIME.match(row.get("start", "").strip())
            b = _ASS_TIME.match(row.get("end", "").strip())
            text = _pick(row.get("text", ""), part)
            if a and b and text:
                cues.append({
                    "from": _secs(*a.groups()),
                    "to": _secs(*b.groups()),
                    "content": text,
                    "overlay": row.get("style", "").strip() in OVERLAY_STYLES,
                })
    return _merge_overlays(cues)


def normalize_track(cues: list[dict]) -> tuple[list[dict], int]:
    """Sort by start time and resolve overlaps so CC tracks are strictly monotonic."""
    cues = sorted(cues, key=lambda c: (c["from"], c["to"]))
    out: list[dict] = []
    clipped = 0
    for c in cues:
        item = {"from": round(c["from"], 2), "to": round(c["to"], 2), "content": c["content"]}
        if item["to"] <= item["from"]:
            continue
        if out and item["from"] < out[-1]["to"]:
            if item["from"] - out[-1]["from"] < 0.05:
                out[-1]["content"] += "\n" + item["content"]
                out[-1]["to"] = max(out[-1]["to"], item["to"])
                clipped += 1
                continue
            out[-1]["to"] = item["from"]
            clipped += 1
        out.append(item)
    return out, clipped


def write_srt(cues: list[dict], path: Path) -> None:
    blocks = []
    for idx, c in enumerate(cues, 1):
        blocks.append(f"{idx}\n{_fmt_srt_time(c['from'])} --> {_fmt_srt_time(c['to'])}\n{c['content']}")
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def write_bcc(cues: list[dict], path: Path) -> None:
    body = [
        {"from": c["from"], "to": c["to"], "location": 2, "content": c["content"]}
        for c in cues
    ]
    payload = {
        "font_size": 0.4,
        "font_color": "#FFFFFF",
        "background_alpha": 0.5,
        "background_color": "#9C27B0",
        "Stroke": "none",
        "body": body,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def export_tracks(ass_path: Path, out_dir: Path, orig_lang: str = "orig", emit_bcc: bool = False) -> dict:
    raw = ass_path.read_text(encoding="utf-8-sig")
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = ass_path.stem
    if stem.endswith(".bilingual"):
        stem = stem[: -len(".bilingual")]

    zh_cues, zh_fixed = normalize_track(parse_ass_track(raw, "upper"))
    orig_cues, orig_fixed = normalize_track(parse_ass_track(raw, "lower"))

    zh_srt = out_dir / f"{stem}.zh.srt"
    orig_srt = out_dir / f"{stem}.{orig_lang}.srt"
    write_srt(zh_cues, zh_srt)
    write_srt(orig_cues, orig_srt)

    result = {
        "zh": {"cues": len(zh_cues), "overlaps_fixed": zh_fixed, "srt": str(zh_srt)},
        orig_lang: {"cues": len(orig_cues), "overlaps_fixed": orig_fixed, "srt": str(orig_srt)},
    }
    if emit_bcc:
        zh_bcc = out_dir / f"{stem}.zh.bcc"
        orig_bcc = out_dir / f"{stem}.{orig_lang}.bcc"
        write_bcc(zh_cues, zh_bcc)
        write_bcc(orig_cues, orig_bcc)
        result["zh"]["bcc"] = str(zh_bcc)
        result[orig_lang]["bcc"] = str(orig_bcc)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Export non-overlapping zh/orig CC subtitle tracks from bilingual ASS")
    parser.add_argument("ass", help="Input bilingual ASS file")
    parser.add_argument("-o", "--out-dir", default=".", help="Output directory")
    parser.add_argument("--orig-lang", default="en", help="Original language code for filename (e.g. en, ja, de)")
    parser.add_argument("--bcc", action="store_true", help="Also emit Bilibili .bcc JSON files")
    args = parser.parse_args()

    res = export_tracks(Path(args.ass), Path(args.out_dir), orig_lang=args.orig_lang, emit_bcc=args.bcc)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
