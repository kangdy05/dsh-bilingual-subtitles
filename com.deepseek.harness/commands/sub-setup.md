---
description: Check and install what the bilingual subtitle workflow needs (ffmpeg, yt-dlp, Whisper, Bilibili login)
argument-hint: "[--login]"
---

# Bilingual subtitles setup

1. Run `python "${PLUGIN_ROOT}/scripts/check_env.py"` and summarize it: required tools (Python 3.10+, ffmpeg, ffprobe), downloading (yt-dlp plus deno or node for YouTube), transcription (faster-whisper; the `Transcription:` line says whether this machine has CUDA or will run on CPU), Bilibili login and upload (`bilibili-api-python`), and optional `mkvmerge`.
2. For each missing item give the exact install command from the report, offer to run the pip ones, and re-run the check afterwards.
3. Bilibili: run `python "${PLUGIN_ROOT}/scripts/bili.py" whoami`. If not logged in (or `$ARGUMENTS` contains `--login`), run `bili.py login`, show the user the QR image path it prints, and wait for the scan. The login is needed for high-quality Bilibili downloads, Bilibili subtitles, uploads, CC and danmaku.
