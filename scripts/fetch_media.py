#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download a video, its cover, metadata and the best original-language subtitle.

Extracts metadata once (saved as <id>.info.json) and reuses it for the subtitle and
media downloads. Handles the two things that break stock yt-dlp most often:
  - YouTube needs a JavaScript runtime: deno is used if present, otherwise node.
  - YouTube sign-in challenges may require --cookies or --cookies-from-browser.
Bilibili sources use the credential saved by `bili.py login` or passed via --cred.

Usage:
    python fetch_media.py "<URL>" -o <work_dir> [--sub-lang en] [--subs-only]
    python fetch_media.py "<URL>" -o <work_dir> --cookies-from-browser firefox
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import bili

sys.path.insert(0, str(Path(__file__).resolve().parent))

BOT_HINT = (
    "YouTube asked to sign in (bot check). Re-run with --cookies-from-browser firefox "
    "(Chrome/Edge must be closed on Windows) or --cookies <cookies.txt exported from a logged-in browser>."
)


def ytdlp_cmd() -> list[str]:
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("Error: yt-dlp not found. Install: pip install -U yt-dlp")


def js_runtime_args() -> list[str]:
    if shutil.which("deno"):
        return []  # yt-dlp enables deno by default
    node = shutil.which("node")
    return ["--js-runtimes", f"node:{node}"] if node else []


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if re.fullmatch(r"BV[0-9A-Za-z]{10}", raw):
        return f"https://www.bilibili.com/video/{raw}"
    if not re.match(r"https?://[^\s/]+", raw, re.I):
        sys.exit(f"Error: expected an http(s) URL or a BV id, got {raw!r}")
    return raw


def run(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=capture, text=True, encoding="utf-8", errors="replace")


def die(stage: str, r: subprocess.CompletedProcess) -> None:
    err = (r.stderr or "")[-1500:]
    hint = BOT_HINT if "confirm you" in err and "bot" in err else ""
    print(json.dumps({"success": False, "stage": stage, "error": err.strip(), "hint": hint},
                     ensure_ascii=False, indent=2))
    sys.exit(1)


def pick_sub(info: dict, preferred: str | None) -> tuple[str, str]:
    """Return (kind, lang): kind is manual, auto or none. Original language first."""
    subs = {k: v for k, v in (info.get("subtitles") or {}).items() if k != "live_chat"}
    auto = info.get("automatic_captions") or {}
    orig = (info.get("language") or "").split("-")[0].lower()
    order = [x for x in (preferred, orig) if x]
    for cand in order:
        for k in subs:
            if k == cand or k.startswith(cand + "-"):
                return "manual", k
    if subs and not order:
        return "manual", next(iter(subs))
    # Auto captions: only the original-language track ("<lang>-orig"); translated auto subs are useless.
    for cand in order:
        if f"{cand}-orig" in auto:
            return "auto", f"{cand}-orig"
    origs = [k for k in auto if k.endswith("-orig")]
    if origs:
        return "auto", origs[0]
    return "none", ""


def probe(path: Path) -> dict:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {}
    r = run([ffprobe, "-v", "error", "-show_entries",
             "stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
             "-show_entries", "format=duration,size", "-of", "json", str(path)])
    try:
        return json.loads(r.stdout) if r.returncode == 0 else {}
    except json.JSONDecodeError:
        return {}


def main() -> None:
    ap = argparse.ArgumentParser(description="Fetch video, cover, metadata and original-language subtitles")
    ap.add_argument("url")
    ap.add_argument("-o", "--out-dir", default=".")
    ap.add_argument("--sub-lang", default=None, help="original language code if metadata lacks it (en, ja, de …)")
    ap.add_argument("--subs-only", action="store_true", help="skip the media download")
    ap.add_argument("--cred", help="Bilibili credential JSON")
    ap.add_argument("--cookies", default=None, help="Netscape cookies.txt")
    ap.add_argument("--cookies-from-browser", default=None, help="firefox / chrome / edge / safari")
    ap.add_argument("--max-height", type=int, default=0, help="cap video height, e.g. 1080 (0 = best)")
    args = ap.parse_args()

    url = normalize_url(args.url)
    if bili.is_bili_url(url):
        try:
            result = bili.download(url, args.out_dir, cred_path=args.cred, max_height=args.max_height,
                                   subs_only=args.subs_only, sub_lang=args.sub_lang)
        except (ValueError, OSError, subprocess.CalledProcessError) as e:
            bili.fail(str(e))
        bili.out(result)
    fetch_with_ytdlp(url, args)


def fetch_with_ytdlp(url, args):
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    base = ytdlp_cmd() + ["--no-playlist", "--no-update", *js_runtime_args()]
    if args.cookies:
        base += ["--cookies", args.cookies]
    elif args.cookies_from_browser:
        base += ["--cookies-from-browser", args.cookies_from_browser]

    r = run(base + ["--dump-single-json", "--skip-download", "--", url])
    if r.returncode != 0 or not r.stdout.strip():
        die("metadata", r)
    info = json.loads(r.stdout)
    vid = info.get("id") or "video"
    info_path = out_dir / f"{vid}.info.json"
    info_path.write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    tmpl = str(out_dir / "%(id)s.%(ext)s")
    from_info = base + ["--load-info-json", str(info_path), "-o", tmpl]

    kind, lang = pick_sub(info, args.sub_lang)
    sub_path = ""
    if kind != "none":
        flag = "--write-subs" if kind == "manual" else "--write-auto-subs"
        r = run(from_info + ["--skip-download", flag, "--sub-langs", lang, "--sub-format", "vtt/srt/best"])
        found = sorted(p for p in out_dir.glob(f"{vid}.{lang}.*") if p.suffix in (".vtt", ".srt", ".ass"))
        sub_path = str(found[0]) if r.returncode == 0 and found else ""
        if not sub_path:
            kind = f"{kind}-download-failed"

    video_path, thumb_path, streams = "", "", {}
    if not args.subs_only:
        fmt = "bestvideo+bestaudio/best"
        if args.max_height:
            fmt = f"bestvideo[height<={args.max_height}]+bestaudio/best[height<={args.max_height}]"
        r = run(from_info + ["-f", fmt, "--merge-output-format", "mkv", "--write-thumbnail",
                             "--convert-thumbnails", "jpg", "--print", "after_move:filepath",
                             "--no-simulate", "--progress", "--newline"])
        if r.returncode != 0:
            die("download", r)
        printed = [ln.strip() for ln in r.stdout.splitlines() if ln.strip() and Path(ln.strip()).is_file()]
        if not printed:
            die("download", r)
        video_path = printed[-1]
        streams = probe(Path(video_path))
        jpg = out_dir / f"{vid}.jpg"
        thumb_path = str(jpg) if jpg.is_file() else ""

    print(json.dumps({
        "success": True,
        "id": vid,
        "title": info.get("title", ""),
        "uploader": info.get("uploader", ""),
        "webpage_url": info.get("webpage_url", url),
        "language": info.get("language"),
        "duration": info.get("duration"),
        "chapters": [{"start": c.get("start_time"), "title": c.get("title")} for c in info.get("chapters") or []],
        "video": video_path,
        "thumbnail": thumb_path,
        "info_json": str(info_path),
        "subtitle": {"kind": kind, "lang": lang, "path": sub_path},
        "ffprobe": streams,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
