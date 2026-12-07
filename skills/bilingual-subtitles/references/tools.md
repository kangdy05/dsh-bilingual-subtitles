# Tooling & Command Reference

All helper scripts live in `${PLUGIN_ROOT}/scripts/`. Use `python` (or `python3` on macOS/Linux). First-time setup:

```bash
python "${PLUGIN_ROOT}/scripts/check_env.py"
```

## 1. Download Media & Subtitles (`scripts/fetch_media.py`)

One entry point for every source. It saves the best video+audio as MKV, the JPG cover, `<id>.info.json` and the best original-language subtitle, then prints JSON with their paths. For YouTube the info JSON carries `chapters`; Bilibili has no chapter data. Bilibili results list every downloaded part under `parts[]` (`video`, `subtitle`, `danmaku`, `ffprobe`); a single-part video also gets top-level `video` and `subtitle`.

```bash
python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<URL or BV id>" -o "<dir>"
python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<URL>" -o "<dir>" --subs-only           # no media: subtitles and info (Bilibili also the cover)
python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<URL>" -o "<dir>" --max-height 1080
python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<YouTube URL>" -o "<dir>" --cookies-from-browser firefox   # bot check
```

- **Bilibili** (bilibili.com, b23.tv, bare BV id) is handled by `bili.py download`: with the saved login it gets the highest quality the account can play (4K/1080P60 for members) and the uploader's CC subtitles (manual before AI). Without login it still downloads, at low quality and without subtitles. Pass `--sub-lang <code>` when a video has several manual tracks, since Bilibili does not mark the original. Multi-part videos produce one `<BV>_pNN.mkv` per part; a URL with `?p=N` downloads only that part. The global `--cred` goes before the subcommand (`bili.py --cred f.json download …`); without it the saved login or `BILI_*` variables are used if present.
- **YouTube and others** go through yt-dlp with deno or node as its JS runtime. Subtitle choice: manual in the original language, then YouTube `<lang>-orig` auto captions.

Bilibili-only extras:

```bash
python "${PLUGIN_ROOT}/scripts/bili.py" probe "<BV or URL>"                         # parts, subtitle tracks, owner, is_own; `downloadable` = heights this login can really get
python "${PLUGIN_ROOT}/scripts/bili.py" download "<BV>" -o "<dir>" --pages 1,3-5 --danmaku   # chosen parts + danmaku XML
```

## 2. Whisper ASR (only when no usable subtitles exist)

`scripts/transcribe.py` writes the word-timestamped `whisper.json` that `make_skeleton.py` reads. Backends in order: faster-whisper on an NVIDIA GPU, openai-whisper on CUDA (used automatically when faster-whisper cannot find the CUDA libraries), then CPU (about real time). Pass `--language`; VAD is off so singing is kept.

```bash
python "${PLUGIN_ROOT}/scripts/transcribe.py" "src.mkv" --language ja -o "work/whisper.json"
python "${PLUGIN_ROOT}/scripts/transcribe.py" "src.mkv" --start 6890 --duration 45 --language ja -o "work/gap.json"   # re-run a gap
```

`check_env.py` prints which backend this machine will use (`Transcription:` line).

## 3. Generate Skeleton ASS

`make_skeleton.py` auto-detects manual VTT, YouTube rolling auto-captions (via `ytclean.py`), and Whisper JSON:

```bash
# Science / interview profile
python "${PLUGIN_ROOT}/scripts/make_skeleton.py" "video.en-orig.vtt" --profile sci --media "src.mkv" -o "work/skeleton.ass"

# Concert profile (auto-adjusts PlayRes for ultrawide >2:1 aspect ratios)
python "${PLUGIN_ROOT}/scripts/make_skeleton.py" "work/whisper.json" --profile concert --media "src.mkv" -o "work/skeleton.ass"

# Concert with Japanese original font tag
python "${PLUGIN_ROOT}/scripts/make_skeleton.py" "work/whisper.json" --profile concert --media "src.mkv" \
  --orig-tag "{\fnNoto Sans CJK JP\fs36}" -o "work/skeleton.ass"
```

## 4. Split Chunks, Self-Check & Merge

```bash
# Split on chapter or song boundaries (110-190 cues per chunk; never split one song)
python "${PLUGIN_ROOT}/scripts/xlate_chunks.py" split "work/skeleton.ass" --at 0:10:00,0:22:00 -d "work/chunks"

# Translator self-check before handoff (must be 0 errors, 0 blacklist hits)
python "${PLUGIN_ROOT}/scripts/xlate_chunks.py" check "work/skeleton.ass" -d "work/chunks" --part 1 --profile sci

# Merge all chunks into draft.ass
python "${PLUGIN_ROOT}/scripts/xlate_chunks.py" merge "work/skeleton.ass" -d "work/chunks" -o "work/draft.ass" --log "work/merge.md"
```

Translator JSONL output formats (`work/chunks/chunk_NN.out.jsonl`):
```json
{"i": 12, "zh": "中文译文", "style": "Talk"}
{"i": 12, "zh": "…", "orig_fix": "corrected original line", "basis": "reason"}
{"i": [15, 16], "zh": "合并后的整句中文"}
{"i": 13, "drop": true, "why": "hallucinated interlude"}
{"i": 14, "split": [{"end": "0:12:03.40", "zh": "…", "orig": "…"}, {"zh": "…", "orig": "…"}]}
{"add": true, "start": "0:55:14.00", "end": "0:55:21.00", "zh": "…", "orig": "…"}
{"note": true, "start": "0:01:02.00", "end": "0:01:08.00", "text": "注：…"}
```

**Reworking an existing ASS with re-sliced timings**:
```bash
python "${PLUGIN_ROOT}/scripts/backfill_orig.py" "work/skeleton.ass" "old.ass" "work/clean.ass"
```

## 5. Independent Review & Concert Dressing

```bash
# Export compact view (auto-skips Title/Note rows)
python "${PLUGIN_ROOT}/scripts/review_fixes.py" view "work/draft.ass" -o "work/view.txt"

# Apply reviewer fixes.jsonl (UTF-8 without BOM)
python "${PLUGIN_ROOT}/scripts/review_fixes.py" apply "work/draft.ass" "work/fixes.jsonl" -o "work/reviewed.ass"

# Concert dressing: Song/Talk color separation + 5-second top amber title cards
# titles.tsv format per line: <time>\t<zh_title>\t<orig_title>
python "${PLUGIN_ROOT}/scripts/concert_dress.py" "work/reviewed.ass" -o "final.ass" --titles "work/titles.tsv"
```

## 6. Mechanical & Translationese QA Gate

```bash
# Concert
python "${PLUGIN_ROOT}/scripts/check_ass.py" "final.ass" --profile concert --media "src.mkv" --drift --smell

# Science / Interview
python "${PLUGIN_ROOT}/scripts/check_ass.py" "final.ass" --profile sci --media "src.mkv" --smell
```

When no local video file is present, pass `--duration <seconds>` instead of `--media`.

## 7. Lossless Soft-Sub MKV Mux & Interleave Verification

```bash
ffmpeg -v error -y -i "src.mkv" -i "final.ass" -map 0:v -map 0:a -map 1 -c copy \
  -metadata:s:s:0 language=chi -metadata:s:s:0 "title=简中/原文 双语" -disposition:s:0 default "output.mkv"

python "${PLUGIN_ROOT}/scripts/verify_mkv_ass.py" "final.ass" "output.mkv"
```

If `verify_mkv_ass.py` reports `misplaced_packets > 0`, remux with `mkvmerge` and re-verify:
```bash
mkvmerge -o "output.mkv" --no-subtitles "src.mkv" --language 0:zho --default-track-flag 0:yes "final.ass"
python "${PLUGIN_ROOT}/scripts/verify_mkv_ass.py" "final.ass" "output.mkv"
```

### Hardsub Overlap Spot Check
If the source video has burned-in subtitles, always pass `-copyts` before `-i`:
```bash
ffmpeg -v error -y -ss 125 -copyts -i "src.mkv" -frames:v 1 -vf "scale=1920:1080,subtitles='final.ass',scale=960:540" "check_125.png"
```

## 8. CC Export, Bilibili Upload & Danmaku (`scripts/bili.py`)

```bash
# Local CC files (zh + original SRT, optional Bilibili .bcc)
python "${PLUGIN_ROOT}/scripts/export_cc.py" "final.bilingual.ass" -o "<dir>" --orig-lang en --bcc

python "${PLUGIN_ROOT}/scripts/bili.py" login            # QR login, once
python "${PLUGIN_ROOT}/scripts/bili.py" whoami
python "${PLUGIN_ROOT}/scripts/bili.py" upload "src.mkv" --title "…" --desc-file desc.txt --tags 科普,中英字幕 --tid 201 --cover "src.jpg" --source "<url>" --dry-run
python "${PLUGIN_ROOT}/scripts/bili.py" upload "p1.mkv" "p2.mkv" --part-titles "上,下" --title "…" --tags … --cover …   # multi-part
python "${PLUGIN_ROOT}/scripts/bili.py" status BV1xxx     # inspect archive state; not a CC gate
python "${PLUGIN_ROOT}/scripts/bili.py" cc BV1xxx "final.bilingual.ass" --orig-lang en --dry-run
python "${PLUGIN_ROOT}/scripts/bili.py" cc BV1xxx "final.bilingual.ass" --orig-lang en
python "${PLUGIN_ROOT}/scripts/bili.py" notes BV1xxx "final.bilingual.ass" --dry-run
python "${PLUGIN_ROOT}/scripts/bili.py" dm BV1xxx "注：史瓦西半径即事件视界半径" --time 125.0
```

`cc` submits the upper line as `zh` and the lower line as `--orig-lang`; `Note`/`Title` lines are merged into the cues they overlap so a single-track player still shows them. The subtitle endpoint's result is reported per track; `submitted` means accepted for processing, not approved or visible in the player. Archive state alone does not determine submission eligibility. Add `--page-index N` (from 0) for a later part of a multi-part video. The credential is read from `--cred <file>` (bilibili-mcp's `bili_credential.json` works unchanged), then `BILI_SESSDATA`/`BILI_JCT`, then `~/.config/dsh-bilingual-subtitles/bili_credential.json`.
