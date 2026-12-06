"""审校省 token：导出紧凑视图，审校只写改动清单，再一次性套用。

    python review_fixes.py view draft.ass -o view.txt          # 每行 序号|开始|S/T|中文|原文
    python review_fixes.py apply draft.ass fixes.jsonl -o review.ass

fixes.jsonl（n = view.txt 序号）：
    {"n": 12, "zh": "新中文"}                     可带 "orig": 改原文、"style": "Talk"
    {"n": [12, 13], "zh": "整句", "orig": "可省"}  合并相邻条目（原文默认拼接）
    {"n": 14, "drop": true}                       删除
    {"n": 15, "split": [{"zh": "…", "orig": "…", "end": "0:12:03.40"}, {"zh": "…", "orig": "…"}]}
                                                  拆条：各段可给 start/end，不给就按原文长度分时长
    单条或合并行也可带 "start"/"end" 改时间（如延长一闪而过的条目）。
"""
import argparse
import json
import re
import sys

from xlate_chunks import bilingual_parts, zh_text

TAG = re.compile(r"\{[^}]*\}")


def load(p):
    lines = open(p, encoding="utf-8-sig").read().split("\n")
    dia = []
    for k, l in enumerate(lines):
        if not l.startswith("Dialogue:"):
            continue
        f = l.split(",", 9)
        if len(f) == 10 and f[3].strip().lower() in ("title", "note"):
            continue
        dia.append(k)
    return lines, dia


def view(a):
    lines, dia = load(a.ass)
    out = []
    for n, k in enumerate(dia, 1):
        f = lines[k].split(",", 9)
        zh, _, orig = bilingual_parts(f[9])
        zh, orig = (TAG.sub('', part).replace(r"\N", " / ") for part in (zh, orig))
        out.append(f"{n}|{f[1][:10]}|{f[3][:1]}|{zh}|{orig}")
    open(a.o, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{len(out)} 条 → {a.o}")


def sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ts(x):
    h, r = divmod(round(x * 100), 360000)
    m, r = divmod(r, 6000)
    return f"{h}:{m:02d}:{r // 100:02d}.{r % 100:02d}"


def split_cue(f, tag, parts):
    """Split one cue; each part may give start/end, otherwise time is shared by original-text length."""
    t0, t1 = sec(f[1]), sec(f[2])
    weights = [max(len(p["orig"]), 1) for p in parts]
    out, cur = [], t0
    for k, p in enumerate(parts):
        s = sec(p["start"]) if p.get("start") else cur
        e = sec(p["end"]) if p.get("end") else (t1 if k == len(parts) - 1 else
                                                 s + (t1 - s) * weights[k] / sum(weights[k:]))
        if not t0 <= cur <= s < e <= t1:
            sys.exit(f"❌ 拆条时间越界：{f[1]} 第 {k + 1} 段 {ts(s)}–{ts(e)}")
        g = list(f)
        g[1], g[2] = ts(s), ts(e)
        if p.get("style"):
            g[3] = p["style"]
        g[9] = f"{zh_text(p['zh'])}\\N{tag}{zh_text(p['orig'])}"
        out.append(",".join(g))
        cur = e
    return out


def apply(a):
    lines, dia = load(a.ass)
    rows = [json.loads(l) for l in open(a.fixes, encoding="utf-8") if l.strip()]
    kill, seen = set(), set()
    for r in rows:
        ns = r["n"] if isinstance(r["n"], list) else [r["n"]]
        if ns != list(range(ns[0], ns[0] + len(ns))) or seen & set(ns) or not 1 <= ns[0] <= ns[-1] <= len(dia):
            sys.exit(f"❌ 序号非法、不连续或重复：{ns}")
        seen.update(ns)
        if r.get("drop"):
            kill.update(dia[n - 1] for n in ns)
            continue
        fs = [lines[dia[n - 1]].split(",", 9) for n in ns]
        f = fs[0]
        zh, tag, orig = bilingual_parts(f[9])
        if r.get("split"):
            if len(ns) != 1:
                sys.exit(f"拆条只能指定一个序号：{ns}")
            lines[dia[ns[0] - 1]] = "\n".join(split_cue(f, tag, r["split"]))
            continue
        if r.get("orig"):
            orig = zh_text(r["orig"])
        elif len(fs) > 1:
            orig = " ".join(bilingual_parts(g[9])[2] for g in fs)
        f[2] = r.get("end", fs[-1][2])
        f[1] = r.get("start", f[1])
        if r.get("style"):
            f[3] = r["style"]
        if "zh" in r:
            zh = zh_text(r["zh"])
        f[9] = f"{zh}\\N{tag}{orig}"
        lines[dia[ns[0] - 1]] = ",".join(f)
        kill.update(dia[n - 1] for n in ns[1:])
    open(a.o, "w", encoding="utf-8-sig", newline="\n").write("\n".join(l for k, l in enumerate(lines) if k not in kill))
    print(f"套用 {len(rows)} 条改动，删去 {len(kill)} 行 → {a.o}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("view")
    v.add_argument("ass")
    v.add_argument("-o", required=True)
    p = sub.add_parser("apply")
    p.add_argument("ass")
    p.add_argument("fixes")
    p.add_argument("-o", required=True)
    a = ap.parse_args()
    (view if a.cmd == "view" else apply)(a)


if __name__ == "__main__":
    main()
