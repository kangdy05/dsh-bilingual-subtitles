#!/usr/bin/env python3
"""Offline regression tests for subtitle selection and Bilibili publishing."""
from argparse import Namespace
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import bili as B
import fetch_media as F

BV = "BV1AbCdEfGhJ"
ASS = r"""[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:01:01.00,0:01:03.00,Talk,,0,0,0,,你好\N{\fs28}Hello
Dialogue: 0,0:01:01.25,0:01:02.75,Note,,0,0,0,,{\i1}屏注
Dialogue: 0,0:01:04.00,0:01:05.00,Talk,,0,0,0,,再见\N{\fs28}Goodbye
"""
NOTES = [{"time": 61.25, "text": "屏注"}]
CRED = {"sessdata": "fake-session", "bili_jct": "fake-csrf", "dedeuserid": "42", "buvid3": ""}


def cue(start, end, content):
    return {"from": start, "to": end, "location": 2, "content": content}


UPPER = [cue(61, 63, "你好\n屏注"), cue(64, 65, "再见")]
LOWER = [cue(61, 63, "Hello"), cue(64, 65, "Goodbye")]


def test_pick_manual_original():
    info = {"language": "en-US", "subtitles": {"fr": [], "en-US": []},
            "automatic_captions": {"en-orig": []}}
    assert F.pick_sub(info, None) == ("manual", "en-US")


def test_pick_auto_original():
    info = {"language": "ja", "automatic_captions": {"en": [], "ja": [], "ja-orig": []}}
    assert F.pick_sub(info, None) == ("auto", "ja-orig")


def test_pick_ignores_live_chat():
    assert F.pick_sub({"subtitles": {"live_chat": [], "en": []}}, None) == ("manual", "en")


def test_pick_preference():
    info = {"language": "en", "subtitles": {"en": [], "fr-CA": []}}
    assert F.pick_sub(info, "fr") == ("manual", "fr-CA")


def test_pick_none():
    assert F.pick_sub({"subtitles": {"live_chat": []}, "automatic_captions": {"en": []}}, None) == ("none", "")
    assert F.pick_sub({}, None) == ("none", "")


def test_track_body(ass):
    assert B.track_body(ass, "upper") == (UPPER, 0)
    assert B.track_body(ass, "lower") == (LOWER, 0)


def test_ass_notes(ass):
    assert B.ass_notes(ass) == NOTES


def assert_rejected(func, value, error):
    with contextlib.redirect_stdout(io.StringIO()) as stdout:
        try:
            func(value)
        except SystemExit as exc:
            assert exc.code == 1
        else:
            raise AssertionError("expected SystemExit(1)")
    result = json.loads(stdout.getvalue())
    assert result["success"] is False and error in result["error"]


def test_dm_text():
    assert B.check_dm_text(" " + "注" * 100 + " ") == "注" * 100
    assert_rejected(B.check_dm_text, " \t", "empty danmaku text")
    assert_rejected(B.check_dm_text, "注" * 101, "longer than 100 chars")


def test_bvid():
    assert B.check_bvid(f" {BV} ") == BV
    for invalid in ("av123", BV[:-1], BV + "A", BV[:-1] + "-"):
        assert_rejected(B.check_bvid, invalid, "not a BV id")


def test_load_cred_file(ass):
    path = ass.with_name("synthetic.json")
    path.write_text(json.dumps({"SESSDATA": "fake-session", "csrf": "fake-csrf", "mid": 42}), encoding="utf-8-sig")
    with patch.dict(os.environ, {"BILI_SESSDATA": "ignored", "BILI_JCT": "ignored"}, clear=True):
        assert B.load_cred(str(path)) == CRED


def test_load_cred_env():
    with patch.dict(os.environ, {"BILI_SESSDATA": " fake-session ", "BILI_JCT": " fake-csrf ",
                                 "BILI_DEDEUSERID": " 42 "}, clear=True):
        assert B.load_cred(None) == CRED


def dry_run(command, ass, *args):
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "bili.py"),
         "--cred", str(ass.with_name("nonexistent.json")), command, BV, str(ass), "--dry-run", *args],
        capture_output=True, encoding="utf-8", timeout=10, check=True,
    )
    return json.loads(result.stdout)


def test_cc_dry_run(ass):
    tracks = [{"lan": lan, "part": part, "cues": 2, "overlaps_fixed": 0, "first": body[0], "last": body[-1]}
              for lan, part, body in (("zh", "upper", UPPER), ("fr", "lower", LOWER))]
    assert dry_run("cc", ass, "--orig-lang", "fr") == {
        "success": True, "dry_run": True, "bvid": BV, "tracks": tracks,
    }


def test_status_of_returned_archive():
    with patch.object(B, "load_cred", return_value=CRED), patch.object(
        B, "archive_state", return_value={"state": -2, "public": False, "cids": [123]}
    ), patch.object(B, "out") as out:
        B.cmd_status(Namespace(cred=None, bvid=BV))
    assert out.call_args.args[0] == {"success": True, "bvid": BV, "state": -2, "public": False, "cids": [123]}


def test_cc_uses_platform_receipt_for_returned_archive(ass):
    def request(url, cred=None, data=None, referer=None):
        if url == B.LAN_URL:
            return [{"lan": "zh"}, {"lan": "en"}]
        if url == f"{B.PAGELIST_URL}?bvid={BV}":
            return {"code": -404}
        if url == B.ARCHIVE_VIEW_URL + f"?bvid={BV}":
            return {"code": 0, "data": {"archive": {"state": -2}, "videos": [{"cid": 123}]}}
        assert url == B.SUBTITLE_SUBMIT_URL
        assert data["oid"] == 123 and data["submit"] == "true"
        if data["lan"] == "zh":
            return {"code": 0, "data": {"subtitle_id": 456}}
        assert data["lan"] == "en"
        return {"code": 79022, "message": "test API error"}

    args = Namespace(bvid=BV, ass=ass, zh_only=False, orig_lang="en", dry_run=False, cred=None,
                     page_index=0, draft=False, sign=False)
    with patch.object(B, "load_cred", return_value=CRED), patch.object(
        B, "http_json", side_effect=request
    ), patch.object(B, "out") as out:
        B.cmd_cc(args)
    result, exit_code = out.call_args.args
    assert exit_code == 1 and result["success"] is False
    assert result["tracks"] == [
        {"lan": "zh", "cues": 2, "status": "submitted", "code": 0, "message": None, "data": {"subtitle_id": 456}},
        {"lan": "en", "cues": 2, "status": "api_rejected", "code": 79022, "message": "test API error", "data": None},
    ]
    assert "hint" not in result


def test_notes_dry_run(ass):
    assert dry_run("notes", ass) == {"success": True, "dry_run": True, "bvid": BV, "notes": NOTES}


def test_parse_pages():
    assert B.parse_pages("all", 5) == [1, 2, 3, 4, 5]
    assert B.parse_pages("3-5,1,4", 5) == [1, 3, 4, 5]
    for invalid in ("", "0", "3-2", "1,6", "1-6", "one"):
        try:
            B.parse_pages(invalid, 5)
        except ValueError:
            continue
        raise AssertionError(f"accepted {invalid!r}")


def test_pick_streams():
    hd = {"id": 80, "height": 1080, "bandwidth": 500}
    low = {"id": 16, "height": 360, "bandwidth": 80}
    best_low = {**low, "bandwidth": 90}
    audio = {"bandwidth": 200}
    dolby = {"bandwidth": 150}
    flac = {"bandwidth": 100}
    dash = {"video": [low, hd, best_low], "audio": [audio, {"bandwidth": 20}],
            "flac": {"audio": flac}, "dolby": {"audio": [dolby]}}
    assert B.pick_streams(dash, 360) == (best_low, flac)
    assert B.pick_streams({**dash, "flac": None}) == (hd, dolby)
    assert B.pick_streams({**dash, "flac": None, "dolby": None}) == (hd, audio)
    try:
        B.pick_streams(dash, 240)
    except ValueError:
        return
    raise AssertionError("selected a stream above the height cap")


def test_subtitle_to_srt():
    assert B.subtitle_to_srt({"body": []}) == ""
    assert B.subtitle_to_srt({"body": [cue(59.9996, 61.123, "你好\nHello"),
                                      cue(3661.5, 3662, "Done")]}) == (
        "1\n00:01:00,000 --> 00:01:01,123\n你好\nHello\n\n"
        "2\n01:01:01,500 --> 01:01:02,000\nDone\n")


if __name__ == "__main__":
    standalone = (test_pick_manual_original, test_pick_auto_original, test_pick_ignores_live_chat,
                  test_pick_preference, test_pick_none, test_dm_text, test_bvid, test_load_cred_env,
                  test_parse_pages, test_pick_streams, test_subtitle_to_srt, test_status_of_returned_archive)
    with_ass = (test_track_body, test_ass_notes, test_load_cred_file, test_cc_dry_run,
                test_cc_uses_platform_receipt_for_returned_archive, test_notes_dry_run)
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        ass = Path(tmp) / "synthetic.bilingual.ass"
        ass.write_text(ASS, encoding="utf-8")
        for test in (*standalone, *with_ass):
            try:
                test(ass) if test in with_ass else test()
            except Exception as exc:
                failures += 1
                print(f"FAIL {test.__name__}: {type(exc).__name__}: {exc}")
            else:
                print(f"PASS {test.__name__}")
    print(f"{len(standalone) + len(with_ass) - failures} passed, {failures} failed")
    sys.exit(bool(failures))
