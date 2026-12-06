"""Backfill the new (merged) skeleton with the already-researched German + Song/Talk style of the old delivery.

Each old cue goes to the skeleton cue it overlaps most; old cues overlapping none (gap re-ASR finds) become new cues;
skeleton cues that received nothing (the old run dropped them) keep ASR text and get Name ?old_drop.
返工用：旧稿切得碎但原文已校过时，按新切分重出底稿后用它回填原文，省掉资料员。
usage: backfill_orig.py skeleton.ass old.ass out.ass
"""
import sys

from xlate_chunks import bilingual_parts

sys.stdout.reconfigure(encoding="utf-8")


def sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ts(x):
    h, r = divmod(round(x * 100), 360000)
    m, r = divmod(r, 6000)
    return f"{h}:{m:02d}:{r // 100:02d}.{r % 100:02d}"


def load(p):
    head, rows = [], []
    for l in open(p, encoding="utf-8-sig"):
        if l.startswith("Dialogue:"):
            f = l.rstrip("\n").split(",", 9)
            if f[3].strip().lower() in ("title", "note"):
                continue
            _, tag, orig = bilingual_parts(f[9])
            rows.append(dict(s=sec(f[1]), e=sec(f[2]), style=f[3], tag=tag, orig=orig))
        else:
            head.append(l)
    return head, rows


head, sk = load(sys.argv[1])
_, old = load(sys.argv[2])
for c in sk:
    c["old"] = []
orphans = []
for o in old:
    best, bov = None, 0.0
    for c in sk:
        if c["s"] > o["e"]:
            break
        ov = min(c["e"], o["e"]) - max(c["s"], o["s"])
        if ov > bov:
            best, bov = c, ov
    (best["old"].append(o) if best else orphans.append(o))

out = []
for c in sk:
    if c["old"]:
        st = [o["style"] for o in c["old"]]
        out.append(dict(s=c["s"], e=c["e"], style=max(st, key=st.count), name="", tag=c["tag"],
                        orig=" ".join(o["orig"] for o in c["old"])))
    else:
        out.append(dict(c, name="?old_drop"))
for o in orphans:
    out.append(dict(o, name="?gap"))
out.sort(key=lambda c: c["s"])
with open(sys.argv[3], "w", encoding="utf-8-sig", newline="\n") as w:
    w.writelines(head)
    for c in out:
        w.write(f"Dialogue: 0,{ts(c['s'])},{ts(c['e'])},{c['style']},{c['name']},0,0,0,,〔待译〕\\N{c['tag']}{c['orig']}\n")
print(f"cues {len(out)}; filled {sum(1 for c in sk if c['old'])}; old_drop {sum(1 for c in sk if not c['old'])}; gap {len(orphans)}")
multi = [c for c in sk if len(c["old"]) > 1]
print(f"skeleton cues fed by >1 old cue: {len(multi)}")
