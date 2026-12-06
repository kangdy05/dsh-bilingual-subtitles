# dsh-bilingual-subtitles

A DeepSeek Harness plugin that makes bilingual ASS subtitles (Simplified Chinese on top, original language below) for concerts, live shows, science explainers and interviews, and publishes them to Bilibili: the original video, a Chinese and an original-language CC track, and supplementary danmaku.

[简体中文](README.zh-CN.md)

## Usage

```text
/sub-setup                                   # check tools, show install commands, Bilibili QR login
/sub https://www.youtube.com/watch?v=xxxx    # download, transcribe if needed, translate, review, QA, soft-sub MKV, upload after you confirm
/sub BV1xxxxxxxxx                            # a Bilibili video works as the source too
/sub-upload <final.ass> --bvid BV1xxxxxxxxx   # once review passes: attach zh + original CC tracks, optional danmaku
```

Also `/sub-check <ass> [concert|sci]` for mechanical and translationese checks, and `/sub-rework <ass>` to rework an existing bilingual file.

`/sub` takes a YouTube or Bilibili URL, a BV id or a local video. The genre is detected if you leave it out; `--no-upload` keeps delivery local. Uploading is public, so `/sub` shows the title, zone, tags, description and danmaku list for your confirmation first.

## Pipeline

1. **Source**: `fetch_media.py` downloads the best MKV, cover, chapters and original-language subtitles.
   - Bilibili: logged in, it gets the highest quality the account can play (up to 4K for members) and the uploader's CC subtitles; anonymous downloads work at low quality without subtitles. Multi-part videos give one file per part. `bili.py probe` shows parts, qualities and subtitle tracks first.
   - YouTube and others: yt-dlp, manual subtitles first, then YouTube's original-language auto captions. On a "confirm you're not a bot" error, retry with `--cookies-from-browser firefox`.
2. **Transcription** when there are no usable subtitles: `transcribe.py`, on CUDA with an NVIDIA GPU, otherwise on CPU at roughly the video's length.
3. **Locked terms and titles, parallel chunk translation, independent review** by the plugin's three agent roles (research, translation, review).
4. **QA**: `check_ass.py` checks timing, chorus consistency and translationese; delivery needs 0 errors and 0 blacklist hits.
5. **Local delivery**: subtitles muxed into MKV without re-encoding and verified, plus Chinese and original SRT.
6. **Publishing**: `bili.py` uploads the untouched source (several files become a multi-part video), adds both CC tracks once review passes, and posts danmaku. No MCP server needed.

## Requirements

| Component | Needed for |
| --- | --- |
| Python 3.10+, ffmpeg, ffprobe | everything |
| yt-dlp plus deno or node | sites other than Bilibili; YouTube needs the JS runtime |
| faster-whisper (uses CUDA when an NVIDIA GPU is present) | transcription when no subtitles exist |
| bilibili-api-python, aiohttp | Bilibili QR login and video upload (Bilibili download, CC and danmaku use only the standard library) |
| mkvmerge (optional) | remux when ffmpeg places subtitle packets badly |

`/sub-setup` checks each item and prints the install command for your OS.

## Bilibili login

`bili.py login` saves the credential to `~/.config/dsh-bilingual-subtitles/bili_credential.json`. You can also pass `--cred <file>` (bilibili-mcp's `bili_credential.json` works unchanged) or set `BILI_SESSDATA`, `BILI_JCT` and `BILI_DEDEUSERID`.

## Layout

```text
plugin.json
com.deepseek.harness/commands/   sub, sub-upload, sub-setup, sub-check, sub-rework
com.deepseek.harness/agents/     subtitle-researcher, subtitle-translator, subtitle-reviewer
skills/bilingual-subtitles/      SKILL.md, style guides, templates, examples
scripts/                         fetch_media, bili, transcribe, make_skeleton, ytclean, xlate_chunks,
                                 review_fixes, concert_dress, check_ass, verify_mkv_ass, export_cc,
                                 backfill_orig, check_env, tests/
```

Tests: from the plugin directory run `python scripts/tests/test_check_ass.py`, `python scripts/tests/test_tools.py` and `python scripts/tests/test_publish.py`.

## License

MIT
