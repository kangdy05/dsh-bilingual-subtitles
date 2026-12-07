#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bilibili publishing for dsh-bilingual-subtitles: login, video upload, dual CC tracks, danmaku.

Self-contained: no private MCP fork needed. `login` and `upload` use the public
`bilibili-api-python` package (pip install bilibili-api-python aiohttp); `cc`, `dm`
and `notes` only need the standard library.

Credentials (first match wins):
  1. --cred <file>            JSON with sessdata, bili_jct, dedeuserid (bilibili-mcp's file works as-is)
  2. BILI_SESSDATA + BILI_JCT (+ BILI_DEDEUSERID) environment variables
  3. ~/.config/dsh-bilingual-subtitles/bili_credential.json  (written by `login`)

Usage:
    python bili.py login                      # QR login, saves credential
    python bili.py whoami
    python bili.py upload video.mkv --title "..." --desc-file desc.txt --tags 科普,双语字幕 \
        --tid 201 --cover cover.jpg --source https://www.youtube.com/watch?v=...
    python bili.py status BV1xxx              # archive state and part CIDs, not a CC submission check
    python bili.py cc BV1xxx final.bilingual.ass --orig-lang en [--dry-run]
    python bili.py dm BV1xxx "注：……" --time 125.0 [--dry-run]
    python bili.py notes BV1xxx final.bilingual.ass [--dry-run]
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_cc as CC  # noqa: E402

DEFAULT_CRED = Path.home() / ".config" / "dsh-bilingual-subtitles" / "bili_credential.json"
LAN_URL = "https://s1.hdslb.com/bfs/subtitle/subtitle_lan.json"
SUBTITLE_SUBMIT_URL = "https://api.bilibili.com/x/v2/dm/subtitle/draft/save"
DM_POST_URL = "https://api.bilibili.com/x/v2/dm/post"
PAGELIST_URL = "https://api.bilibili.com/x/player/pagelist"
ARCHIVE_VIEW_URL = "https://member.bilibili.com/x/vupre/web/archive/view"
NAV_URL = "https://api.bilibili.com/x/web-interface/nav"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

DM_MODES = {"scroll": 1, "bottom": 4, "top": 5}
DM_SIZES = {"small": 18, "normal": 25, "big": 36}
_ASS_TIME = re.compile(r"(\d+):(\d{2}):(\d{2})[.,](\d{1,3})")
_BVID = re.compile(r"^BV[0-9A-Za-z]{10}$")


def out(obj: dict, code: int = 0) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2))
    sys.exit(code)


def fail(msg: str, **extra) -> None:
    out({"success": False, "error": msg, **extra}, 1)


def check_bvid(bvid: str) -> str:
    bvid = bvid.strip()
    if not _BVID.match(bvid):
        fail(f"not a BV id: {bvid!r}")
    return bvid


def load_cred(cred_path: str | None) -> dict:
    if cred_path:
        p = Path(cred_path)
        if not p.is_file():
            fail(f"credential file not found: {p}")
        candidates = [p]
    elif os.environ.get("BILI_SESSDATA") and os.environ.get("BILI_JCT"):
        return {
            "sessdata": os.environ["BILI_SESSDATA"].strip(),
            "bili_jct": os.environ["BILI_JCT"].strip(),
            "dedeuserid": os.environ.get("BILI_DEDEUSERID", "").strip(),
            "buvid3": os.environ.get("BILI_BUVID3", "").strip(),
        }
    else:
        candidates = [DEFAULT_CRED]
    for p in candidates:
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8-sig"))
            sess = d.get("sessdata") or d.get("SESSDATA") or ""
            jct = d.get("bili_jct") or d.get("csrf") or ""
            if sess and jct:
                return {
                    "sessdata": sess,
                    "bili_jct": jct,
                    "dedeuserid": str(d.get("dedeuserid") or d.get("DedeUserID") or d.get("mid") or ""),
                    "buvid3": d.get("buvid3") or "",
                }
    fail("not logged in to Bilibili: run `bili.py login` (QR scan) or pass --cred <file>")


def is_bili_url(url: str, domains=("bilibili.com", "b23.tv")) -> bool:
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    return parsed.scheme in ("http", "https") and not parsed.username and not parsed.password and any(
        host == domain or host.endswith("." + domain) for domain in domains)


_ASSET_DOMAINS = ("bilibili.com", "b23.tv", "hdslb.com", "bilivideo.com", "bilivideo.cn")


class BiliRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not is_bili_url(newurl, _ASSET_DOMAINS) or urlsplit(newurl).scheme != "https":
            raise ValueError(f"unexpected Bilibili redirect host: {urlsplit(newurl).hostname}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_bili(url, cred=None, body=None, referer="https://www.bilibili.com/"):
    if url.startswith("//"):
        url = "https:" + url
    elif url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    if not is_bili_url(url, _ASSET_DOMAINS):
        raise ValueError("unexpected Bilibili resource host")
    req = Request(url, data=body, headers={"User-Agent": UA, "Referer": referer})
    if cred and urlsplit(url).scheme == "https":
        parts = [f"SESSDATA={cred['sessdata']}", f"bili_jct={cred['bili_jct']}"]
        if cred.get("dedeuserid"):
            parts.append(f"DedeUserID={cred['dedeuserid']}")
        if cred.get("buvid3"):
            parts.append(f"buvid3={cred['buvid3']}")
        req.add_unredirected_header("Cookie", "; ".join(parts))
    if body is not None:
        req.add_header("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
    return build_opener(BiliRedirect()).open(req, timeout=30)


def http_json(url: str, cred: dict | None = None, data: dict | None = None,
              referer: str = "https://www.bilibili.com/") -> dict:
    body = urlencode(data).encode("utf-8") if data is not None else None
    with open_bili(url, cred, body, referer) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _bili_api():
    try:
        import bilibili_api  # noqa: F401
    except ImportError:
        fail("this command needs bilibili-api-python: pip install bilibili-api-python aiohttp")
    import bilibili_api
    return bilibili_api


def _credential_obj(cred: dict):
    from bilibili_api import Credential
    return Credential(sessdata=cred["sessdata"], bili_jct=cred["bili_jct"],
                      buvid3=cred.get("buvid3") or "", dedeuserid=cred.get("dedeuserid") or "")


# ---------------------------------------------------------------- login / whoami

def write_private(target: Path, text: str) -> None:
    """Create the file owner-only (0600 on POSIX; under the user profile on Windows) and replace atomically."""
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    tmp.unlink(missing_ok=True)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, target)


def cmd_login(args) -> None:
    _bili_api()
    from bilibili_api.login_v2 import QrCodeLogin, QrCodeLoginEvents

    target = Path(args.cred) if args.cred else DEFAULT_CRED

    async def run():
        q = QrCodeLogin()
        await q.generate_qrcode()
        png = target.parent / "bili_login_qr.png"
        png.parent.mkdir(parents=True, exist_ok=True)
        png.write_bytes(q.get_qrcode_picture().content)
        print(q.get_qrcode_terminal(), file=sys.stderr)
        print(f"Scan with the Bilibili app within {args.timeout}s. QR image: {png}", file=sys.stderr, flush=True)
        deadline = time.time() + args.timeout
        try:
            while time.time() < deadline:
                state = await q.check_state()
                if state == QrCodeLoginEvents.DONE:
                    return q.get_credential()
                if state == QrCodeLoginEvents.TIMEOUT:
                    return None
                await asyncio.sleep(2)
            return None
        finally:
            png.unlink(missing_ok=True)

    c = asyncio.run(run())
    if c is None:
        fail("QR login timed out; run login again")
    write_private(target, json.dumps({"sessdata": c.sessdata, "bili_jct": c.bili_jct, "buvid3": c.buvid3,
                                      "dedeuserid": c.dedeuserid}, ensure_ascii=False))
    out({"success": True, "saved": str(target), "uid": c.dedeuserid})


def cmd_whoami(args) -> None:
    cred = load_cred(args.cred)
    d = http_json(NAV_URL, cred=cred).get("data") or {}
    if not d.get("isLogin"):
        fail("credential expired or invalid; run `bili.py login` again")
    out({"success": True, "uid": d.get("mid"), "name": d.get("uname")})


def resolve_source(source: str) -> tuple[str, str | None]:
    source = source.strip()
    if _BVID.fullmatch(source):
        return check_bvid(source), None
    if not is_bili_url(source):
        raise ValueError("expected a BV id or Bilibili video URL")
    page = parse_qs(urlsplit(source).query).get("p", [None])[0]
    if is_bili_url(source, ("b23.tv",)):
        with open_bili(source) as response:
            source = response.geturl()
    url = urlsplit(source)
    match = re.search(r"/video/(BV[0-9A-Za-z]{10})(?:/|$)", url.path)
    if not is_bili_url(source, ("bilibili.com",)) or not match:
        raise ValueError("expected a Bilibili BV video URL")
    return check_bvid(match[1]), page or parse_qs(url.query).get("p", [None])[0]


def parse_pages(spec: str, count: int) -> list[int]:
    if spec == "all":
        return list(range(1, count + 1))
    pages = set()
    for item in spec.split(","):
        match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", item.strip())
        if not match:
            raise ValueError(f"invalid page selection: {spec}")
        start, end = int(match[1]), int(match[2] or match[1])
        if not 1 <= start <= end <= count:
            raise ValueError(f"page selection must be within 1-{count}: {item}")
        pages.update(range(start, end + 1))
    return sorted(pages)


def special_audio(dash, kind):
    audio = (dash.get(kind) or {}).get("audio") or []
    return [audio] if isinstance(audio, dict) else audio


def pick_streams(dash: dict, max_height: int = 0) -> tuple[dict, dict]:
    videos = [v for v in dash.get("video", []) if not max_height or v["height"] <= max_height]
    if not videos:
        raise ValueError("no DASH video stream matches the requested height")
    audio = special_audio(dash, "flac") or special_audio(dash, "dolby") or dash.get("audio")
    if not audio:
        raise ValueError("no DASH audio stream available")
    return max(videos, key=lambda v: (v["id"], v["bandwidth"])), max(audio, key=lambda a: a["bandwidth"])


def subtitle_to_srt(data: dict) -> str:
    def stamp(seconds):
        sec, ms = divmod(round(seconds * 1000), 1000)
        return f"{sec // 3600:02d}:{sec // 60 % 60:02d}:{sec % 60:02d},{ms:03d}"

    return "\n".join(f"{i}\n{stamp(c['from'])} --> {stamp(c['to'])}\n{c['content']}\n"
                     for i, c in enumerate(data["body"], 1))


def api_response(endpoint, cred, **params):
    url = f"https://api.bilibili.com/{endpoint}?{urlencode(params)}"
    response = http_json(url, cred)
    code = response.get("code")
    if code == -101:
        raise ValueError("credential expired or invalid; run `bili.py login` again")
    if code != 0:
        raise ValueError(f"{endpoint}: {response.get('message')} ({code})")
    return response


def source_info(source, cred_path):
    bvid, page = resolve_source(source)
    cred, mid = None, None
    if cred_path or DEFAULT_CRED.is_file() or os.environ.get("BILI_SESSDATA"):
        cred = load_cred(cred_path)
        nav = http_json("https://api.bilibili.com/x/web-interface/nav", cred).get("data") or {}
        if not nav.get("isLogin"):
            raise ValueError("credential expired or invalid; run `bili.py login` again")
        mid = nav["mid"]
    else:
        print("[bili] not logged in: anonymous download is limited to low quality; run `bili.py login` for 1080P+",
              file=sys.stderr, flush=True)
    view = api_response("x/web-interface/view", cred, bvid=bvid)
    return bvid, page, cred, mid, view


def play_info(bvid, cid, cred):
    return api_response("x/player/playurl", cred, bvid=bvid, cid=cid, fnval=4048, fourk=1)["data"]


def subtitle_tracks(bvid, cid, cred):
    data = api_response("x/player/wbi/v2", cred, bvid=bvid, cid=cid)["data"]
    return (data.get("subtitle") or {}).get("subtitles") or []


def is_ai(track):
    return track["lan"].startswith("ai-") or track.get("type") == 1


def probe(source, cred_path=None):
    bvid, page, cred, mid, view = source_info(source, cred_path)
    data = view["data"]
    pages = [{k: p[k] for k in ("page", "cid", "part", "duration")} for p in data["pages"]]
    selected, = parse_pages(page or "1", len(pages))
    play = play_info(bvid, pages[selected - 1]["cid"], cred)
    dash = play.get("dash") or {}
    for p in pages:
        p["subtitles"] = [{"lan": t["lan"], "lan_doc": t["lan_doc"], "ai": is_ai(t)}
                          for t in subtitle_tracks(bvid, p["cid"], cred)]
    owner = data["owner"]
    return {"bvid": bvid, "title": data["title"], "owner": {"mid": owner["mid"], "name": owner["name"]},
            "is_own": owner["mid"] == mid, "pubdate": data["pubdate"], "duration": data["duration"],
            "desc": data["desc"], "cover": data["pic"], "pages": pages,
            "accept_quality": play["accept_quality"], "accept_description": play["accept_description"],
            "downloadable": sorted({f"{v['height']}p" for v in dash.get("video", [])}, key=lambda h: -int(h[:-1])),
            "flac": bool(special_audio(dash, "flac")), "dolby": bool(special_audio(dash, "dolby")),
            "danmaku": data["stat"]["danmaku"]}


def save_asset(url, path, cred=None, progress=None, backups=()):
    urls = list(dict.fromkeys([url, *backups]))
    for i, candidate in enumerate(urls):
        try:
            response = open_bili(candidate, cred)
            break
        except (ValueError, OSError):
            if i == len(urls) - 1:
                raise
    with response, path.open("wb") as target:
        if not progress:
            shutil.copyfileobj(response, target)
            return
        size = 0
        next_report = 0
        while chunk := response.read(1 << 20):
            target.write(chunk)
            size += len(chunk)
            if size >= next_report:
                print(f"[{progress}] {size / (1 << 20):.1f} MiB", file=sys.stderr, flush=True)
                next_report = size + (32 << 20)
        print(f"[{progress}] {size / (1 << 20):.1f} MiB complete", file=sys.stderr, flush=True)


def archive_part(bvid, page, stem, cred, max_height):
    dash = play_info(bvid, page["cid"], cred).get("dash") or {}
    video, audio = pick_streams(dash, max_height)
    output = stem.with_suffix(".mkv")
    with tempfile.TemporaryDirectory(dir=stem.parent) as tmp:
        video_path, audio_path = Path(tmp) / "video.m4s", Path(tmp) / "audio.m4s"
        for label, stream, path in (("video", video, video_path), ("audio", audio, audio_path)):
            url = stream.get("baseUrl") or stream["base_url"]
            backups = stream.get("backupUrl") or stream.get("backup_url") or ()
            save_asset(url, path, cred, f"P{page['page']} {label}", backups)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video_path),
                        "-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", str(output)],
                       check=True)
    result = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                      "stream=codec_type,codec_name,width,height", "-of", "json", str(output)])
    streams = {s["codec_type"]: s for s in json.loads(result)["streams"]}
    video, audio = streams["video"], streams["audio"]
    return str(output), {"width": video["width"], "height": video["height"],
                         "vcodec": video["codec_name"], "acodec": audio["codec_name"]}


def download(source, out_dir, *, cred_path=None, pages=None, max_height=0, danmaku=False,
             subs_only=False, sub_lang=None):
    if max_height < 0:
        raise ValueError("--max-height must be nonnegative")
    bvid, page, cred, _, view = source_info(source, cred_path)
    data = view["data"]
    all_pages = data["pages"]
    selected = parse_pages(pages or page or "all", len(all_pages))
    directory = Path(out_dir).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    thumbnail = directory / f"{bvid}.jpg"
    info_path = directory / f"{bvid}.info.json"
    save_asset(data["pic"] + "@.jpg", thumbnail)
    info_path.write_text(json.dumps(view, ensure_ascii=False), encoding="utf-8")
    parts = []
    single = len(all_pages) == 1
    for p in (all_pages[i - 1] for i in selected):
        stem = directory / (bvid if single else f"{bvid}_p{p['page']:02d}")
        video, streams = ("", {}) if subs_only else archive_part(bvid, p, stem, cred, max_height)
        tracks = [t for t in subtitle_tracks(bvid, p["cid"], cred) if t.get("subtitle_url")]
        subtitle = {"kind": "none", "lang": "", "path": ""}
        if tracks:
            track = min(tracks, key=lambda t: (is_ai(t), t["lan"].removeprefix("ai-") != sub_lang))
            lang = track["lan"]
            if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", lang):
                raise ValueError("invalid Bilibili subtitle language code")
            path = stem.with_suffix(f".{lang}.srt")
            path.write_text(subtitle_to_srt(http_json(track["subtitle_url"])), encoding="utf-8")
            subtitle = {"kind": "ai" if is_ai(track) else "manual", "lang": lang, "path": str(path)}
        dm_path = ""
        if danmaku:
            with open_bili(f"https://comment.bilibili.com/{p['cid']}.xml") as response:
                xml = response.read()
                if response.headers.get("Content-Encoding") == "deflate":
                    xml = zlib.decompress(xml, -zlib.MAX_WBITS)
                elif response.headers.get("Content-Encoding") == "gzip":
                    xml = zlib.decompress(xml, zlib.MAX_WBITS + 16)
            path = stem.with_suffix(".danmaku.xml")
            path.write_bytes(xml)
            dm_path = str(path)
        parts.append({"page": p["page"], "part": p["part"], "video": video, "subtitle": subtitle,
                      "danmaku": dm_path, "ffprobe": streams})
    result = {"success": True, "bvid": bvid, "title": data["title"], "uploader": data["owner"]["name"],
              "webpage_url": f"https://www.bilibili.com/video/{bvid}", "duration": data["duration"],
              "thumbnail": str(thumbnail), "info_json": str(info_path), "parts": parts}
    if single:
        result.update(video=parts[0]["video"], subtitle=parts[0]["subtitle"])
    return result


def cmd_probe(args):
    try:
        result = probe(args.source, args.cred)
    except (ValueError, OSError) as e:
        fail(str(e))
    out(result)


def cmd_download(args):
    try:
        result = download(args.source, args.out_dir, cred_path=args.cred, pages=args.pages,
                          max_height=args.max_height, danmaku=args.danmaku, sub_lang=args.sub_lang)
    except (ValueError, OSError, subprocess.CalledProcessError, zlib.error) as e:
        fail(str(e))
    out(result)


# ---------------------------------------------------------------- upload / status

def cmd_upload(args) -> None:
    videos = [Path(v) for v in args.video]
    for video in videos:
        if not video.is_file():
            fail(f"video not found: {video}")
    if args.part_titles is not None:
        titles = [title.strip() for title in args.part_titles.split(",")]
        if len(titles) != len(videos) or not all(titles):
            fail("--part-titles requires one nonempty title per video")
    else:
        titles = [args.title[:80]] if len(videos) == 1 else [video.stem for video in videos]
    parts = [{"path": str(video), "title": title} for video, title in zip(videos, titles)]
    desc = args.desc or ""
    if args.desc_file:
        desc = Path(args.desc_file).read_text(encoding="utf-8-sig")
    tags = [t.strip() for t in args.tags.replace("，", ",").split(",") if t.strip()]
    if not tags:
        fail("at least one tag is required (--tags)")
    if not args.cover or not Path(args.cover).is_file():
        fail("--cover <image> is required (the downloaded thumbnail works)")
    if args.dry_run:
        result = {"success": True, "dry_run": True, "parts": parts, "title": args.title[:80],
                  "tid": args.tid, "tags": tags, "source": args.source, "desc_chars": len(desc)}
        if len(videos) == 1:
            result["video"] = str(videos[0])
        out(result)

    cred = load_cred(args.cred)
    _bili_api()
    from bilibili_api.utils.picture import Picture
    from bilibili_api.video_uploader import VideoMeta, VideoUploader, VideoUploaderPage

    meta = VideoMeta(
        tid=args.tid, title=args.title[:80], desc=desc[:2000], cover=Picture.from_file(args.cover),
        tags=tags, original=not args.source, source=args.source or None,
        no_reprint=not args.source,
    )
    uploader = VideoUploader(pages=[VideoUploaderPage(**part) for part in parts],
                             meta=meta, credential=_credential_obj(cred))
    last = {"event": "start"}

    @uploader.on("__ALL__")
    async def _progress(data):
        name = data.get("name") if isinstance(data, dict) else str(data)
        if name != last["event"]:
            last["event"] = name
            print(f"[upload] {name}", file=sys.stderr, flush=True)

    try:
        res = asyncio.run(uploader.start())
    except Exception as e:  # network/API failures surface to the agent verbatim
        fail(f"upload failed at {last['event']}: {e}")
    out({"success": True, "bvid": res.get("bvid"), "aid": res.get("aid"),
         "next": "run `cc <BV> <ASS> --dry-run` to check the tracks, then run it without --dry-run to submit them"})


def archive_state(bvid: str, cred: dict) -> dict:
    r = http_json(f"{ARCHIVE_VIEW_URL}?bvid={bvid}", cred=cred, referer="https://member.bilibili.com/")
    d = r.get("data") or {}
    a = d.get("archive") or {}
    vids = d.get("videos") or []
    pub = http_json(f"{PAGELIST_URL}?bvid={bvid}", cred=cred)
    return {
        "code": r.get("code"),
        "state": a.get("state"),
        "state_desc": a.get("state_desc"),
        "reject_reason": a.get("reject_reason") or "",
        "cids": [v.get("cid") for v in vids],
        "public": pub.get("code") == 0 and bool(pub.get("data")),
    }


def resolve_cid(bvid: str, page_index: int, cred: dict) -> int:
    r = http_json(f"{PAGELIST_URL}?bvid={bvid}", cred=cred)
    pages = r.get("data") or []
    if r.get("code") == 0 and len(pages) > page_index:
        return int(pages[page_index]["cid"])
    st = archive_state(bvid, cred)
    if len(st["cids"]) > page_index and st["cids"][page_index]:
        return int(st["cids"][page_index])
    fail(f"cannot resolve cid for {bvid} P{page_index + 1}", archive=st)


def cmd_status(args) -> None:
    cred = load_cred(args.cred)
    bvid = check_bvid(args.bvid)
    st = archive_state(bvid, cred)
    out({"success": True, "bvid": bvid, **st})


# ---------------------------------------------------------------- CC subtitles

def track_body(ass: Path, part: str) -> tuple[list[dict], int]:
    cues, clipped = CC.normalize_track(CC.parse_ass_track(ass.read_text(encoding="utf-8-sig"), part))
    return [{"from": c["from"], "to": c["to"], "location": 2, "content": c["content"]} for c in cues], clipped


def cmd_cc(args) -> None:
    bvid = check_bvid(args.bvid)
    ass = Path(args.ass)
    if not ass.is_file() or ass.suffix.lower() not in (".ass", ".ssa"):
        fail(f"need an existing bilingual .ass: {ass}")
    tracks = [("zh", "upper")]
    if not args.zh_only:
        tracks.append((args.orig_lang, "lower"))
    plan = []
    for lan, part in tracks:
        body, clipped = track_body(ass, part)
        if not body:
            fail(f"no cues parsed for the {part} line")
        plan.append({"lan": lan, "part": part, "cues": len(body), "overlaps_fixed": clipped,
                     "first": body[0], "last": body[-1], "_body": body})
    summary = [{k: v for k, v in p.items() if k != "_body"} for p in plan]
    if args.dry_run:
        out({"success": True, "dry_run": True, "bvid": bvid, "tracks": summary})

    cred = load_cred(args.cred)
    valid = {x["lan"] for x in http_json(LAN_URL)}
    for p in plan:
        if p["lan"] not in valid:
            fail(f"Bilibili does not accept subtitle language {p['lan']!r}")
    cid = resolve_cid(bvid, args.page_index, cred)
    results = []
    for p in plan:
        payload = {"font_size": 0.4, "font_color": "#FFFFFF", "background_alpha": 0.5,
                   "background_color": "#9C27B0", "Stroke": "none", "body": p["_body"]}
        res = http_json(SUBTITLE_SUBMIT_URL, cred=cred, data={
            "type": 1, "oid": cid, "lan": p["lan"], "data": json.dumps(payload, ensure_ascii=False),
            "submit": "false" if args.draft else "true", "sign": "true" if args.sign else "false",
            "bvid": bvid, "csrf": cred["bili_jct"],
        })
        code = res.get("code")
        status = ("draft_saved" if args.draft else "submitted") if code == 0 else "api_rejected"
        results.append({"lan": p["lan"], "cues": p["cues"], "status": status, "code": code,
                        "message": res.get("message"), "data": res.get("data")})
    ok = all(r["code"] == 0 for r in results)
    out({"success": ok, "bvid": bvid, "cid": cid, "tracks": results}, 0 if ok else 1)


# ---------------------------------------------------------------- danmaku

def post_dm(bvid: str, cid: int, text: str, at: float, mode: str, color: str, size: str, cred: dict) -> dict:
    hex_color = color.strip().lstrip("#").upper()
    if not re.fullmatch(r"[0-9A-F]{6}", hex_color):
        fail(f"invalid hex color: {color}")
    return http_json(DM_POST_URL, cred=cred, referer=f"https://www.bilibili.com/video/{bvid}", data={
        "type": 1, "oid": cid, "msg": text.strip(), "bvid": bvid,
        "progress": max(0, int(round(at * 1000))), "color": int(hex_color, 16),
        "fontsize": DM_SIZES[size], "pool": 0, "mode": DM_MODES[mode],
        "rnd": int(time.time() * 1_000_000), "csrf": cred["bili_jct"],
    })


def check_dm_text(text: str) -> str:
    text = text.strip()
    if not text:
        fail("empty danmaku text")
    if len(text) > 100:
        fail(f"danmaku longer than 100 chars ({len(text)}): {text[:30]}…")
    return text


def cmd_dm(args) -> None:
    bvid = check_bvid(args.bvid)
    text = check_dm_text(args.text)
    if args.dry_run:
        out({"success": True, "dry_run": True, "bvid": bvid, "time": args.time, "mode": args.mode, "text": text})
    cred = load_cred(args.cred)
    cid = resolve_cid(bvid, args.page_index, cred)
    res = post_dm(bvid, cid, text, args.time, args.mode, args.color, args.font_size, cred)
    ok = res.get("code") == 0
    out({"success": ok, "bvid": bvid, "cid": cid, "time": args.time, "code": res.get("code"),
         "message": res.get("message"), "dmid": (res.get("data") or {}).get("dmid_str")}, 0 if ok else 1)


def ass_notes(path: Path) -> list[dict]:
    notes, fmt, in_events = [], None, False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if s.startswith("["):
            in_events = s.lower() == "[events]"
            continue
        if not in_events:
            continue
        if s.startswith("Format:"):
            fmt = [f.strip().lower() for f in s[7:].split(",")]
        elif s.startswith("Dialogue:") and fmt:
            row = dict(zip(fmt, s[9:].lstrip().split(",", len(fmt) - 1)))
            if row.get("style", "").strip() != "Note":
                continue
            m = _ASS_TIME.match(row.get("start", "").strip())
            txt = CC._clean(CC._pick(row.get("text", ""), "upper"))
            if m and txt:
                notes.append({"time": round(CC._secs(*m.groups()), 2), "text": txt})
    return notes


def cmd_notes(args) -> None:
    bvid = check_bvid(args.bvid)
    if not Path(args.ass).is_file():
        fail(f"ASS not found: {args.ass}")
    notes = ass_notes(Path(args.ass))
    for n in notes:
        check_dm_text(n["text"])
    if args.dry_run or not notes:
        out({"success": True, "dry_run": args.dry_run, "bvid": bvid, "notes": notes})
    cred = load_cred(args.cred)
    cid = resolve_cid(bvid, args.page_index, cred)
    results = []
    for i, n in enumerate(notes):
        if i:
            time.sleep(args.interval)
        res = post_dm(bvid, cid, n["text"], n["time"], args.mode, args.color, args.font_size, cred)
        results.append({**n, "code": res.get("code"), "message": res.get("message")})
        if res.get("code") != 0:
            break  # usually rate limiting; stop instead of hammering
    ok = len(results) == len(notes) and all(r["code"] == 0 for r in results)
    out({"success": ok, "sent": sum(r["code"] == 0 for r in results), "total": len(notes), "results": results},
        0 if ok else 1)


def main() -> None:
    p = argparse.ArgumentParser(description="Bilibili login, upload, dual CC subtitles and danmaku")
    p.add_argument("--cred", default=None, help="credential JSON (default: ~/.config/dsh-bilingual-subtitles/)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("login", help="QR-code login and save the credential")
    s.add_argument("--timeout", type=int, default=180)
    s.set_defaults(func=cmd_login)

    s = sub.add_parser("whoami", help="verify the saved credential")
    s.set_defaults(func=cmd_whoami)

    s = sub.add_parser("probe", help="inspect a Bilibili video, qualities and subtitles")
    s.add_argument("source")
    s.set_defaults(func=cmd_probe)

    s = sub.add_parser("download", help="download Bilibili video and original subtitles")
    s.add_argument("source")
    s.add_argument("-o", "--out-dir", required=True)
    s.add_argument("--pages", help="all or a selection such as 1,3-5; defaults to the URL part or all")
    s.add_argument("--max-height", type=int, default=0)
    s.add_argument("--danmaku", action="store_true")
    s.add_argument("--sub-lang", help="original language code when several subtitle tracks are available")
    s.set_defaults(func=cmd_download)

    s = sub.add_parser("upload", help="upload one video or multiple parts")
    s.add_argument("video", nargs="+")
    s.add_argument("--part-titles", help="comma-separated part titles")
    s.add_argument("--title", required=True)
    s.add_argument("--desc", default="")
    s.add_argument("--desc-file", default=None)
    s.add_argument("--tags", required=True, help="comma separated")
    s.add_argument("--tid", type=int, default=201, help="zone id (201 science, 208 tech, 29 music live, 183 film talk)")
    s.add_argument("--cover", default=None)
    s.add_argument("--source", default="", help="original URL; marks the upload as a repost")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_upload)

    s = sub.add_parser("status", help="inspect archive state and part CIDs")
    s.add_argument("bvid")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("cc", help="upload zh (upper line) and original (lower line) CC tracks")
    s.add_argument("bvid")
    s.add_argument("ass")
    s.add_argument("--orig-lang", default="en", help="Bilibili lan code of the original line: en, ja, de, fr, ko …")
    s.add_argument("--zh-only", action="store_true")
    s.add_argument("--page-index", type=int, default=0)
    s.add_argument("--draft", action="store_true", help="save as draft instead of submitting")
    s.add_argument("--sign", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_cc)

    for name, hlp in (("dm", "send one timed danmaku"), ("notes", "post every ASS Note line as top danmaku")):
        s = sub.add_parser(name, help=hlp)
        s.add_argument("bvid")
        if name == "dm":
            s.add_argument("text")
            s.add_argument("--time", type=float, required=True, help="seconds into the video")
        else:
            s.add_argument("ass")
            s.add_argument("--interval", type=float, default=6.0, help="seconds between posts")
        s.add_argument("--mode", choices=list(DM_MODES), default="top")
        s.add_argument("--color", default="FFFF00")
        s.add_argument("--font-size", choices=list(DM_SIZES), default="normal")
        s.add_argument("--page-index", type=int, default=0)
        s.add_argument("--dry-run", action="store_true")
        s.set_defaults(func=cmd_dm if name == "dm" else cmd_notes)

    args = p.parse_args()
    if getattr(args, "page_index", 0) < 0:
        fail("--page-index must be >= 0")
    args.func(args)


if __name__ == "__main__":
    main()
