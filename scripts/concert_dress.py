"""演唱会成品“着装”：歌词/串场分色、每首歌开头挂歌名卡、统一字体。

    python concert_dress.py in.ass -o out.ass --titles titles.tsv [--talk 12-40,88-95] [--font "Microsoft YaHei"]

- Song 中文改浅暖白（&H00C8F0FF），Talk 保持纯白，一眼分清唱与说。
- 新增 Title 样式（顶部居中、琥珀色、主字号 ×0.8）；titles.tsv 每行 `片内时间<TAB>中文名<TAB>原名`，
  歌名卡贴到该时间后第一条对白的开头，显示 5 秒，文本为 `♪《中文名》\\N{\\fsN}原名`（中文名留空则只显示原名）。
- --talk：单样式模板（如 Bilingual）按 Dialogue 序号区间拆出 Talk，其余改名 Song。
- --font：替换 Song/Talk/Note/Title 的字体（默认 Microsoft YaHei，Windows 自带；其他系统会回退到本机中文字体）。
重复运行是幂等的：已有的 Title 行会先清掉再重贴。
"""
import argparse
import re
import sys

SONG_COLOUR, TITLE_COLOUR = "&H00C8F0FF", "&H0066CCFF"
V4_FORMAT = ("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
             "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
             "MarginL, MarginR, MarginV, Encoding")


def sec(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ts(x):
    h, r = divmod(round(x * 100), 360000)
    m, r = divmod(r, 6000)
    return f"{h}:{m:02d}:{r // 100:02d}.{r % 100:02d}"


def ranges(spec):
    out = set()
    for part in filter(None, (p.strip() for p in (spec or "").split(","))):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ass")
    ap.add_argument("-o", required=True)
    ap.add_argument("--titles", help="歌名表 TSV：时间<TAB>中文名<TAB>原名")
    ap.add_argument("--talk", help="单样式模板：属于串场的 Dialogue 序号区间，如 1-12,40-55")
    ap.add_argument("--font", default="Microsoft YaHei")
    a = ap.parse_args(argv)

    lines = [l for l in open(a.ass, encoding="utf-8-sig").read().split("\n") if not l.startswith("Dialogue: 1,") or ",Title," not in l]
    fmt = next((l for l in lines if l.startswith("Format:") and "Fontname" in l), V4_FORMAT)
    cols = [c.strip() for c in fmt.split(":", 1)[1].split(",")]
    ci = {c: k for k, c in enumerate(cols)}
    talk = ranges(a.talk)
    styles = {}
    for k, l in enumerate(lines):
        if not l.startswith("Style:"):
            continue
        f = [x.strip() for x in l.split(":", 1)[1].split(",")]
        if f[0] == "Bilingual" and talk:
            f[0] = "Song"
            styles["Talk"] = list(f)
            styles["Talk"][0] = "Talk"
        if f[0] in ("Song", "Talk", "Note", "Title"):
            f[ci["Fontname"]] = a.font
        if f[0] == "Song":
            f[ci["PrimaryColour"]] = SONG_COLOUR
        styles[f[0]] = f
        lines[k] = None
    if "Song" not in styles:
        sys.exit("❌ 没有 Song 样式；单样式模板请用 --talk 拆分")
    talk_style = styles.setdefault("Talk", list(styles["Song"]))
    talk_style[0], talk_style[ci["PrimaryColour"]] = "Talk", "&H00FFFFFF"
    song = styles["Song"]
    title = list(song)
    size = float(song[ci["Fontsize"]])
    title[0], title[ci["PrimaryColour"]], title[ci["SecondaryColour"]] = "Title", TITLE_COLOUR, TITLE_COLOUR
    title[ci["Fontsize"]] = f"{round(size * 0.8):g}"
    title[ci["Alignment"]] = "8"
    styles["Title"] = title
    first = next(k for k, l in enumerate(lines) if l is None)
    lines[first] = "\n".join("Style: " + ",".join(styles[n]) for n in ("Song", "Talk", "Note", "Title") if n in styles) + \
        "".join("\nStyle: " + ",".join(v) for n, v in styles.items() if n not in ("Song", "Talk", "Note", "Title"))
    lines = [l for l in lines if l is not None]

    dia = [k for k, l in enumerate(lines) if l.startswith("Dialogue:")]
    if talk:
        for n, k in enumerate(dia, 1):
            f = lines[k].split(",", 9)
            if f[3] == "Bilingual":
                f[3] = "Talk" if n in talk else "Song"
                lines[k] = ",".join(f)
    starts = [(sec(lines[k].split(",", 9)[1]), k) for k in dia]
    orig_fs = round(size * 0.8 * 0.8)
    added = []
    if a.titles:
        for row in open(a.titles, encoding="utf-8"):
            if not row.strip() or row.startswith("#"):
                continue
            t, zh, orig = (row.rstrip("\n").split("\t") + ["", ""])[:3]
            s = next((x for x, _ in starts if x >= sec(t) - 2), None)
            if s is None:
                continue
            text = f"♪《{zh}》\\N{{\\fs{orig_fs}}}{orig}" if zh else f"♪ {orig}"
            added.append(f"Dialogue: 1,{ts(s)},{ts(s + 5)},Title,,0,0,0,,{text}")
    lines += added
    body = [l for l in lines if l.startswith("Dialogue:")]
    body.sort(key=lambda l: sec(l.split(",", 9)[1]))
    head = [l for l in lines if not l.startswith("Dialogue:")]
    while head and not head[-1].strip():
        head.pop()
    open(a.o, "w", encoding="utf-8-sig", newline="\n").write("\n".join(head + body) + "\n")
    print(f"歌名卡 {len(added)} 张；Talk 拆分 {len(talk)} 条；字体 {a.font} → {a.o}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
