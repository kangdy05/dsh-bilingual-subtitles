#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""字幕源（人工 VTT / 油管滚动自动 VTT / Whisper JSON）→ 待译双语 ASS 底稿。

    python make_skeleton.py video.en.vtt -o video.bilingual.ass                       # 科普（默认）
    python make_skeleton.py video.en-orig.vtt -o video.bilingual.ass                  # 滚动自动字幕（经 ytclean 清洗）
    python make_skeleton.py work/whisper.json --profile concert --media src.mkv -o skeleton.ass   # 演唱会底稿
    python make_skeleton.py work/whisper.json --profile concert --orig-tag "{\\fnNoto Sans CJK JP\\fs36}" -o live.ass

演唱会 + Whisper JSON：按 Whisper 分段（≈ 一句歌词）出条，只拆超长句（>7 秒或 >14 词，不留 <3 词的碎片），
合并重叠窗口重复，折叠 ASR 循环（G-G-G…），把套话/循环标在 Name 字段（?suspect / ?loop）交译者裁决。
--media 读画幅：宽银幕（>2:1）自动用 1920×(1920·h/w) 的 PlayRes 并按 0.86 缩字号，避免字形横向拉伸。
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytclean  # noqa: E402

PLACEHOLDER = "〔待译〕"

STYLE_TEMPLATES = {
    "sci": {
        "styles": (
            "Style: Talk,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1\n"
            "Style: Note,Microsoft YaHei,34,&H00A8E6FF,&H00A8E6FF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,2,1,8,120,120,40,1"
        ),
        "default_style": "Talk",
        "orig_tag": r"{\fnArial\fs34}",
    },
    "concert": {
        "styles": (
            "Style: Song,Microsoft YaHei,44,&H00C8F0FF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1\n"
            "Style: Talk,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1\n"
            "Style: Note,Microsoft YaHei,34,&H00A8E6FF,&H00A8E6FF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,2,1,8,120,120,40,1"
        ),
        "default_style": "Song",
        "orig_tag": r"{\fs36}",
    },
}

HEAD = """[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: {px}
PlayResY: {py}
WrapStyle: {wrap_style}
YCbCr Matrix: TV.709
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

# --- concert: Whisper segments → lyric-line cues ---

SUSPECT = re.compile(r"untertitel|amara\.org|\bzdf\b|vielen dank f[üu]rs zuschauen|abonnier|ご視聴|字幕|"
                     r"subtitles by|thanks for watching|субтитры|dziękuj", re.I)
LOOP = re.compile(r"(\b[^\s-]{1,6})(?:[\s-]+\1\b){5,}", re.I)
SEG_MAX_DUR, SEG_MAX_WORDS, PIECE_MIN_WORDS = 7.0, 14, 3
MIN_DUR, TAIL = 1.0, 0.3
MERGE_MAX_DUR, MERGE_MAX_WORDS, MERGE_GAP = 8.0, 16, 1.2   # 合并上限略宽于拆分上限：条目宁长勿碎


def _seg_words(seg):
    """Words of one Whisper segment; degenerate durations clamped (Whisper stretches a word across silence),
    space-less fragments glued to the previous word only for space-delimited languages."""
    ws, spaced = [], False
    for w in seg.get("words") or []:
        raw = str(w.get("word", ""))
        if not raw.strip():
            continue
        s, e = float(w["start"]), float(w["end"])
        if e - s > ytclean.WORD_MAX_DUR:
            s = max(s, e - 0.6)
        if ws and spaced and not raw[:1].isspace():
            ws[-1]["raw"] += raw
            ws[-1]["e"] = e
            continue
        spaced = spaced or raw[:1].isspace()
        ws.append({"raw": raw, "s": s, "e": e})
    return ws


def _split_words(ws):
    """Split an over-long line at its best break (pause + punctuation + balance); pieces keep ≥3 words."""
    if (ws[-1]["e"] - ws[0]["s"] <= SEG_MAX_DUR and len(ws) <= SEG_MAX_WORDS) or len(ws) < 2 * PIECE_MIN_WORDS:
        return [ws]
    best, score = PIECE_MIN_WORDS, -1.0
    for k in range(PIECE_MIN_WORDS, len(ws) - PIECE_MIN_WORDS + 1):
        sc = (ws[k]["s"] - ws[k - 1]["e"]) + (1.0 if re.search(r"[.!?…,;:、。！？，]$", ws[k - 1]["raw"].strip()) else 0.0) \
            + 0.5 * (1.0 - abs(k / len(ws) - 0.5))
        if sc > score:
            best, score = k, sc
    return _split_words(ws[:best]) + _split_words(ws[best:])


def _split_pauses(ws):
    """A line still longer than 7 s (few words, long held notes): cut at every internal pause ≥1 s."""
    if len(ws) < 2 or ws[-1]["e"] - ws[0]["s"] <= SEG_MAX_DUR:
        return [ws]
    out, cur = [], [ws[0]]
    for a, b in zip(ws, ws[1:]):
        if b["s"] - a["e"] >= 1.0:
            out.append(cur)
            cur = []
        cur.append(b)
    return out + [cur]


def _frag(t):
    return len(t.split()) <= 3 if " " in t.strip() else len(t) <= 6


def _size(t):
    return len(t.split()) if " " in t.strip() else len(t) / 2.2      # CJK: ~2.2 chars ≈ one word


def _merge_fragments(cues):
    """Glue half-sentences back together: the previous cue has no sentence end and either side is a fragment
    or the next starts lowercase; joined cue stays ≤8 s / ≤16 words and the pause between them is <1.2 s."""
    out = []
    for c in cues:
        if out and not out[-1].get("flag") and not c.get("flag"):
            p = out[-1]
            pt, ct = p["lines"][0], c["lines"][0]
            if (not re.search(r"[.!?…。！？]$", pt)
                    and (ct[:1].islower() or _frag(ct) or _frag(pt))
                    and c["start"] - p["end"] < MERGE_GAP
                    and c["end"] - p["start"] <= MERGE_MAX_DUR
                    and _size(pt) + _size(ct) <= MERGE_MAX_WORDS):
                p["lines"] = [pt + (" " if " " in pt else "") + ct]
                p["end"] = c["end"]
                continue
        out.append(dict(c))
    return out


def concert_cues(data):
    cues = []
    for seg in data.get("segments", []):
        text = str(seg.get("text", "")).strip()
        if not re.search(r"\w", text):
            continue
        ws = _seg_words(seg)
        groups = [p for g in _split_words(ws) for p in _split_pauses(g)] if ws else \
            [[{"raw": text, "s": float(seg["start"]), "e": float(seg["end"])}]]
        for g in groups:
            t = re.sub(r"\s+", " ", "".join(x["raw"] for x in g)).strip()
            if not re.search(r"\w", t):
                continue
            flag = ""
            if LOOP.search(t):
                t, flag = LOOP.sub(lambda m: " ".join([m.group(1)] * 3) + " …", t), "?loop"
            elif SUSPECT.search(t):
                flag = "?suspect"
            cues.append({"start": g[0]["s"], "end": min(g[-1]["e"], g[0]["s"] + SEG_MAX_DUR), "lines": [t], "flag": flag})
    cues.sort(key=lambda c: c["start"])
    out = []
    for c in cues:                                   # duplicates from overlapping ASR windows
        if out and c["lines"] == out[-1]["lines"] and c["start"] < out[-1]["end"] + 0.5:
            out[-1]["end"] = max(out[-1]["end"], c["end"])
            continue
        out.append(c)
    out = _merge_fragments(out)
    total = float(data.get("duration") or (out[-1]["end"] + 5 if out else 0))
    for k, c in enumerate(out):                      # read-out tail, ≥1 s, never overlap the next cue
        nxt = out[k + 1]["start"] if k + 1 < len(out) else total
        c["end"] = min(max(c["end"] + TAIL, c["start"] + MIN_DUR), c["start"] + MERGE_MAX_DUR, nxt, total)  # touch the next cue: a 20 ms gap flickers
        if c["end"] <= c["start"]:
            c["end"] = c["start"] + 0.3
    return out


def gaps(cues, min_gap=30.0):
    return [(a["end"], b["start"]) for a, b in zip(cues, cues[1:]) if b["start"] - a["end"] >= min_gap]


# --- generic ---

def human_cues(raw):
    cues = []
    for start, end, body in raw:
        lines = [ytclean._plain(x) for x in body if ytclean._plain(x)]
        if not lines:
            continue
        if len(lines) >= 2 and all(x.startswith("-") for x in lines):
            out = lines
        else:
            out = ytclean.wrap(" ".join(lines))
        cues.append({"start": start, "end": end, "lines": out})
    return cues


def build(text, path="", profile="sci"):
    if path.lower().endswith(".json"):
        data = json.loads(text)
        if profile == "concert" and data.get("segments"):
            return "whisper", concert_cues(data)
        cues = ytclean.clean_transcript(data)
        return "whisper", [{"start": c["start"], "end": c["end"], "lines": c["lines"]} for c in cues]
    raw = ytclean.parse_vtt(text)
    rolling, _ = ytclean.is_rolling(raw)
    if rolling:
        cues, _ = ytclean.clean_vtt(text)
        return "auto", [{"start": c["start"], "end": c["end"], "lines": c["lines"]} for c in cues]
    return "human", human_cues(raw)


def probe_size(media):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "csv=p=0:s=x", str(media)], text=True)
    w, h = out.strip().splitlines()[0].split("x")[:2]
    return int(w), int(h)


def layout(styles, orig_tag, size):
    """16:9 → 1920×1080 as-is. Wide (>2:1) → PlayRes 1920×(1920·h/w), font sizes ×0.86, MarginV ×0.66
    (matches the approved Mylène 1920×804 template); otherwise libass stretches glyphs horizontally."""
    w, h = size or (0, 0)
    if not w or not h or w / h <= 2.0:
        return 1920, 1080, styles, orig_tag
    rows = []
    for row in styles.splitlines():
        f = row.split(",")
        f[2] = str(round(int(f[2]) * 0.86))
        f[16] = "2.4" if float(f[16]) >= 2.5 else f[16]
        f[19], f[20] = str(round(int(f[19]) * 1.07)), str(round(int(f[20]) * 1.07))
        f[21] = str(round(int(f[21]) * 0.66))
        rows.append(",".join(f))
    tag = re.sub(r"(\\fs)(\d+)", lambda m: m.group(1) + str(round(int(m.group(2)) * 0.86)), orig_tag)
    return 1920, round(1920 * h / w), "\n".join(rows), tag


def render(cues, title, profile="sci", style=None, orig_tag=None, size=None):
    tpl = STYLE_TEMPLATES[profile]
    st = style or tpl["default_style"]
    tag = orig_tag if orig_tag is not None else tpl["orig_tag"]
    px, py, styles, tag = layout(tpl["styles"], tag, size)
    out = [HEAD.format(title=title, styles=styles, px=px, py=py, wrap_style=2 if profile == "sci" else 0)]
    for c in cues:
        two = profile == "sci" and len(c["lines"]) == 2 and all(x.startswith("-") for x in c["lines"])
        zh = r"\N".join(["-" + PLACEHOLDER] * 2) if two else PLACEHOLDER
        if profile == "concert":
            orig = ytclean._ass_escape(" ".join(c["lines"]))
        else:
            orig = r"\N".join(ytclean._ass_escape(x) for x in c["lines"])
        name = c.get("flag", "")       # ?suspect / ?loop → shown to translators by xlate_chunks, cleared on merge
        out.append(f"Dialogue: 0,{ytclean._ass_ts(c['start'])},{ytclean._ass_ts(c['end'])},{st},{name},0,0,0,,{zh}\\N{tag}{orig}\n")
    return "".join(out)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="人工字幕 VTT、油管滚动自动字幕 VTT，或 Whisper 转写 JSON")
    ap.add_argument("-o", "--output", help="输出 ASS（默认 <输入名>.bilingual.ass）")
    ap.add_argument("--profile", choices=("sci", "concert"), default="sci", help="模板档案（默认 sci）")
    ap.add_argument("--style", help="默认对白样式（默认 sci=Talk，concert=Song）")
    ap.add_argument("--orig-tag", help="覆盖原文前置标签，如 {\\fnNoto Sans CJK JP\\fs36}")
    ap.add_argument("--title", help="ASS 标题（默认取 --media 或输入的文件名）")
    ap.add_argument("--media", help="源视频：按画幅自动定 PlayRes（宽银幕防字形拉伸）")
    a = ap.parse_args(argv)
    with open(a.source, encoding="utf-8-sig") as f:
        text = f.read()
    kind, cues = build(text, a.source, a.profile)
    if not cues:
        print("❌ 输入中没有可用字幕条目", file=sys.stderr)
        return 2
    out = a.output or os.path.splitext(a.source)[0] + ".bilingual.ass"
    size = probe_size(a.media) if a.media else None
    with open(out, "w", encoding="utf-8-sig", newline="\n") as f:
        title = a.title or os.path.splitext(os.path.basename(a.media or a.source))[0]
        f.write(render(cues, title, profile=a.profile, style=a.style, orig_tag=a.orig_tag, size=size))
    long_cues = [f"{ytclean._ass_ts(c['start'])} {' / '.join(c['lines'])}"
                 for c in cues if len(c["lines"]) > 2 or (a.profile == "sci" and any(len(x) > 42 for x in c["lines"]))]
    report = {"source": kind, "profile": a.profile, "cues": len(cues), "output": out,
              "video": f"{size[0]}x{size[1]}" if size else None,
              "suspect": sum(1 for c in cues if c.get("flag")),
              "gaps_over_30s": [f"{ytclean._ass_ts(s)}–{ytclean._ass_ts(e)}" for s, e in gaps(cues)],
              "needs_split": len(long_cues), "needs_split_examples": long_cues[:10]}
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
