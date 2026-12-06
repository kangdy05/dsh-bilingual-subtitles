#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mechanically check a bilingual ASS against a built-in (concert | sci) or custom JSON profile.

    python check_ass.py reviewed.ass                      # concert profile (default)
    python check_ass.py reviewed.ass --profile sci --media video.mkv
"""

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_mkv_ass import centiseconds  # noqa: E402

TAG = re.compile(r"\{[^}]*\}")
BREAK = re.compile(r"\\[Nn]")
ORIG_START = re.compile(r"^\s*\{[^}]*\\(fs\d|fn[^\\}])[^}]*\}")   # \fs34 / \fnArial, not \fscx
SPEAKER_ZH = re.compile(r"^-[^\s-]")                                # Chinese: "-" then text, no space

NOTE_RULE = {
    "kind": "note",
    "label": "屏注",
    "prefixes": ["注：", "译者："],
    "max_lines": 2,
    "max_chars": 22,
    "duration": {"min": 3, "max": 10, "severity": "error"},
}

TITLE_RULE = {  # song-title card (concert_dress.py): Latin punctuation in original titles is fine
    "kind": "title",
    "label": "歌名卡",
    "prefixes": ["♪"],
    "max_lines": 2,
    "max_chars": 48,
    "skip_forbidden": True,
    "duration": {"min": 3, "max": 10, "severity": "error"},
}

PROFILES = {
    "concert": {
        "name": "concert",
        "width": "len",
        "zh_forbidden": [
            {"rule": "zh_halfwidth", "pattern": r'[.,?!:"]', "severity": "error", "message": "中文行含半角标点"},
            {"rule": "zh_placeholder", "pattern": "〔待译〕", "severity": "error", "message": "底稿占位未翻译"},
        ],
        "styles": {
            "Song": {"kind": "dialogue", "label": "歌词", "zh_max_lines": 1, "zh_max_chars": 18,
                     "orig_max_lines": 1, "final_period": "error"},
            "Talk": {"kind": "dialogue", "label": "口播", "zh_max_lines": 1, "zh_max_chars": 20,
                     "orig_max_lines": 1},
            "Note": NOTE_RULE,
            "Title": TITLE_RULE,
            "*": {"kind": "dialogue", "label": "歌词与口播未分样式", "zh_max_lines": 1, "zh_max_chars": 20,
                  "zh_warn_chars": 18, "orig_max_lines": 1, "final_period": "warning"},
        },
    },
    "sci": {
        "name": "sci",
        "width": "display",
        "zh_forbidden": [
            {"rule": "zh_halfwidth", "pattern": r'[,?!:";()]|(?<!\d)\.|\.(?!\d)',
             "severity": "error", "message": "中文行含半角标点（小数点除外）"},
            {"rule": "zh_latex", "pattern": r"\$[^$]+\$|\\(frac|sqrt|cdot|times|Gamma|lambda)\b",
             "severity": "error", "message": "中文行含 LaTeX，应改用 Unicode 符号"},
            {"rule": "zh_placeholder", "pattern": "〔待译〕", "severity": "error", "message": "底稿占位未翻译"},
        ],
        "styles": {
            "Talk": {"kind": "dialogue", "label": "对白", "zh_max_lines": 1, "zh_max_chars": 18,
                     "zh_warn_chars": 16, "orig_max_lines": 2, "orig_max_chars": 42,
                     "two_speaker": {"line_max_chars": 16},
                     "duration": {"min": 0.83, "max": 7, "severity": "error"}},
            "Note": NOTE_RULE,
        },
    },
}


def media_duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip())


def load_profile(name_or_path):
    if str(name_or_path) in PROFILES:
        return PROFILES[str(name_or_path)]
    path = Path(name_or_path)
    return json.loads(path.read_text(encoding="utf-8"))


def width_fn(mode):
    if mode == "len":
        return len

    def display(text):
        return sum(0.5 if unicodedata.east_asian_width(ch) in ("Na", "H") else 1.0
                   for ch in text if not ch.isspace())
    return display


def plain(segment):
    return TAG.sub("", segment).replace(r"\h", " ").strip()


def defined_styles(text):
    return {line.split(":", 1)[1].split(",", 1)[0].strip()
            for line in text.splitlines() if line.startswith("Style:")}


def split_bilingual(raw):
    """Return (chinese_lines, original_lines) or None when the boundary is unknowable."""
    if r"\N" not in raw:
        return None
    segments = BREAK.split(raw)
    boundary = next((i for i in range(1, len(segments)) if ORIG_START.match(segments[i])), None)
    if boundary is None:
        if len(segments) != 2:
            return None
        boundary = 1
    return [plain(s) for s in segments[:boundary]], [plain(s) for s in segments[boundary:]]


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def add(self, severity, line_number, rule, message):
        target = self.errors if severity == "error" else self.warnings
        target.append(f"Line {line_number} [{rule}]: {message}")


def check_dialogue(rep, n, rule, zh, orig, span, width, profile):
    for item in profile.get("zh_forbidden", []):
        for line in zh:
            if re.search(item["pattern"], line):
                rep.add(item["severity"], n, item["rule"], f"{item['message']} — {line}")
                break
    two = rule.get("two_speaker")
    is_two = (two is not None and len(zh) == 2 and len(orig) == 2
              and all(SPEAKER_ZH.match(x) for x in zh)
              and all(re.match(r"^-\s*[^\s-]", x) for x in orig))
    if len(zh) > rule["zh_max_lines"] and not is_two:
        hint = "；两人同条须中英各 2 行，中文行首 - 后不加空格，原文行首 -" if two is not None else ""
        rep.add("error", n, "zh_lines", f"中文 {len(zh)} 行 > {rule['zh_max_lines']}{hint}")
    if is_two:
        for line in zh:
            if width(line) > two["line_max_chars"]:
                rep.add("error", n, "zh_chars", f"两人同条每行 {width(line):g} 字 > {two['line_max_chars']} — {line}")
    else:
        for line in zh:
            w = width(line)
            if w > rule["zh_max_chars"]:
                rep.add("error", n, "zh_chars", f"中文 {w:g} 字 > {rule['zh_max_chars']} — {line}")
            elif "zh_warn_chars" in rule and w > rule["zh_warn_chars"]:
                rep.add("warning", n, "zh_chars_soft", f"中文 {w:g} 字 > {rule['zh_warn_chars']} — {line}")
    final = rule.get("final_period")
    if final and zh[-1].endswith("。"):
        rep.add(final, n, "final_period", f"{rule['label']}行句末有句号 — {zh[-1]}")
    if len(orig) > rule.get("orig_max_lines", 99):
        rep.add("error", n, "orig_lines", f"原文 {len(orig)} 行 > {rule['orig_max_lines']}")
    if "orig_max_chars" in rule:
        for line in orig:
            if len(line) > rule["orig_max_chars"]:
                rep.add("error", n, "orig_chars", f"原文行 {len(line)} 字符 > {rule['orig_max_chars']} — {line}")
    check_duration(rep, n, rule, span)


def check_note(rep, n, rule, raw, span, width, profile):
    lines = [plain(s) for s in BREAK.split(raw)]
    if not lines[0].startswith(tuple(rule["prefixes"])):
        rep.add("error", n, "note_prefix", f"屏注须以 {' / '.join(rule['prefixes'])} 开头 — {lines[0]}")
    if len(lines) > rule["max_lines"]:
        rep.add("error", n, "note_lines", f"屏注 {len(lines)} 行 > {rule['max_lines']}")
    for line in lines:
        if width(line) > rule["max_chars"]:
            rep.add("error", n, "note_chars", f"屏注每行 {width(line):g} 字 > {rule['max_chars']} — {line}")
    for item in [] if rule.get("skip_forbidden") else profile.get("zh_forbidden", []):
        if any(re.search(item["pattern"], x) for x in lines):
            rep.add(item["severity"], n, item["rule"], f"屏注：{item['message']}")
    check_duration(rep, n, rule, span)


def check_duration(rep, n, rule, span):
    d = rule.get("duration")
    if not d:
        return
    seconds = span / 100
    if seconds < d["min"] - 1e-6 or seconds > d["max"] + 1e-6:
        rep.add(d["severity"], n, "duration", f"时长 {seconds:.2f} 秒不在 {d['min']}–{d['max']} 秒")


def check(text, duration=None, profile=None):
    profile = profile or load_profile("concert")
    width = width_fn(profile.get("width", "len"))
    styles = profile["styles"]
    known = {s.lower() for s in defined_styles(text)}
    by_lower = {k.lower(): v for k, v in styles.items() if k != "*"}
    rep = Report()
    total, by_style = 0, {}
    previous_end = {}
    bounds = round(duration * 100) if duration is not None else None
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("Dialogue:"):
            continue
        total += 1
        fields = line.split(",", 9)
        if len(fields) != 10:
            rep.add("error", n, "format", "ASS 事件字段数不对")
            continue
        try:
            start, end = map(centiseconds, fields[1:3])
        except ValueError as error:
            rep.add("error", n, "format", str(error))
            continue
        style = fields[3].strip()
        by_style[style] = by_style.get(style, 0) + 1
        if style.lower() not in known:
            rep.add("error", n, "style_undefined", f"样式 {style} 未在 [V4+ Styles] 中定义")
        rule = by_lower.get(style.lower()) or styles.get("*")
        if rule is None:
            rep.add("error", n, "style_unprofiled", f"样式 {style} 不在 {profile['name']} 档案中")
            continue
        kind = rule["kind"]
        if not previous_end.get(kind, 0) <= start < end:
            rep.add("error", n, "timing", "时间无效、未排序或与同轨上一条重叠")
        previous_end[kind] = max(previous_end.get(kind, 0), end)
        if bounds is not None and end > bounds:
            rep.add("error", n, "timing", "超出媒体时长")
        span = end - start
        if kind in ("note", "title"):
            check_note(rep, n, rule, fields[9], span, width, profile)
            continue
        parts = split_bilingual(fields[9])
        if parts is None:
            rep.add("error", n, "structure", r"缺少中文与原文之间的硬换行 \N，或无法定位原文行（多于两段时，原文首行须以 {\fs数字} 或 {\fn字体} 开头）")
            continue
        zh, orig = parts
        if not all(zh) or not all(orig):
            rep.add("error", n, "structure", "中文或原文有空行")
            continue
        check_dialogue(rep, n, rule, zh, orig, span, width, profile)
    if not total:
        rep.errors.append("No dialogue events")
    return {
        "profile": profile["name"],
        "events": total,
        "events_by_style": by_style,
        "duration_seconds": duration,
        "errors": rep.errors,
        "warnings": rep.warnings,
    }


def drift(text, window=600):
    """Same original line (normalised, >=3 words) translated differently within `window` seconds.
    Catches chorus drift between chunks translated in parallel."""
    def norm_o(s):
        return re.sub(r"[^\w]+", " ", s.replace("’", "'").lower()).strip()

    def norm_z(s):
        return re.sub(r"[，。！？…、\s]|\[观众接唱\]", "", s)
    seen, msgs = {}, []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("Dialogue:"):
            continue
        f = line.split(",", 9)
        if len(f) != 10 or f[3].strip().lower() in ("note", "title"):
            continue
        parts = split_bilingual(f[9])
        if not parts:
            continue
        zh, orig = " ".join(parts[0]), " ".join(parts[1])
        key = norm_o(orig)
        if len(key.split()) < 3:
            continue
        t = centiseconds(f[1]) / 100
        near = [z0 for t0, z0 in seen.get(key, []) if t - t0 <= window]
        if near and norm_z(zh) not in {norm_z(z) for z in near}:
            msgs.append(f"Line {n} [drift]: 同原文多译「{near[0]}」≠「{zh}」 — {orig[:50]}")
        seen.setdefault(key, []).append((t, zh))
    return msgs


def smell(text, profile_name="concert"):
    """Heuristic translationese, blacklist, inverted-clause & European-subject scanner.
    Returns (blacklist_errors, smell_warnings)."""
    concert_blacklist = [
        "鸡皮疙瘩", "有劲过", "这副德行", "对我胃口", "你真了不起",
        "皮肤下", "换作别人我就不行", "不堪一击", "渴望至死", "清空长天",
        "一剂过量", "我俩的大片", "我的头奖",
        "亲爱的们", "各位亲爱的", "多说无益",
        "奇迹本身", "摄魄勾魂", "欣快", "挚诚", "一言九鼎", "卓尔不群",
        "与庸常截然不同", "精彩万分", "万分感谢", "倾力成就", "安宁祥和",
        "绝非易事", "由衷感恩",
    ]
    sci_blacklist = [
        "神来之笔", "专业度拉满", "封神", "绝绝子",
        "奇迹本身", "由衷感恩", "绝非易事", "倾力成就", "万分感谢",
    ]
    blacklist = sci_blacklist if profile_name == "sci" else concert_blacklist
    inv_re = re.compile(r"[，,]\s*(当(?!下|然)|如果|因为|虽然|尽管|只要|除非)[^，。！？]{2,14}[？！]?$")
    euro_subj_re = re.compile(
        r"(我的(渴望|思念|爱|梦|梦想|时间|心|生命|记忆|灵魂)[^，。！？]{0,5}(不会|永远|带着|找到|失去|让|将|把|告诉|知道|懂|认识)"
        r"|这(夜|一刻|瞬间)[^，。！？]{0,2}(会让|将让|把)"
        r"|它(都会|会找到|能找到|把|将|让))"
    )
    ai_filler_re = re.compile(r"(本身|无比|万分|由衷|悄然|奔赴|一剂)")
    bl_pat = re.compile("|".join(re.escape(w) for w in blacklist))

    errors, warnings = [], []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("Dialogue:"):
            continue
        f = line.split(",", 9)
        if len(f) != 10 or f[3].strip().lower() in ("note", "title"):
            continue
        style = f[3].strip().lower()
        parts = split_bilingual(f[9])
        if not parts:
            continue
        zh = " ".join(parts[0])
        m_bl = bl_pat.search(zh)
        if m_bl:
            errors.append(f"Line {n} [smell_blacklist]: 命中黑名单词「{m_bl.group(0)}」 — {zh}")
        if inv_re.search(zh):
            warnings.append(f"Line {n} [smell_inverted]: 疑似尾置倒装从句 — {zh}")
        if profile_name != "sci" and euro_subj_re.search(zh):
            warnings.append(f"Line {n} [smell_euro_subj]: 疑似欧化抽象主语壳子 — {zh}")
        m_ai = ai_filler_re.search(zh)
        if m_ai:
            warnings.append(f"Line {n} [smell_ai_filler]: 警惕词「{m_ai.group(0)}」 — {zh}")
        if profile_name != "sci" and style == "talk" and "艺术家" in zh:
            warnings.append(f"Line {n} [smell_ai_filler]: 口播「艺术家」建议改「音乐人/歌手」 — {zh}")
    return errors, warnings


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ass", type=Path)
    parser.add_argument("--profile", default="concert",
                        help="concert | sci | path to a custom profile JSON (default: concert)")
    parser.add_argument("--fail-on-warning", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--drift", action="store_true",
                        help="also warn when the same original line is translated differently within 10 min")
    parser.add_argument("--smell", action="store_true",
                        help="scan blacklist words (error) and translationese/inverted-clause/European-subject smells (warning)")
    probe = parser.add_mutually_exclusive_group()
    probe.add_argument("--duration", type=float, help="Media duration in seconds")
    probe.add_argument("--media", type=Path, help="Read duration with FFprobe")
    args = parser.parse_args()
    try:
        profile = load_profile(args.profile)
        duration = media_duration(args.media) if args.media is not None else args.duration
        if duration is not None and (not math.isfinite(duration) or duration <= 0):
            parser.error("duration must be positive and finite")
        text = args.ass.read_text(encoding="utf-8-sig")
        result = check(text, duration, profile)
        if args.drift:
            result["warnings"] += drift(text)
        if args.smell:
            sm_err, sm_warn = smell(text, profile["name"])
            result["errors"] += sm_err
            result["warnings"] += sm_warn
    except (OSError, UnicodeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Cannot check ASS: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result["errors"] or (args.fail_on_warning and result["warnings"])))


if __name__ == "__main__":
    raise SystemExit(main())
