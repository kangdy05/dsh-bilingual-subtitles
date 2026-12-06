#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ytclean — 油管滚动自动字幕（VTT）→ 可上屏的干净字幕（ASS / SRT）。

取代退休版 subsource.stitch_rolling_window。差别在于直接读 VTT 的**词级时间**：

    旧：VTT → SRT（丢掉词时间）→ 按标点断句 → 按字数比例插值时间
    新：VTT → 每个词的真实开始时间 → 按「标点 / 换说话人 / 停顿 / 长度上限」断句 → ASS

用法:
    python ytclean.py video.en-orig.vtt                 # 出 video.en-orig.ass
    python ytclean.py in.vtt -o out.ass --srt out.srt   # 同时出 SRT
    python ytclean.py in.vtt --keep-tags                # 保留 [music] 等声音标记
    python ytclean.py in.vtt --json report.json         # 写统计

输入只接受油管自动字幕 VTT（yt-dlp --write-auto-subs --sub-format vtt）。
人工字幕本来就是干净的，不需要这个工具；传入非滚动 VTT 会被拒绝（退出码 2）。
"""
import argparse
import html
import json
import os
import re
import statistics
import sys

# ---------------------------------------------------------------- 参数（上屏规格）
MAX_LINE = 42          # 每行字符
MAX_LINES = 2          # 每条行数
MAX_CHARS = MAX_LINE * MAX_LINES
MAX_DUR = 7.0          # 单条最长秒数
MIN_DUR = 1.0          # 单条最短显示
MAX_CPS = 20.0         # 阅读速度上限（字符/秒，含空格）
PAUSE_BREAK = 0.9      # 词间停顿 ≥ 此值（扣除前词估计时长后）视为自然断点
MIN_GAP = 0.04         # 相邻两条之间留的最小空隙
SOFT_MIN_CHARS = 18    # 停顿断点只有在当前条已有这么多字符时才断
WORD_MAX_DUR = 2.5     # 转写 JSON 里单个词的时长上限（秒）

FUNCTION_WORDS = set("""a an the of to in on at by for with from and or but nor so as than
that which who whom whose if because while when where whether is are was were be been
being am do does did has have had will would can could shall should may might must
not no my your his her its our their this these those i you he she it we they me him us them
there here what how very just into onto over under about like""".split())

WEAK_END_WORDS = set("""a an the of to in on at by for with from into onto than as
my your his her its our their this these those is are was were be been am""".split())

CUE_RE = re.compile(r"^(\d+:)?(\d\d):(\d\d)\.(\d{3})\s+-->\s+(\d+:)?(\d\d):(\d\d)\.(\d{3})")
WORD_TAG_RE = re.compile(r"<(\d+:)?(\d\d):(\d\d)\.(\d{3})>")
SOUND_TAG_RE = re.compile(r"^\[[^\]]*\]$")


def _ts(h, m, s, ms):
    return (int(h[:-1]) if h else 0) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


# ---------------------------------------------------------------- 1. 解析 VTT
def parse_vtt(text):
    """→ [(start, end, [raw_line, ...])]，保留标签。"""
    cues, lines, i = [], text.replace("\r", "").split("\n"), 0
    while i < len(lines):
        m = CUE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        g = m.groups()
        s, e = _ts(*g[0:4]), _ts(*g[4:8])
        i += 1
        body = []
        while i < len(lines) and lines[i] != "":
            body.append(lines[i])
            i += 1
        cues.append((s, e, body))
    return cues


def _plain(line):
    return html.unescape(re.sub(r"<[^>]+>", "", line)).strip()


def is_rolling(cues):
    """滚动格式指纹：一半左右是 <50ms 的冻结块，且长块的顶行 == 上一长块末行。"""
    if len(cues) < 10:
        return False, {}
    micro = sum(1 for s, e, _ in cues if e - s < 0.05)
    longs = [[_plain(x) for x in b if x.strip()] for s, e, b in cues if e - s >= 0.05]
    carry = sum(1 for a, b in zip(longs, longs[1:]) if a and len(b) >= 2 and b[0] == a[-1])
    tagged = sum(1 for _, _, b in cues for x in b if WORD_TAG_RE.search(x))
    stats = {"cues": len(cues), "micro_ratio": micro / len(cues),
             "carry_ratio": carry / max(1, len(longs) - 1), "tagged_lines": tagged}
    return stats["micro_ratio"] >= 0.3 and stats["carry_ratio"] >= 0.6 and tagged > 0, stats


# ---------------------------------------------------------------- 2. 去滚动 → 词流
def extract_words(cues):
    """每个长块恰好在底部新增一行；顶行是上一块的承接，丢弃。
    带 <ts> 标签的行给出逐词开始时间；无标签行（[music]、偶发整行）在块内按字符分摊。
    → [{"t": 开始秒, "w": 词, "cue_end": 所在块结束}]"""
    words, prev_last = [], None
    for s, e, body in cues:
        # 冻结块按内容判定而不是按时长：油管偶有 20~40ms 的块里带着真正的新行
        nb = [x for x in body if x.strip()]
        if not nb:
            continue
        last = nb[-1]
        plain = _plain(last)
        if not WORD_TAG_RE.search(last):
            # 末行与上一块末行相同且无词时间 = 屏幕只是保留旧行（冻结块），没有新内容
            if plain == prev_last:
                continue
            toks = plain.split()
            total = sum(len(t) + 1 for t in toks) or 1
            acc = 0
            for t in toks:
                words.append({"t": s + (e - s) * acc / total, "w": t, "cue_end": e})
                acc += len(t) + 1
        else:
            first = html.unescape(re.match(r"^([^<]*)", last).group(1)).strip()
            if first:
                for t in first.split():
                    words.append({"t": s, "w": t, "cue_end": e})
            for m in re.finditer(r"<((?:\d+:)?\d\d:\d\d\.\d{3})><c>([^<]*)</c>", last):
                ts = m.group(1)
                parts = ts.split(":")
                sec = (int(parts[-3]) * 3600 if len(parts) == 3 else 0) + int(parts[-2]) * 60 + float(parts[-1])
                for t in html.unescape(m.group(2)).split():
                    words.append({"t": sec, "w": t, "cue_end": e})
        prev_last = plain
    # 时间单调化（极少数标签回退）
    for a, b in zip(words, words[1:]):
        if b["t"] < a["t"]:
            b["t"] = a["t"]
    return words


def normalize_tokens(words, keep_tags=False):
    """>> → 换说话人标记；[music] 等声音标记默认丢弃；[ __ ] 脏话遮罩合成一个词。"""
    out, i, n = [], 0, len(words)
    while i < n:
        w = words[i]["w"]
        if w == "[" and i + 2 < n and words[i + 1]["w"] == "__" and words[i + 2]["w"] == "]":
            out.append(dict(words[i], w="[__]"))
            i += 3
            continue
        if w.startswith(">>"):
            if out:
                out[-1]["speaker_break"] = True
            rest = w[2:]
            if rest:
                out.append(dict(words[i], w=rest))
            i += 1
            continue
        if w.startswith("[") and not w.endswith("]"):  # 多词声音标记 [upbeat music]
            j = i
            while j < n and not words[j]["w"].endswith("]"):
                j += 1
            tag = " ".join(x["w"] for x in words[i:j + 1])
            if keep_tags:
                out.append(dict(words[i], w=tag, sound=True))
            elif out:
                out[-1]["pause_hint"] = True
            i = j + 1
            continue
        if SOUND_TAG_RE.match(w):
            if keep_tags:
                out.append(dict(words[i], sound=True))
            elif out:
                out[-1]["pause_hint"] = True
            i += 1
            continue
        out.append(dict(words[i]))
        i += 1
    return out


# ---------------------------------------------------------------- 3. 断句
def _est_dur(word):
    return min(0.9, 0.12 + 0.065 * len(word))


def _text(ws):
    return " ".join(x["w"] for x in ws)


def _gap_after(ws, k, nxt_t):
    """词 k 之后的静默估计：下一词开始 - (本词开始 + 估计发音时长)。"""
    t_next = ws[k + 1]["t"] if k + 1 < len(ws) else nxt_t
    if t_next is None:
        return 0.0
    return max(0.0, t_next - _end_of(ws[k]))


def _end_of(word):
    """词的结束时间：转写 JSON 有真实结束时间就用，油管 VTT 只有开始时间，按词长估计。"""
    return word["end"] if "end" in word else word["t"] + _est_dur(word["w"])


def _break_score(ws, k, nxt_t):
    """在词 k 之后断开的好坏（越高越好）。"""
    w = ws[k]["w"]
    sc = 0.0
    if re.search(r"[.?!]['\")\]]?$", w):
        sc += 10
    elif re.search(r"[,;:—–-]['\")\]]?$", w):
        sc += 5
    if ws[k].get("speaker_break"):
        sc += 12
    if ws[k].get("pause_hint"):
        sc += 4
    sc += min(6.0, 4.0 * _gap_after(ws, k, nxt_t))
    lw = w.lower().strip(",.")
    if lw in WEAK_END_WORDS:
        sc -= 8            # 冠词/介词/系词后断开最难读
    elif lw in FUNCTION_WORDS:
        sc -= 4
    if k + 1 < len(ws) and ws[k + 1]["w"][:1].isupper() and ws[k + 1]["w"].lower() != "i":
        sc += 1
    return sc


SENT_END_RE = re.compile(r"[.?!]['\")\]]?$")


def _fits(piece):
    """一条字幕是否可上屏：时长、两行、每行 ≤ MAX_LINE。"""
    if _end_of(piece[-1]) - piece[0]["t"] > MAX_DUR:
        return False
    lines = _lines_of(piece)
    return len(lines) <= MAX_LINES and all(len(x) <= MAX_LINE for x in lines)


def _units(words):
    """按强边界切句块：句末标点、换说话人、长停顿。"""
    units, buf = [], []
    for i, w in enumerate(words):
        buf.append(w)
        nxt_t = words[i + 1]["t"] if i + 1 < len(words) else None
        strong = (w.get("speaker_break") or nxt_t is None
                  or (SENT_END_RE.search(w["w"]) and len(_text(buf)) >= 8)
                  or (_gap_after(buf, len(buf) - 1, nxt_t) >= PAUSE_BREAK
                      and len(_text(buf)) >= SOFT_MIN_CHARS))
        if strong:
            units.append(buf)
            buf = []
    if buf:
        units.append(buf)
    return units


def _partition(unit, nxt_t):
    """动态规划：把超限句块切成若干可上屏片段，代价最小。"""
    m = len(unit)
    INF = float("inf")
    best = [INF] * (m + 1)
    back = [0] * (m + 1)
    best[0] = 0.0
    for j in range(1, m + 1):
        for i in range(j - 1, -1, -1):
            piece = unit[i:j]
            if len(_text(piece)) > MAX_CHARS:
                break
            if not _fits(piece):
                if piece[-1]["t"] - piece[0]["t"] > MAX_DUR:
                    break
                continue
            chars = len(_text(piece))
            cost = 6.0                                    # 每多一条的基础代价
            if chars < 15:
                cost += 12.0                              # 孤字碎片
            elif chars < 25:
                cost += 4.0
            if j < m:
                cost -= 1.5 * _break_score(unit, j - 1, nxt_t)
            if best[i] + cost < best[j]:
                best[j], back[j] = best[i] + cost, i
    if best[m] == INF:                                    # 单词本身就超限：退回逐词贪心
        out, buf = [], []
        for w in unit:
            if buf and not _fits(buf + [w]):
                out.append(buf)
                buf = []
            buf.append(w)
        return out + ([buf] if buf else [])
    cuts, j = [], m
    while j > 0:
        cuts.append((back[j], j))
        j = back[j]
    return [unit[a:b] for a, b in reversed(cuts)]


def segment(words):
    """句块 → 超限者用 DP 最优切分 → 合并极短碎片。"""
    groups = []
    units = _units(words)
    for idx, u in enumerate(units):
        nxt_t = units[idx + 1][0]["t"] if idx + 1 < len(units) else None
        groups.extend([u] if _fits(u) else _partition(u, nxt_t))
    return _fix_short(_merge_tiny(groups))


def _try_merge(a, b):
    """把相邻两条 a、b 合并；返回替换 [a, b] 的新条目列表，或 None。
    换说话人时组成「- 甲\\N- 乙」对白；若长的一方塞不进一行，就在它的好断点处切开，
    只把一截拿进对白条，余下部分独立成条（专业字幕的通行做法）。"""
    if isinstance(a, Dialog) or isinstance(b, Dialog):
        return None
    if b[0]["t"] - _end_of(a[-1]) >= 1.0:
        return None
    if not a[-1].get("speaker_break"):
        return [a + b] if _fits(a + b) else None
    d = Dialog(a + b, split=len(a))
    if _fits(d):
        return [d]
    best, best_sc = None, 0.0           # 断点分数须 > 0 才值得切
    for k in range(1, len(b)):          # a 短：取 b 的开头进对白
        head, rest = b[:k], b[k:]
        dd = Dialog(a + head, split=len(a))
        if _fits(dd) and _fits(rest) and len(_text(rest)) >= 12:
            sc = _break_score(b, k - 1, None)
            if sc > best_sc:
                best, best_sc = [dd, rest], sc
    for k in range(1, len(a)):          # b 短：取 a 的结尾进对白
        keep, tail = a[:k], a[k:]
        dd = Dialog(tail + b, split=len(tail))
        if _fits(dd) and _fits(keep) and len(_text(keep)) >= 12:
            sc = _break_score(a, k - 1, None)
            if sc > best_sc:
                best, best_sc = [keep, dd], sc
    return best


def _fix_short(groups):
    """可显示时间（到下一条开始）不足 MIN_DUR 的条目：先并入下一条，不行再并入上一条。"""
    for _ in range(3):
        changed, out, i = False, [], 0
        while i < len(groups):
            g = groups[i]
            nxt = groups[i + 1] if i + 1 < len(groups) else None
            avail = (nxt[0]["t"] if nxt else _end_of(g[-1]) + MIN_DUR) - g[0]["t"]
            if avail < MIN_DUR:
                m = _try_merge(g, nxt) if nxt is not None else None
                if m is not None:
                    out.extend(m)
                    i += 2
                    changed = True
                    continue
                m = _try_merge(out[-1], g) if out else None
                if m is not None:
                    out[-1:] = m
                    i += 1
                    changed = True
                    continue
            out.append(g)
            i += 1
        groups = out
        if not changed:
            break
    return groups


def _merge_tiny(cues):
    """极短碎片（单词/极短且无强断点理由）并入相邻条，前提是合并后不超限。"""
    def natural(c):
        return _end_of(c[-1]) - c[0]["t"]

    def tiny(c):
        return len(_text(c)) < 12 or natural(c) < 0.7

    out = []
    for c in cues:
        if out and not isinstance(out[-1], Dialog) and not isinstance(c, Dialog):
            prev = out[-1]
            gap = c[0]["t"] - _end_of(prev[-1])
            if (tiny(c) or tiny(prev)) and gap < 1.0:
                if not prev[-1].get("speaker_break"):
                    if _fits(prev + c):
                        out[-1] = prev + c
                        continue
                else:
                    # 换说话人的短插话：合成一条两人对白「- 甲\N- 乙」
                    d = Dialog(prev + c, split=len(prev))
                    if _fits(d):
                        out[-1] = d
                        continue
        out.append(c)
    return out


class Dialog(list):
    """两位说话人合在一条字幕里：前 split 个词是甲，其余是乙。"""

    def __init__(self, words, split):
        super().__init__(words)
        self.split = split

    def lines(self):
        return ["- " + _text(self[:self.split]), "- " + _text(self[self.split:])]


def _lines_of(group):
    return group.lines() if isinstance(group, Dialog) else wrap(_text(group))


# ---------------------------------------------------------------- 4. 定时与换行
def time_cues(groups):
    cues = []
    for idx, g in enumerate(groups):
        start = g[0]["t"]
        nxt = groups[idx + 1][0]["t"] if idx + 1 < len(groups) else None
        natural_end = _end_of(g[-1])
        lines = _lines_of(g)
        text = "\n".join(lines) if isinstance(g, Dialog) else _text(g)
        need = max(MIN_DUR, len(text) / MAX_CPS)
        end = max(natural_end, start + need)
        end = min(end, start + MAX_DUR, natural_end + 1.5)
        end = max(end, natural_end)
        if nxt is not None:
            end = min(end, nxt - MIN_GAP)
        if end <= start:
            end = start + 0.1
        cues.append({"start": start, "end": end, "text": text, "lines": lines,
                     "speaker_change_after": bool(g[-1].get("speaker_break"))})
    return cues


def wrap(text):
    if len(text) <= MAX_LINE:
        return [text]
    toks = text.split(" ")
    best, best_sc = None, 1e9
    for j in range(1, len(toks)):
        a, b = " ".join(toks[:j]), " ".join(toks[j:])
        longest = max(len(a), len(b))
        sc = longest + (0 if longest <= MAX_LINE else 100 + longest)
        lw = toks[j - 1].lower().strip(",.")
        if re.search(r"[,.;:?!]$", toks[j - 1]):
            sc -= 6
        if lw in WEAK_END_WORDS:
            sc += 10
        elif lw in FUNCTION_WORDS:
            sc += 5
        if sc < best_sc:
            best, best_sc = [a, b], sc
    return best or [text]          # 没有空格可切（单个超长词）时原样保留，交给下游报告


# ---------------------------------------------------------------- 5. 输出
ASS_HEAD = """[Script Info]
Title: {title}
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Talk,Arial,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _ass_ts(s):
    cs = int(round(s * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _srt_ts(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def _ass_escape(t):
    return t.replace("\\", "＼").replace("{", "(").replace("}", ")")


def write_ass(cues, path, title):
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(ASS_HEAD.format(title=title))
        for c in cues:
            body = r"\N".join(_ass_escape(x) for x in c["lines"])
            f.write(f"Dialogue: 0,{_ass_ts(c['start'])},{_ass_ts(c['end'])},Talk,,0,0,0,,{body}\n")


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for i, c in enumerate(cues, 1):
            f.write(f"{i}\n{_srt_ts(c['start'])} --> {_srt_ts(c['end'])}\n" + "\n".join(c["lines"]) + "\n\n")


def clean_vtt(text, keep_tags=False):
    cues = parse_vtt(text)
    ok, stats = is_rolling(cues)
    if not ok:
        return None, stats
    words = normalize_tokens(extract_words(cues), keep_tags)
    out = time_cues(segment(words))
    return out, stats


def words_from_transcript(data):
    """transcribe.py 输出的 whisper.json 的顶层 words → 与 extract_words 同形的词流。
    词自带真实起止时间；切片交界的重复已由转写脚本按中点去重。"""
    ws = data.get("words")
    if ws is None:                                   # 原生 whisper CLI：词在 segments 里
        ws = [w for s in data.get("segments", []) for w in s.get("words", [])]
    out = []
    for w in ws:
        raw = str(w.get("word", ""))
        txt = raw.strip()
        if not txt:
            continue
        # Whisper 的词以前导空格分隔；没有前导空格的片段（"3" ".20,"、"nine" "-story"）是上一个词的后半截
        if out and not raw[:1].isspace() and out[-1].get("lead_space_seen"):
            out[-1]["w"] += txt
            out[-1]["end"] = out[-1]["cue_end"] = float(w["end"])
            continue
        out.append({"t": float(w["start"]), "end": float(w["end"]), "w": txt, "cue_end": float(w["end"]),
                    "lead_space_seen": raw[:1].isspace()})
    for x in out:
        x.pop("lead_space_seen", None)
        # Whisper 常把句末词或静音前的词拉长到下一句开口：单词显示上限 WORD_MAX_DUR 秒
        x["end"] = x["cue_end"] = min(x["end"], x["t"] + WORD_MAX_DUR)
    for a, b in zip(out, out[1:]):
        if b["t"] < a["t"]:
            b["t"] = a["t"]
    return out


def clean_transcript(data, keep_tags=False):
    """Whisper 词级转写 → 与 clean_vtt 相同规格的上屏字幕条目。"""
    return time_cues(segment(normalize_tokens(words_from_transcript(data), keep_tags)))


def summarize(cues):
    durs = [c["end"] - c["start"] for c in cues]
    cps = [len(c["text"]) / d for c, d in zip(cues, durs) if d > 0]
    lines = [c["lines"] for c in cues]
    return {
        "cues": len(cues),
        "dur_median": round(statistics.median(durs), 2), "dur_max": round(max(durs), 2),
        "over_7s": sum(d > MAX_DUR + 1e-6 for d in durs),
        "dialog_cues": sum(1 for c in cues if c["text"].startswith("- ")),
        "line_over_42": sum(1 for ls in lines for x in ls if len(x) > MAX_LINE),
        "over_2_lines": sum(len(ls) > MAX_LINES for ls in lines),
        "cps_over_20": sum(c > MAX_CPS + 1e-6 for c in cps),
        "under_1s": sum(d < MIN_DUR - 1e-6 for d in durs),
        "overlaps": sum(1 for a, b in zip(cues, cues[1:]) if b["start"] < a["end"]),
    }


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="油管滚动自动字幕 VTT → 干净 ASS")
    ap.add_argument("input")
    ap.add_argument("-o", "--output", help="ASS 输出（默认同名 .ass）")
    ap.add_argument("--srt", help="另出一份 SRT")
    ap.add_argument("--keep-tags", action="store_true", help="保留 [music] 等声音标记")
    ap.add_argument("--json", help="写统计 JSON")
    ap.add_argument("--title", help="ASS 标题")
    a = ap.parse_args(argv)
    with open(a.input, encoding="utf-8-sig") as f:
        text = f.read()
    cues, stats = clean_vtt(text, a.keep_tags)
    if cues is None:
        print(f"❌ 不是油管滚动自动字幕 VTT（{json.dumps(stats)}）；人工字幕无需清洗", file=sys.stderr)
        return 2
    out = a.output or os.path.splitext(a.input)[0] + ".ass"
    write_ass(cues, out, a.title or os.path.basename(a.input))
    if a.srt:
        write_srt(cues, a.srt)
    rep = dict(stats, **summarize(cues), output=out)
    print(json.dumps(rep, ensure_ascii=False))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
