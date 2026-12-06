#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_ass.py / verify_mkv_ass.verify / 范文基线的回归测试。

    python scripts/test_check_ass.py        # 全部通过时退出码 0
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.dirname(HERE)
PLUGIN_ROOT = os.path.dirname(SCRIPTS_DIR)
sys.path.insert(0, SCRIPTS_DIR)
import check_ass as C  # noqa: E402
import verify_mkv_ass as V  # noqa: E402

EXAMPLES = os.path.join(PLUGIN_ROOT, "skills", "bilingual-subtitles", "references", "examples")
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Song,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1
Style: Talk,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1
Style: Note,Microsoft YaHei,34,&H00A8E6FF,&H00A8E6FF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,2,1,8,120,120,40,1
Style: Bilingual,Microsoft YaHei,49,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ev(start, end, style, text, layer=0):
    return f"Dialogue: {layer},0:00:{start},0:00:{end},{style},,0,0,0,,{text}"


def rules(profile, *events):
    r = C.check(HEAD + "\n".join(events) + "\n", profile=C.load_profile(profile))
    pick = lambda xs: sorted({re.search(r"\[(\w+)\]", x).group(1) for x in xs})  # noqa: E731
    return pick(r["errors"]), pick(r["warnings"])


CASES = [
    ("sci 合规单条", "sci", [ev("01.00", "03.00", "Talk", r"这时候，大发动机\N{\fnArial\fs34}This is where a larger engine")], [], []),
    ("sci 英文两行", "sci", [ev("01.00", "04.00", "Talk", r"反而比小发动机更有优势\N{\fnArial\fs34}actually has a big advantage\Nover a small engine.")], [], []),
    ("sci 两人同条", "sci", [ev("01.00", "03.00", "Talk", r"-要换零件吗？\N-不用。\N{\fnArial\fs34}- Change the part?\N- No.")], [], []),
    ("sci 两人同条缺破折号", "sci", [ev("01.00", "03.00", "Talk", r"要换零件吗？\N不用。\N{\fnArial\fs34}- Change the part?\N- No.")], ["zh_lines"], []),
    ("sci 半角按 0.5 计", "sci", [ev("01.00", "04.00", "Talk", r"马自达RX-7的转子发动机很特别\N{\fnArial\fs34}the Mazda RX-7 rotary")], [], []),
    ("sci 17 字只警告", "sci", [ev("01.00", "03.00", "Talk", r"称公司从未为他的发明给过合理报酬，\N{\fnArial\fs34}for never properly compensating him")], [], ["zh_chars_soft"]),
    ("sci 19 字报错", "sci", [ev("01.00", "04.00", "Talk", r"称公司从未为他的发明给过任何合理报酬，\N{\fnArial\fs34}for never properly compensating him")], ["zh_chars"], []),
    ("sci 不限制语速", "sci", [ev("01.00", "02.00", "Talk", r"大约五个月后安迪在一场\N{\fnArial\fs34}Around five months later")], [], []),
    ("sci 闪屏", "sci", [ev("01.00", "01.30", "Talk", r"好\N{\fnArial\fs34}OK")], ["duration"], []),
    ("sci 15 秒", "sci", [ev("01.00", "16.00", "Talk", r"好\N{\fnArial\fs34}OK")], ["duration"], []),
    ("sci 英文三行", "sci", [ev("01.00", "06.00", "Talk", r"一句话\N{\fnArial\fs34}a\Nb\Nc")], ["orig_lines"], []),
    ("sci 英文超 42", "sci", [ev("01.00", "06.00", "Talk", r"一句话\N{\fnArial\fs34}" + "x" * 43)], ["orig_chars"], []),
    ("sci LaTeX", "sci", [ev("01.00", "04.00", "Talk", r"当$r = 1$时\N{\fnArial\fs34}when r equals one")], ["zh_latex"], []),
    ("sci 半角分号括号", "sci", [ev("01.00", "04.00", "Talk", r"你好;世界(测试)\N{\fnArial\fs34}Hello")], ["zh_halfwidth"], []),
    ("sci 小数点不误报", "sci", [ev("01.00", "04.00", "Talk", r"直径3.5毫米\N{\fnArial\fs34}3.5 millimeters")], [], []),
    ("sci 占位未译", "sci", [ev("01.00", "04.00", "Talk", r"〔待译〕\N{\fnArial\fs34}Hello")], ["zh_placeholder"], []),
    ("sci 未定义样式", "sci", [ev("01.00", "04.00", "Foo", r"你好\N{\fnArial\fs34}Hello")], ["style_undefined", "style_unprofiled"], []),
    ("sci 档案外样式", "sci", [ev("01.00", "04.00", "Song", r"你好\N{\fnArial\fs34}Hello")], ["style_unprofiled"], []),
    ("屏注与对白重叠合法", "sci", [ev("01.00", "03.00", "Talk", r"你好\N{\fnArial\fs34}Hello"),
                           ev("01.50", "05.00", "Note", "注：示例屏注", 1)], [], []),
    ("屏注缺身份", "sci", [ev("01.00", "05.00", "Note", "示例屏注", 1)], ["note_prefix"], []),
    ("屏注太短", "sci", [ev("01.00", "02.00", "Note", "注：示例", 1)], ["duration"], []),
    ("屏注三行", "sci", [ev("01.00", "09.00", "Note", r"注：一\N二\N三", 1)], ["note_lines"], []),
    ("对白互相重叠", "sci", [ev("01.00", "03.00", "Talk", r"你好\N{\fnArial\fs34}Hello"),
                         ev("02.00", "04.00", "Talk", r"再见\N{\fnArial\fs34}Bye")], ["timing"], []),
    ("concert 合规", "concert", [ev("01.00", "04.00", "Song", r"你就是奇迹\N{\fs38}Du bist ein Phänomen")], [], []),
    ("concert 缺 \\N", "concert", [ev("01.00", "04.00", "Song", r"对！{\fs38}Yes!")], ["structure"], []),
    ("concert 歌词句号", "concert", [ev("01.00", "04.00", "Song", r"你就是奇迹。\N{\fs38}Du bist ein Phänomen")], ["final_period"], []),
    ("concert 口播可句号", "concert", [ev("01.00", "04.00", "Talk", r"谢谢大家。\N{\fs38}Danke")], [], []),
    ("concert 不限制语速", "concert", [ev("01.00", "02.00", "Talk", r"谢谢大家太不可思议了\N{\fs38}Danke")], [], []),
    ("concert 小写 \\n 不算硬换行", "concert", [ev("01.00", "04.00", "Talk", r"谢谢\n{\fs38}Danke")], ["structure"], []),
    ("concert 样式名大小写不敏感", "concert", [ev("01.00", "04.00", "talk", r"谢谢大家。\N{\fs38}Danke")], [], []),
    ("sci \\fscx 不当原文起点", "sci", [ev("01.00", "04.00", "Talk", r"中\N{\fscx80}中文二\N{\fnArial\fs34}English")], ["zh_lines"], []),
    ("sci 两人同条中文 - 后带空格", "sci", [ev("01.00", "03.00", "Talk", r"- 要换零件吗？\N- 不用。\N{\fnArial\fs34}- Change the part?\N- No.")], ["zh_lines"], []),
    ("concert 单样式 19 字只警告", "concert", [ev("01.00", "05.00", "Bilingual", r"谢谢大家，太不可思议了，让我先缓一缓吧\N{\fs38}Danke")], [], ["zh_chars_soft"]),
    ("concert 单样式 21 字报错", "concert", [ev("01.00", "05.00", "Bilingual", r"谢谢大家，太不可思议了，让我先缓一缓吧好吗\N{\fs38}Danke")], ["zh_chars"], []),
]

BASELINE = {
    ("concert", "demo_ZH-JA.ass"): (0, 0),
    ("sci", "sci_demo_EN.ass"): (0, 0),
}

SMELL_CASES = [
    ("smell 黑名单报错", "concert", [ev("01.00", "04.00", "Talk", r"亲爱的们，欢迎来到今晚！\N{\fs38}Ihr Lieben")], ["smell_blacklist"], []),
    ("smell 尾置倒装告警", "concert", [ev("01.00", "04.00", "Song", r"一路向前，当风向转变\N{\fs38}Immer weiter, wenn der Wind dreht")], [], ["smell_inverted"]),
    ("smell 欧化主语告警", "concert", [ev("01.00", "04.00", "Song", r"我的渴望永远不会失去你\N{\fs38}Meine Sehnsucht wird dich nie verlieren")], [], ["smell_euro_subj"]),
    ("smell 口播艺术家告警", "concert", [ev("01.00", "04.00", "Talk", r"他是位很棒的艺术家。\N{\fs38}Er ist ein toller Künstler.")], [], ["smell_ai_filler"]),
    ("smell 去欧化精翻全过", "concert", [ev("01.00", "04.00", "Song", r"这份眷恋，永不让你走散\N{\fs38}Meine Sehnsucht wird dich nie verlieren")], [], []),
    ("smell 科普黑名单报错", "sci", [ev("01.00", "04.00", "Talk", r"这设计简直是神来之笔\N{\fnArial\fs34}This design is brilliant")], ["smell_blacklist"], []),
    ("smell 科普禁止封神", "sci", [ev("01.00", "04.00", "Talk", r"这设计封神了\N{\fs34}This design is brilliant")], ["smell_blacklist"], []),
]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fails = []
    for name, profile, events, want_e, want_w in CASES:
        got_e, got_w = rules(profile, *events)
        if (got_e, got_w) != (sorted(want_e), sorted(want_w)):
            fails.append(f"{name}: 期望 E{sorted(want_e)} W{sorted(want_w)}，实际 E{got_e} W{got_w}")
    for (profile, f), want in BASELINE.items():
        txt = open(os.path.join(EXAMPLES, f), encoding="utf-8-sig").read()
        r = C.check(txt, profile=C.load_profile(profile))
        got = (len(r["errors"]), len(r["warnings"]))
        if got != want:
            fails.append(f"基线 {f}: 期望 E{want[0]} W{want[1]}，实际 E{got[0]} W{got[1]}")
        dr = C.drift(txt)
        se, sw = C.smell(txt, profile)
        if dr or se or sw:
            fails.append(f"基线 {f} 漂移/翻译腔回归: drift={len(dr)} smell=E{len(se)}/W{len(sw)}")
    # verify：Note 与对白重叠、MKV 按时间重排后仍判一致
    ref = [(100, 300, "Talk", r"你好\N{\fs34}Hello"), (400, 600, "Talk", r"再见\N{\fs34}Bye"), (150, 700, "Note", "注：示例")]
    if V.verify(ref, sorted(ref, key=lambda e: e[0])):
        fails.append("verify: Note 与对白重叠被误报")
    if not V.verify(ref, [ref[0], ref[2], (400, 600, "Talk", r"再见\N{\fs34}Bye!")]):
        fails.append("verify: 文本差异未报出")
    same = [(0, 300, "Talk", r"中\NEN"), (0, 300, "Note", "注：甲"), (0, 300, "Title", "♪乙")]
    if V.verify(same, same[::-1]):
        fails.append("verify: 同起止时间的 Note/对白换序被误报")

    for name, profile, events, want_e, want_w in SMELL_CASES:
        se, sw = C.smell(HEAD + "\n".join(events) + "\n", profile)
        pick = lambda xs: sorted({re.search(r"\[(\w+)\]", x).group(1) for x in xs})  # noqa: E731
        got_e, got_w = pick(se), pick(sw)
        if (got_e, got_w) != (sorted(want_e), sorted(want_w)):
            fails.append(f"{name}: 期望 E{sorted(want_e)} W{sorted(want_w)}，实际 E{got_e} W{got_w}")

    total = len(CASES) + len(BASELINE) + len(SMELL_CASES) + 3
    print(f"{total - len(fails)}/{total} 通过")
    for x in fails:
        print(" FAIL", x)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
