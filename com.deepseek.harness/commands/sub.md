---
description: Bilingual subtitles end to end — download, transcribe if needed, translate, review, QA, soft-sub MKV, then (after confirmation) upload to Bilibili with zh/original CC tracks
argument-hint: "<video-url | BV id | local file> [concert|sci] [--no-upload]"
---

# Bilingual subtitles: `$ARGUMENTS`

Follow the `bilingual-subtitles` skill (`${PLUGIN_ROOT}/skills/bilingual-subtitles/SKILL.md`). Scripts live in `${PLUGIN_ROOT}/scripts/`; call them with the Python that `check_env.py` reports. If `$ARGUMENTS` is empty, ask for the URL or file.

1. **Setup gate.** Run `python "${PLUGIN_ROOT}/scripts/check_env.py"`. Stop and show the install commands if a required tool is missing.
2. **Work directory.** `<downloads>/<video id or file stem>/`, with intermediates in `work/`. Reuse files that already exist there instead of redoing finished steps.
3. **Source.**
   - URL / BV id: `python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<url>" -o "<dir>"`. On a YouTube bot-check error, ask which browser the user is logged in with and retry with `--cookies-from-browser <browser>` (or `--cookies <file>`).
   - Bilibili: run `bili.py probe "<url>"` first. It shows the parts, the subtitle tracks, `downloadable` (heights this login can really get; `accept_description` is only the site's list) and `is_own`. If `is_own` is true the user is subtitling their own video: publish with `/sub-upload --bvid` instead of re-uploading, and download only what the work needs (`--subs-only` when existing subtitles are good enough, a low `--max-height` when audio is needed for Whisper or checking). If it has several parts, ask which ones unless the user said, then use `bili.py download --pages …`. If it has several manual subtitle tracks, pass the original language as `--sub-lang`. If `whoami` fails, log in first (step 7) so the download is not limited to low quality.
   - Local file: probe it with `ffprobe`; look for embedded subtitle streams first.
   - No usable original-language subtitles: `transcribe.py` with `--language`. On CPU it runs about real time, so tell the user how long to expect. Try a 60-second `--start/--duration` sample first on concerts.
4. **Genre.** Use the argument if given; otherwise decide `concert` or `sci` from title, chapters and content, and say which you chose.
5. **Skeleton → anchors → parallel translation → independent review → QA → MKV**, exactly as the skill's steps 1–5 describe. Delegate with the plugin's `subtitle-researcher`, `subtitle-translator` and `subtitle-reviewer` roles. The QA gate (`check_ass.py`) must report 0 errors and 0 blacklist hits before delivery.
6. **Deliver locally**: `<name>.bilingual.ass`, verified `<name>.bilingual.mkv`, and the CC files from `export_cc.py`. Report paths, cue counts, QA numbers and every ASR correction.
7. **Publish** (skip with `--no-upload`, or when `probe` reported `is_own` — then go straight to `/sub-upload` with its BV id):
   - Show the user the planned title, zone, tags, cover, description (original link, author, chapters in Chinese) and the supplementary danmaku list, and **ask for confirmation**. Uploading is public.
   - `python "${PLUGIN_ROOT}/scripts/bili.py" whoami`; if not logged in, run `login` and show the user the QR image path it prints.
   - Upload the **untouched downloaded source video**, not the MKV with soft subs: `bili.py upload "<source video>" --title … --desc-file … --tags … --tid … --cover "<thumbnail>" --source "<original url>"`. For a multi-part source pass every part file in order with `--part-titles`. Run it with `--dry-run` first and check the plan.
   - Run `bili.py status <BV>`. If `ready_for_cc` is true, continue with steps 4–6 of `/sub-upload` (`${PLUGIN_ROOT}/com.deepseek.harness/commands/sub-upload.md`): CC dry-run, CC submit, then the danmaku the user already confirmed. If review is still pending, tell the user to run `/sub-upload "<ass>" --bvid <BV>` later (schedule it only if the user asks).
