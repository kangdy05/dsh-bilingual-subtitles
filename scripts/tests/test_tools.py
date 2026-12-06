#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ytclean / make_skeleton / xlate_chunks 离线回归测试（不联网、不需要模型）。

    python scripts/test_tools.py
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import check_ass as C  # noqa: E402
import make_skeleton  # noqa: E402
import xlate_chunks  # noqa: E402
import ytclean  # noqa: E402


def _vts(t):
    return f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{t % 60:06.3f}"


def _rolling_vtt(lines, wps=2.5, gap_before=None, short_cue_at=None):
    gap_before = gap_before or {}
    short_cue_at = short_cue_at or set()
    out, t, prev = ["WEBVTT", "Kind: captions", "Language: en", ""], 0.0, None
    for i, ln in enumerate(lines):
        t += gap_before.get(i, 0.0)
        ws = ln.split()
        if i in short_cue_at:
            dur, body = 0.03, ln
        else:
            dur = max(0.4, len(ws) / wps)
            step = dur / len(ws)
            body = ws[0] + "".join(f"<{_vts(t + k * step)}><c> {w}</c>" for k, w in enumerate(ws) if k > 0)
        out += [f"{_vts(t)} --> {_vts(t + dur)} align:start position:0%", prev if prev is not None else " ", body, ""]
        t += dur
        out += [f"{_vts(t)} --> {_vts(t + 0.01)} align:start position:0%", ln, " ", ""]
        t += 0.01
        prev = ln
    return "\n".join(out) + "\n"


def _words(cues):
    return " ".join(c["text"].replace("\n", " ").replace("- ", "") for c in cues).split()


def _whisper(words):
    return {"words": [{"word": w, "start": s, "end": e} for w, s, e in words]}


# --- ytclean ---

def test_ytclean_basic_and_triple_repeat():
    src = ["Intro line here.", "Na na na.", "Na na na.", "Na na na.",
           "Outro line one.", "Outro line two.", "Outro line three.", "Outro line four."]
    cues, st = ytclean.clean_vtt(_rolling_vtt(src))
    assert cues is not None and st["micro_ratio"] > 0.4
    assert [w.lower().strip(".") for w in _words(cues)].count("na") == 9
    assert all(c["end"] - c["start"] <= ytclean.MAX_DUR + 1e-6 for c in cues)


def test_ytclean_unpunctuated_and_long_pause():
    src = [f"and then we keep talking about rocket engine number {i} without any stop" for i in range(40)]
    cues, _ = ytclean.clean_vtt(_rolling_vtt(src, gap_before={2: 3.0}))
    assert len(cues) > 10
    for c in cues:
        assert c["end"] - c["start"] <= ytclean.MAX_DUR + 1e-6
        assert len(c["lines"]) <= 2 and all(len(x) <= ytclean.MAX_LINE for x in c["lines"])
    assert _words(cues) == " ".join(src).split()


def test_ytclean_short_block_speaker_tags_and_human_reject():
    src = ["So what do you think about the new engine design?", "[music]", ">> Yeah.",
           ">> Quick aside.", "It really is a big step forward.", "That is the plan."]
    vtt = _rolling_vtt(src, short_cue_at={3})
    cues, _ = ytclean.clean_vtt(vtt)
    assert "aside." in _words(cues)
    assert any(c["text"].startswith("- ") for c in cues)
    assert all("[" not in c["text"] and ">>" not in c["text"] for c in cues)
    cues_t, _ = ytclean.clean_vtt(vtt, keep_tags=True)
    assert any("[music]" in c["text"] for c in cues_t)
    human = "WEBVTT\n\n" + "".join(f"{_vts(i * 3)} --> {_vts(i * 3 + 2.5)}\nHuman {i}.\n\n" for i in range(20))
    assert ytclean.clean_vtt(human)[0] is None


def test_ytclean_ass_escape_and_timing():
    src = [f"Line {{brace}} number {i}, with backslash \\ here." for i in range(12)]
    cues, _ = ytclean.clean_vtt(_rolling_vtt(src))
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.ass")
        ytclean.write_ass(cues, p, "t")
        body = Path(p).read_text(encoding="utf-8-sig").split("[Events]")[1]
        assert "{brace}" not in body and "Dialogue:" in body


def test_whisper_transcript_fragments_cjk_and_cap():
    d = _whisper([(" At", 0.0, 0.2), (" 3", 0.2, 0.4), (".20,", 0.4, 0.7), (" a", 0.8, 0.9),
                  (" nine", 1.0, 1.2), ("-story", 1.2, 1.5), (" building.", 1.5, 14.0)])
    ws = ytclean.words_from_transcript(d)
    assert [w["w"] for w in ws] == ["At", "3.20,", "a", "nine-story", "building."]
    assert ws[-1]["end"] <= ws[-1]["t"] + ytclean.WORD_MAX_DUR + 1e-9
    cjk = _whisper([("我们", 0.0, 0.3), ("今天", 0.3, 0.6), ("收割", 0.6, 0.9)])
    assert len(ytclean.words_from_transcript(cjk)) == 3
    native = {"segments": [{"words": [{"word": " Hi.", "start": 0.0, "end": 0.5}]},
                           {"words": [{"word": " Bye.", "start": 3.0, "end": 3.4}]}]}
    assert [w["w"] for w in ytclean.words_from_transcript(native)] == ["Hi.", "Bye."]


# --- make_skeleton ---

def test_make_skeleton_sci_and_concert():
    vtt = ("WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n- Change the part?\n- No.\n\n"
           "00:00:03.500 --> 00:00:06.000\nThis is where a larger engine actually has a big advantage.\n")
    src, cues = make_skeleton.build(vtt)
    assert src == "human" and cues[0]["lines"] == ["- Change the part?", "- No."]
    ass_sci = make_skeleton.render(cues, "t", profile="sci")
    assert "WrapStyle: 2" in ass_sci
    r = C.check(ass_sci, profile=C.load_profile("sci"))
    assert sorted({re.search(r"\[(\w+)\]", x).group(1) for x in r["errors"]}) == ["zh_placeholder"]

    w = _whisper([(" 君", 1.0, 1.4), ("が", 1.4, 1.8), ("好き", 1.8, 2.6)])
    src2, cues2 = make_skeleton.build(json.dumps(w), "asr.json")
    assert src2 == "whisper" and cues2
    ass_c = make_skeleton.render(cues2, "live", profile="concert", orig_tag=r"{\fnNoto Sans CJK JP\fs36}")
    assert "Style: Song," in ass_c and r"{\fnNoto Sans CJK JP\fs36}" in ass_c
    r2 = C.check(ass_c, profile=C.load_profile("concert"))
    assert sorted({re.search(r"\[(\w+)\]", x).group(1) for x in r2["errors"]}) == ["zh_placeholder"]

    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.vtt")
        Path(p).write_text(vtt, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            assert make_skeleton.main([p, "-o", os.path.join(d, "x.ass")]) == 0


# --- xlate_chunks ---

SKEL = """[Script Info]
ScriptType: v4.00+

[V4+ Styles]
Style: Song,Noto Sans CJK SC,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1
Style: Talk,Arial,44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:03.00,Song,,0,0,0,,〔待译〕\\N{\\fnArial\\fs34}The wave was caught.
Dialogue: 0,0:00:03.00,0:00:05.00,Song,,0,0,0,,〔待译〕\\N{\\fnArial\\fs34}generated by the puddle.
"""


def _merge(rows):
    with tempfile.TemporaryDirectory() as d:
        sk = Path(d, "sk.ass")
        sk.write_text(SKEL, encoding="utf-8-sig")
        Path(d, "chunk_01.out.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
        out = Path(d, "o.ass")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = xlate_chunks.main(["merge", str(sk), "-d", d, "-o", str(out)])
        return rc, (out.read_text(encoding="utf-8-sig") if out.exists() else "")


def test_xlate_merge_style_fix_and_note():
    rc, ass = _merge([
        {"i": 0, "zh": "浪被困住了", "style": "Talk"},
        {"i": 1, "zh": "由造波板产生", "orig_fix": "generated by / the paddle."},
        {"note": True, "start": "0:00:01.00", "end": "0:00:05.00", "text": "注：造波板即 paddle"},
    ])
    assert rc == 0
    assert ",Talk,,0,0,0,,浪被困住了\\N{\\fnArial\\fs34}The wave was caught." in ass
    assert "{\\fnArial\\fs34}generated by\\Nthe paddle." in ass
    assert "Dialogue: 1,0:00:01.00,0:00:05.00,Note,,0,0,0,,注：造波板即 paddle" in ass


def test_xlate_merge_validation_and_dialog_ok():
    assert _merge([{"i": 0, "zh": "浪"}])[0] == 1
    assert _merge([{"i": 0, "zh": "浪"}, {"i": 1, "zh": "板"},
                   {"note": True, "start": "0:00:01.00", "end": "0:00:04.00", "text": "无前缀"}])[0] == 1
    en = "- Let's have a look.\\N- Okay."
    assert not xlate_chunks.dialog_ok(en, "- 来看看吧 / - 好")
    assert xlate_chunks.dialog_ok(en, "-来看看吧 / -好")


def test_xlate_split_works_without_english_punctuation():
    lines = [
        "[Script Info]", "ScriptType: v4.00+", "",
        "[V4+ Styles]", "Style: Song,Arial,44,0,0,0,0,0,0,0,0,100,100,0,0,1,3,1,2,90,90,53,1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for i in range(20):
        t0, t1 = i * 5, i * 5 + 3
        lines.append(f"Dialogue: 0,0:{t0 // 60:02d}:{t0 % 60:02d}.00,0:{t1 // 60:02d}:{t1 % 60:02d}.00,Song,,0,0,0,,〔待译〕\\N{{\\fs36}}歌詞{i}")
    with tempfile.TemporaryDirectory() as d:
        sk = Path(d, "ja.ass")
        sk.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
        out_dir = Path(d, "chunks")
        with contextlib.redirect_stdout(io.StringIO()):
            rc = xlate_chunks.main(["split", str(sk), "--parts", "4", "-d", str(out_dir)])
        assert rc == 0
        assert len(list(out_dir.glob("chunk_*.in.jsonl"))) == 4


# --- concert skeleton / chunk ops / merge / drift (BV1Kh4y1o7hK replay lessons) ---

def _seg(text, words):
    return {"text": text, "start": words[0][1], "end": words[-1][2],
            "words": [{"word": w, "start": s, "end": e} for w, s, e in words]}


def test_concert_cues_keep_lyric_lines_flag_and_cap():
    data = {"duration": 60.0, "segments": [
        _seg(" Untertitelung des ZDF", [(" Untertitelung", 0.0, 29.9), (" des", 29.9, 30.0), (" ZDF", 30.0, 30.1)]),
        _seg(" Das geht nie vorbei, bye, bye", [(" Das", 31.0, 31.3), (" geht", 31.3, 31.6), (" nie", 31.6, 31.9),
                                               (" vorbei,", 31.9, 32.6), (" bye,", 33.0, 33.4), (" bye", 33.4, 34.0)]),
        _seg(" Oh oh oh oh oh oh oh", [(" Oh", 35.0 + k, 35.5 + k) for k in range(7)]),
        _seg(" Hey", [(" Hey", 50.0, 59.0)]),
    ]}
    cues = make_skeleton.concert_cues(data)
    texts = [c["lines"][0] for c in cues]
    assert texts[0] == "Untertitelung des ZDF" and cues[0]["flag"] == "?suspect"
    assert cues[0]["start"] >= 29.0                       # degenerate 30 s first word clamped
    assert "Das geht nie vorbei, bye, bye" in texts        # short lyric line not split into fragments
    assert any(c["flag"] == "?loop" and "…" in c["lines"][0] for c in cues)
    assert all(c["end"] - c["start"] <= 7.0 + 1e-6 for c in cues)
    assert all(a["end"] <= b["start"] for a, b in zip(cues, cues[1:]))


def test_skeleton_scope_layout_for_wide_video():
    cues = [{"start": 1.0, "end": 3.0, "lines": ["Hallo"], "flag": "?suspect"}]
    ass = make_skeleton.render(cues, "t", profile="concert", size=(3840, 1600))
    assert "PlayResY: 800" in ass and "Style: Song,Microsoft YaHei,38," in ass and r"{\fs31}Hallo" in ass
    assert ",Song,?suspect," in ass
    assert "PlayResY: 1080" in make_skeleton.render(cues, "t", profile="concert", size=(1920, 1080))


def _chunks(rows_out, skel=SKEL):
    d = tempfile.mkdtemp()
    sk = Path(d, "sk.ass")
    sk.write_text(skel, encoding="utf-8-sig")
    with contextlib.redirect_stdout(io.StringIO()):
        xlate_chunks.main(["split", str(sk), "--parts", "1", "-d", d])
    Path(d, "chunk_01.out.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows_out), encoding="utf-8")
    return d, sk


def test_xlate_drop_split_add_and_log():
    d, sk = _chunks([
        {"i": 0, "drop": True, "why": "幻听"},
        {"i": 1, "split": [{"end": "0:00:04.00", "zh": "由它产生", "orig": "generated by"},
                           {"zh": "造波板", "orig": "the paddle.", "style": "Talk"}]},
        {"add": True, "start": "0:00:06.00", "end": "0:00:08.00", "zh": "补上的一句", "orig": "recovered line"},
    ])
    out, log = Path(d, "o.ass"), Path(d, "log.md")
    with contextlib.redirect_stdout(io.StringIO()):
        assert xlate_chunks.main(["merge", str(sk), "-d", d, "-o", str(out), "--log", str(log)]) == 0
    ass = out.read_text(encoding="utf-8-sig")
    assert "The wave was caught" not in ass
    assert "0:00:03.00,0:00:04.00,Song,,0,0,0,,由它产生" in ass and "0:00:04.00,0:00:05.00,Talk," in ass
    assert "0:00:06.00,0:00:08.00,Song,,0,0,0,,补上的一句" in ass
    assert "幻听" in log.read_text(encoding="utf-8")
    d2, sk2 = _chunks([{"i": 0, "zh": "浪"}, {"i": 1, "split": [{"end": "0:00:09.00", "zh": "甲", "orig": "a"}, {"zh": "乙", "orig": "b"}]}])
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        assert xlate_chunks.main(["merge", str(sk2), "-d", d2, "-o", str(Path(d2, "o.ass"))]) == 1   # split end out of range


def test_xlate_check_reports_chunk_errors_and_orig_fix_stays_one_line():
    d, sk = _chunks([{"i": 0, "zh": "这一行中文写得实在是太长太长太长太长了。", "orig_fix": "The wave was caught in the long flume right there on the day."},
                     {"i": 1, "zh": "由造波板产生"}])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = xlate_chunks.main(["check", str(sk), "-d", d, "--part", "1", "--profile", "concert"])
    assert rc == 1 and "zh_chars" in buf.getvalue() and "final_period" in buf.getvalue()
    assert "orig_lines" not in buf.getvalue()


def test_xlate_merge_fragments_into_one_cue():
    d, sk = _chunks([{"i": [0, 1], "zh": "浪由造波板产生", "style": "Talk"}])
    out = Path(d, "o.ass")
    with contextlib.redirect_stdout(io.StringIO()):
        assert xlate_chunks.main(["merge", str(sk), "-d", d, "-o", str(out)]) == 0
    ass = out.read_text(encoding="utf-8-sig")
    assert ass.count("Dialogue:") == 1
    assert "0:00:01.00,0:00:05.00,Talk,,0,0,0,,浪由造波板产生" in ass and "The wave was caught. generated by the puddle." in ass
    d2, sk2 = _chunks([{"i": [0, 1], "zh": "甲"}, {"i": 1, "zh": "乙"}])
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        assert xlate_chunks.main(["merge", str(sk2), "-d", d2, "-o", str(Path(d2, "o.ass"))]) == 1


def test_check_ass_drift():
    head = SKEL.split("Dialogue:")[0]
    ass = head + "\n".join([
        r"Dialogue: 0,0:00:01.00,0:00:04.00,Song,,0,0,0,,唯独你，换谁都不行\N{\fs31}Das kann ich mit keinem andern",
        r"Dialogue: 0,0:01:01.00,0:01:04.00,Song,,0,0,0,,换谁都不行\N{\fs31}Das kann ich mit keinem Andern!",
        r"Dialogue: 0,0:02:01.00,0:02:04.00,Song,,0,0,0,,[观众接唱]唯独你，换谁都不行\N{\fs31}das kann ich mit keinem andern",
    ]) + "\n"
    msgs = C.drift(ass)
    assert len(msgs) == 1 and "[drift]" in msgs[0] and "Line" in msgs[0]


def test_review_fixes_view_and_apply():
    import argparse
    import review_fixes as R
    d = tempfile.mkdtemp()
    sk = Path(d, "d.ass")
    sk.write_text(SKEL, encoding="utf-8-sig")
    v = Path(d, "v.txt")
    with contextlib.redirect_stdout(io.StringIO()):
        R.view(argparse.Namespace(ass=str(sk), o=str(v)))
    assert v.read_text(encoding="utf-8").startswith("1|0:00:01.00|S|〔待译〕|The wave was caught.")
    fx = Path(d, "f.jsonl")
    fx.write_text(json.dumps({"n": [1, 2], "zh": "浪被造波板激起"}, ensure_ascii=False) + "\n", encoding="utf-8")
    out = Path(d, "o.ass")
    with contextlib.redirect_stdout(io.StringIO()):
        R.apply(argparse.Namespace(ass=str(sk), fixes=str(fx), o=str(out)))
    ass = out.read_text(encoding="utf-8-sig")
    assert "0:00:01.00,0:00:05.00,Song,,0,0,0,,浪被造波板激起\\N{\\fnArial\\fs34}The wave was caught. generated by the puddle." in ass
    assert ass.count("Dialogue:") == SKEL.count("Dialogue:") - 1


def test_concert_dress_colours_titles_and_talk_split():
    import concert_dress
    d = tempfile.mkdtemp()
    src = Path(d, "in.ass")
    src.write_text(SKEL.replace("Style: Song,", "Style: Bilingual,").replace(",Song,", ",Bilingual,"), encoding="utf-8-sig")
    tsv = Path(d, "t.tsv")
    tsv.write_text("0:00:00\t浪\tThe Wave\n", encoding="utf-8")
    out = Path(d, "o.ass")
    with contextlib.redirect_stdout(io.StringIO()):
        concert_dress.main([str(src), "-o", str(out), "--titles", str(tsv), "--talk", "2"])
        concert_dress.main([str(out), "-o", str(out), "--titles", str(tsv)])   # idempotent
    ass = out.read_text(encoding="utf-8-sig")
    assert "Style: Song,Microsoft YaHei,44,&H00C8F0FF," in ass and "Style: Talk,Microsoft YaHei,44,&H00FFFFFF," in ass
    assert ass.count(",Title,,") == 1 and "♪《浪》" in ass and ass.count("Style: Title,") == 1
    assert ",Talk,,0,0,0,,〔待译〕\\N{\\fnArial\\fs34}generated" in ass and "Bilingual" not in ass


def test_review_and_backfill_keep_bilingual_boundary():
    import argparse
    import subprocess
    import review_fixes as R

    src = "WEBVTT\n\n00:00:01.000 --> 00:00:04.000\n- Ready?\n- Yes.\n"
    _, cues = make_skeleton.build(src)
    skel = make_skeleton.render(cues, "t", size=(3840, 1600))
    overlay = r"Dialogue: 1,0:00:01.00,0:00:04.00,Note,,0,0,0,,注：测试" + "\n"
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        sk, old, fixed = (folder / f"{name}.ass" for name in ("skeleton", "old", "fixed"))
        sk.write_text(skel, encoding="utf-8")
        old.write_text(skel.replace(r"-〔待译〕\N-〔待译〕", r"-准备好了吗？\N-好了。") + overlay, encoding="utf-8")
        view, changes = folder / "view.txt", folder / "fixes.jsonl"
        changes.write_text(json.dumps({"n": 1, "zh": "-好了吗？ / -好了。"}), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            R.view(argparse.Namespace(ass=old, o=view))
            R.apply(argparse.Namespace(ass=old, fixes=changes, o=fixed))
        assert view.read_text(encoding="utf-8").strip().endswith("|-准备好了吗？ / -好了。|- Ready? / - Yes.")
        final = fixed.read_text(encoding="utf-8-sig")
        assert r"-好了吗？\N-好了。\N{\fnArial\fs29}- Ready?\N- Yes." in final
        assert final.endswith(overlay) and not C.check(final, profile=C.load_profile("sci"))["errors"]
        subprocess.run([sys.executable, "-B", str(Path(__file__).resolve().parent.parent / "backfill_orig.py"), sk, old, fixed],
                       check=True, capture_output=True)
        final = fixed.read_text(encoding="utf-8-sig")
        assert r"{\fnArial\fs29}- Ready?\N- Yes." in final and final.count("Dialogue:") == 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fails = 0
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        try:
            fn()
            print("PASS", name)
        except Exception as exc:  # noqa: BLE001
            fails += 1
            print("FAIL", name, repr(exc))
    print(f"{len(tests) - fails}/{len(tests)} 通过")
    sys.exit(1 if fails else 0)
