#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""长片分段翻译：底稿 ASS → 每段 JSONL → 译者回填 → 段内自检 → 严格合回 ASS。

拆包（每段约 150–250 条；2 小时演唱会 ≈ 8 段）：
    python xlate_chunks.py split skeleton.ass --parts 8 -d chunks
    python xlate_chunks.py split skeleton.ass --at 0:17:40,0:33:15,0:50:00 -d chunks   # 按歌曲边界切（推荐）
  输入行：{"i", "start", "end", "style", "orig", "flag"?}；flag=?suspect/?loop 是底稿标出的疑似 ASR 套话/循环。

译者回填 chunk_NN.out.jsonl（每条输入都要被覆盖一次：单独译、合并、拆分或删除；顺序不限）：
    {"i": 12, "zh": "中文"}                                          # 必填
    {"i": 12, "zh": "…", "style": "Talk"}                            # 切换 Song / Talk
    {"i": 12, "zh": "…", "orig_fix": "改后原文"}                      # 修正原文听写错（兼容 en_fix）
    {"i": [15, 16, 17], "zh": "整句中文", "orig": "整句原文（可省，默认拼接）"}  # 合并：把碎句并成一整句（连续序号）
    {"i": 13, "drop": true, "why": "间奏幻听 Untertitel"}             # 删除：ASR 幻听/套话/重叠重复
    {"i": 14, "split": [{"end": "0:12:03.40", "zh": "…", "orig": "…"}, {"zh": "…", "orig": "…", "style": "Talk"}]}
                                                                      # 拆条：前几段写结束时间，末段沿用原 end
    {"add": true, "start": "1:55:14.00", "end": "1:55:21.00", "zh": "…", "orig": "…", "style": "Song"}
                                                                      # 补条：复跑 ASR 找回的漏句（不占 i）
    {"i": 13, "zh": "-来看看吧 / -好"}                                # 两人同条用 / 分行
    {"note": true, "start": "0:01:02.00", "end": "0:01:08.00", "text": "注：…"}   # 可选屏注

段内自检（译者交稿前跑，0 错误才交）：
    python xlate_chunks.py check skeleton.ass -d chunks --part 3 --profile concert
  套用 check_ass 的机械与翻译腔检查；concert 档额外提示副歌漂移。

合包：
    python xlate_chunks.py merge skeleton.ass -d chunks -o draft.bilingual.ass [--log merge.md]
  每条恰好回填一次、中文非空、拆条时间合法；否则退出码 1。--log 记下改原文/删除/拆条/补条清单，供交付说明引用。
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_ass  # noqa: E402
import ytclean  # noqa: E402

DLG = re.compile(r"^Dialogue:\s*(\d+),([^,]+),([^,]+),([^,]*),([^,]*),([^,]*),([^,]*),([^,]*),([^,]*),(.*)$")
ORIG = re.compile(r"\\N(\{[^}]*\\(?:fs\d|fn[^\\}])[^}]*\})")
SENT_END = re.compile(r"[.?!。？！][\"'”’)\]]?$")


def ts2s(t):
    h, m, s = t.strip().split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def bilingual_parts(text):
    boundary = ORIG.search(text)
    if boundary:
        return text[:boundary.start()], boundary.group(1), text[boundary.end():]
    if text.count(r"\N") == 1:
        zh, orig = text.split(r"\N", 1)
        return zh, "", orig
    raise ValueError(r"找不到中文与原文分隔 \N；多行对白的原文首行须有字体或字号标签")


def read_ass(path):
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    events = []
    for n, ln in enumerate(lines):
        m = DLG.match(ln)
        if m and m.group(4).strip().lower() not in ("note", "title"):
            try:
                zh, tag, orig = bilingual_parts(m.group(10))
            except ValueError as exc:
                sys.exit(f"第 {n + 1} 行：{exc}")
            events.append({"line": n, "start": m.group(2), "end": m.group(3), "style": m.group(4).strip(),
                           "name": m.group(5).strip(), "zh": zh, "tag": tag, "orig": orig})
    return lines, events


def split(a):
    _, ev = read_ass(a.ass)
    if not ev:
        sys.exit("❌ 底稿中没有对白条目")
    total = ts2s(ev[-1]["end"])
    cuts, k = [], 1
    if a.at:  # cut at song boundaries: each time starts a new chunk
        for t in sorted(ts2s(x.strip()) for x in a.at.split(",")):
            i = next((n for n, e in enumerate(ev) if ts2s(e["start"]) >= t), len(ev))
            if 0 < i < len(ev) and (not cuts or i > cuts[-1]):
                cuts.append(i)
    for i, e in enumerate(ev[:-1]):
        if a.at or len(cuts) >= a.parts - 1:
            break
        target = total * k / a.parts
        end_t = ts2s(e["end"])
        if end_t < target:
            continue
        nxt_gap = ts2s(ev[i + 1]["start"]) - end_t
        if SENT_END.search(e["orig"].strip()) or nxt_gap >= 1.5 or end_t >= target + 30.0:
            cuts.append(i + 1)
            k += 1
    bounds = [0] + cuts + [len(ev)]
    d = Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    for p in range(len(bounds) - 1):
        with open(d / f"chunk_{p + 1:02d}.in.jsonl", "w", encoding="utf-8") as f:
            for i in range(bounds[p], bounds[p + 1]):
                e = ev[i]
                row = {"i": i, "start": e["start"], "end": e["end"], "style": e["style"],
                       "orig": e["orig"].replace("\\N", " / ")}
                if e["name"].startswith("?"):
                    row["flag"] = e["name"]
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"chunk_{p + 1:02d}: 条目 {bounds[p]}–{bounds[p + 1] - 1}，{ev[bounds[p]]['start']} → {ev[bounds[p + 1] - 1]['end']}")
    return 0


def dialog_ok(orig, zh):
    """两人同条（原文 ≥2 行且每行以 - 开头）：中文也要同样行数、每行以 - 开头（不加空格）。"""
    lines = [x.strip() for x in orig.split("\\N")]
    if len(lines) < 2 or not all(x.startswith("-") for x in lines):
        return True
    zl = [x.strip() for x in zh.replace("\\N", " / ").split(" / ")]
    return len(zl) == len(lines) and all(re.match(r"^-[^\s-]", x) for x in zl)


def orig_text(fix, wrap=False):
    """Explicit " / " splits lines; auto-wrap only when the source cue was already multi-line (sci 2-line English)."""
    parts = [x.strip() for x in fix.split(" / ")] if " / " in fix else (ytclean.wrap(fix.strip()) if wrap else [fix.strip()])
    return "\\N".join(ytclean._ass_escape(x) for x in parts)


def zh_text(z):
    return "\\N".join(x.strip() for x in str(z).strip().split(" / "))


def read_rows(files):
    rows, problems = [], []
    for f in files:
        for n, raw in enumerate(f.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not raw.strip():
                continue
            try:
                rows.append((f"{f.name}:{n}", json.loads(raw)))
            except json.JSONDecodeError as exc:
                problems.append(f"{f.name}:{n} 不是合法 JSON（{exc}）")
    return rows, problems


def apply(lines, ev, rows, scope):
    """Translator rows → (events sorted by time, notes, log, problems). `scope`: indices that must be answered."""
    got, notes, adds, problems = {}, [], [], []
    for where, r in rows:
        if r.get("note"):
            if not re.match(r"^(注：|译者：)", r.get("text", "")):
                problems.append(f"{where} 屏注须以“注：”或“译者：”开头")
            notes.append(r)
            continue
        if r.get("add"):
            if not (str(r.get("zh", "")).strip() and str(r.get("orig", "")).strip()):
                problems.append(f"{where} 补条须有 zh 与 orig")
            elif not ts2s(r["start"]) < ts2s(r["end"]):
                problems.append(f"{where} 补条时间无效")
            else:
                adds.append(r)
            continue
        i = r.get("i")
        if isinstance(i, list):
            ids = sorted(i)
            if (len(ids) < 2 or not all(isinstance(x, int) and 0 <= x < len(ev) for x in ids)
                    or ids != list(range(ids[0], ids[-1] + 1))):
                problems.append(f"{where} 合并序号须为 ≥2 个连续有效序号：{i}")
            elif any(x in got for x in ids):
                problems.append(f"{where} 合并序号与其他回填重复：{i}")
            elif not str(r.get("zh", "")).strip():
                problems.append(f"{where} 合并条中文为空")
            else:
                for x in ids[1:]:
                    got[x] = {"merged_into": ids[0]}
                got[ids[0]] = {**r, "i": ids[0], "merge": ids}
            continue
        if not isinstance(i, int) or not 0 <= i < len(ev):
            problems.append(f"{where} 序号无效：{i}")
        elif i in got:
            problems.append(f"{where} 序号 {i} 重复回填")
        elif r.get("drop"):
            got[i] = r
        elif r.get("split"):
            parts, cur, e0, ok = r["split"], ts2s(ev[i]["start"]), ts2s(ev[i]["end"]), True
            for k, p in enumerate(parts):
                end = ts2s(p["end"]) if k < len(parts) - 1 else e0
                if not (cur < end <= e0 + 0.01) or not str(p.get("zh", "")).strip() or not str(p.get("orig", "")).strip():
                    problems.append(f"{where} 序号 {i} 拆条第 {k + 1} 段时间或文本无效")
                    ok = False
                cur = end
            if ok:
                got[i] = r
        elif not str(r.get("zh", "")).strip():
            problems.append(f"{where} 序号 {i} 中文为空")
        elif not dialog_ok(ev[i]["orig"], str(r["zh"])):
            problems.append(f"{where} 序号 {i} 原文是两人同条（行首 -），中文须同样分行、每行以 - 开头（用 / 分行）")
        else:
            got[i] = r
    missing = sorted(scope - set(got))
    if missing:
        problems.append(f"缺译 {len(missing)} 条：{missing[:20]}")
    out, log = [], {"orig_fix": [], "merge": [], "drop": [], "split": [], "add": []}
    for i in sorted(got):
        e, r = ev[i], got[i]
        m = DLG.match(lines[e["line"]])
        base = [m.group(k) for k in range(1, 10)]
        if base[4].startswith("?"):
            base[4] = ""                       # clear ?suspect / ?loop markers
        if "merged_into" in r:
            continue
        if r.get("merge"):
            last = ev[r["merge"][-1]]
            base[2] = last["end"]
            orig = orig_text(r["orig"]) if r.get("orig") else " ".join(ev[x]["orig"] for x in r["merge"])
            if r.get("style"):
                base[3] = str(r["style"]).strip()
            out.append((ts2s(e["start"]), base, zh_text(r["zh"]), e["tag"], orig))
            log["merge"].append((e["start"], len(r["merge"])))
            continue
        if r.get("drop"):
            log["drop"].append((e["start"], e["orig"], r.get("why", r.get("basis", ""))))
            continue
        if r.get("split"):
            cur = ts2s(e["start"])
            for k, p in enumerate(r["split"]):
                end = ts2s(p["end"]) if k < len(r["split"]) - 1 else ts2s(e["end"])
                f = base[:]
                f[1], f[2] = ytclean._ass_ts(cur), ytclean._ass_ts(end)
                if p.get("style"):
                    f[3] = str(p["style"]).strip()
                out.append((cur, f, zh_text(p["zh"]), e["tag"], orig_text(p["orig"])))
                cur = end
            log["split"].append((e["start"], e["orig"], " / ".join(p["orig"] for p in r["split"])))
            continue
        orig = e["orig"]
        fix = r.get("orig_fix") or r.get("en_fix")
        if fix:
            new = orig_text(fix, "\\N" in orig)
            if new.replace("\\N", " ") != orig.replace("\\N", " "):
                log["orig_fix"].append((e["start"], orig.replace("\\N", " "), new.replace("\\N", " "), r.get("basis", "")))
            orig = new
        if r.get("style"):
            base[3] = str(r["style"]).strip()
        out.append((ts2s(e["start"]), base, zh_text(r["zh"]), e["tag"], orig))
    tag = ev[0]["tag"] if ev else ""
    for r in adds:
        f = ["0", r["start"], r["end"], str(r.get("style", "Song")), "", "0", "0", "0", ""]
        out.append((ts2s(r["start"]), f, zh_text(r["zh"]), tag, orig_text(r["orig"])))
        log["add"].append((r["start"], r["orig"]))
    out.sort(key=lambda x: x[0])
    return out, notes, log, problems


def render(lines, out, notes):
    first = next((n for n, ln in enumerate(lines) if DLG.match(ln)), len(lines))
    body = [f"Dialogue: {','.join(f)},{zh}\\N{tag}{orig}" for _, f, zh, tag, orig in out]
    body += [f"Dialogue: 1,{r['start']},{r['end']},Note,,0,0,0,,{r['text']}" for r in sorted(notes, key=lambda x: ts2s(x["start"]))]
    return "\n".join(lines[:first] + body) + "\n"


def write_log(path, log):
    md = ["## 原文勘误", "", "| 时间 | 原 | 改 | 依据 |", "|---|---|---|---|"]
    md += [f"| {t} | {o} | {n} | {b} |" for t, o, n, b in log["orig_fix"]]
    md += ["", "## 删除（ASR 幻听/重复）", "", "| 时间 | 原 | 原因 |", "|---|---|---|"]
    md += [f"| {t} | {o} | {w} |" for t, o, w in log["drop"]]
    md += ["", "## 拆条", ""] + [f"- {t} {o} → {n}" for t, o, n in log["split"]]
    md += ["", "## 补条", ""] + [f"- {t} {o}" for t, o in log["add"]]
    Path(path).write_text("\n".join(md) + "\n", encoding="utf-8")


def merge(a):
    lines, ev = read_ass(a.ass)
    rows, problems = read_rows(sorted(Path(a.dir).glob("chunk_*.out.jsonl")))
    out, notes, log, p2 = apply(lines, ev, rows, set(range(len(ev))))
    problems += p2
    if problems:
        print("❌ 合包失败：\n  " + "\n  ".join(problems[:50]), file=sys.stderr)
        return 1
    Path(a.output).write_text(render(lines, out, notes), encoding="utf-8-sig")
    if a.log:
        write_log(a.log, log)
    print(json.dumps({"output": a.output, "skeleton_cues": len(ev), "cues": len(out), "notes": len(notes),
                      **{k: len(v) for k, v in log.items()},
                      "drift": len(check_ass.drift(render(lines, out, notes)))}, ensure_ascii=False))
    return 0


def check(a):
    lines, ev = read_ass(a.ass)
    d = Path(a.dir)
    parts = [a.part] if a.part else sorted(int(p.name[6:8]) for p in d.glob("chunk_*.in.jsonl"))
    rc = 0
    for p in parts:
        inp, outp = d / f"chunk_{p:02d}.in.jsonl", d / f"chunk_{p:02d}.out.jsonl"
        scope = {json.loads(x)["i"] for x in inp.read_text(encoding="utf-8").splitlines() if x.strip()}
        if not outp.exists():
            print(f"chunk_{p:02d}: ❌ 缺 {outp.name}")
            rc = 1
            continue
        rows, problems = read_rows([outp])
        out, notes, log, p2 = apply(lines, ev, rows, scope)
        problems += p2
        text = render(lines, out, notes)
        r = check_ass.check(text, None, check_ass.load_profile(a.profile))
        sm_err, sm_warn = check_ass.smell(text, a.profile)
        errs, warns = problems + r["errors"] + sm_err, r["warnings"] + sm_warn
        if a.profile == "concert":
            warns += check_ass.drift(text)
        print(f"chunk_{p:02d}: {len(out)} 条（并 {len(log['merge'])} 删 {len(log['drop'])} 拆 {len(log['split'])} 补 {len(log['add'])} "
              f"改原文 {len(log['orig_fix'])}）— 错误 {len(errs)}，警告 {len(warns)}")
        for x in errs[:40]:
            print("  E", x)
        for x in warns[:40]:
            print("  W", x)
        rc |= bool(errs)
    return int(rc)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split")
    s.add_argument("ass")
    s.add_argument("--parts", type=int, default=4)
    s.add_argument("--at", help="按歌曲边界切：逗号分隔的片内时间，每个时间开启新一段（如 0:17:40,0:33:15），给了就忽略 --parts")
    s.add_argument("-d", "--dir", default="chunks")
    m = sub.add_parser("merge")
    m.add_argument("ass")
    m.add_argument("-d", "--dir", default="chunks")
    m.add_argument("-o", "--output", required=True)
    m.add_argument("--log", help="写改原文/删除/拆条/补条清单（Markdown）")
    c = sub.add_parser("check")
    c.add_argument("ass")
    c.add_argument("-d", "--dir", default="chunks")
    c.add_argument("--part", type=int, help="只查第 N 段（默认全部已交段）")
    c.add_argument("--profile", default="concert")
    a = ap.parse_args(argv)
    return {"split": split, "merge": merge, "check": check}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
