---
name: bilingual-subtitles
description: >-
  Produce or rework high-craft bilingual subtitles (Simplified Chinese on top,
  original language on bottom, ASS format) for concerts, live performances,
  science/engineering explainers, and interviews. Use when the user provides a
  video URL, local video/audio file, or existing subtitle file and asks for
  bilingual subtitles, translationese cleanup, or soft-sub MKV muxing.
---

# Bilingual Subtitles Production Workflow

Produces publication-grade bilingual ASS subtitles (Simplified Chinese upper line, original language lower line) through a disciplined 5-step pipeline: **Source & Skeleton -> Lock Anchors -> Parallel Chunk Translation -> Independent Review & QA -> Soft-Sub MKV Delivery**.

All bundled helper scripts live in `${PLUGIN_ROOT}/scripts/`. First-time users can verify dependencies via `python "${PLUGIN_ROOT}/scripts/check_env.py"`.

## 1. Choose Genre & Style Guide

Select the matching style guide before writing any translation:

| Genre | Style Guide (relative to this skill) | QA Command | Best For |
|---|---|---|---|
| Concert / Live Stage | [references/concert-style.md](references/concert-style.md) | `check_ass.py --profile concert --drift --smell` | Concerts, music festivals, live shows, singing programs |
| Science / Engineering / Interview | [references/sci-style.md](references/sci-style.md) | `check_ass.py --profile sci --smell` | YouTube explainers, tech talks, science history, interviews |

### Non-Negotiable Quality Floor
Passing mechanical checks with 0 errors is necessary, **not** sufficient. Every translation must satisfy three aesthetic rules:
1. **Eliminate Europeanized subjects and trailing clauses**: Do not carry abstract inanimate subjects ("我的渴望不会失去你", "该设计允许火箭……") or English trailing `when/because/if` clauses into Chinese. Rewrite using natural Chinese subject flow and cause-before-effect ordering.
2. **No dictionary literalism**: Translate polysemous words by context and emotional register; reject stiff dubbing phrases ("亲爱的们", "多说无益", "不堪一击").
3. **No AI announcer cliches**: Avoid empty filler and four-character padding ("奇迹本身", "由衷感恩", "无比", "万分", "悄然").

---

## 2. Inputs & Default Deliverables

| Input | First Step | Default Output |
|---|---|---|
| Video URL or Bilibili BV id | `fetch_media.py` (Bilibili goes through `bili.py download` with the login cookie; other sites through yt-dlp) | Reviewed `<name>.bilingual.ass` + lossless soft-sub `<name>.bilingual.mkv` |
| Local video/audio + subtitle/transcript | Inspect streams/duration with `ffprobe`, build skeleton | Reviewed `.bilingual.ass` + soft-sub `.bilingual.mkv` (ASS-only if audio-only) |
| Local video/audio without subtitles | Check embedded subtitle streams; otherwise Whisper with `transcribe.py` | Full bilingual `.bilingual.ass` + soft-sub `.bilingual.mkv` |
| Existing bilingual `.ass` (rework) | Back up original, strip old `Title` cards, lock anchors, polish all lines | Reworked `.bilingual.ass` (remux MKV if video is provided) |

- **Default delivery**: Never burn in hard subtitles unless explicitly requested. Deliver UTF-8 reviewed ASS (`<name>.bilingual.ass`) and stream-copied soft-sub MKV (`<name>.bilingual.mkv`) verified for packet interleaving.
- **Publishing** (after the user confirms): upload the untouched source video to Bilibili with `bili.py upload`, then submit two CC tracks for subtitle review with `bili.py cc` (Chinese upper line as `zh`, original lower line as its language) and optionally post supplementary danmaku. See `/sub-upload`.

---

## 3. Five-Step Workflow

Full cross-platform commands are documented in [references/tools.md](references/tools.md); anchor sheet and subagent briefing templates are in [references/brief-template.md](references/brief-template.md).

### Step 1: Source, Timeline & Transcript Verification
1. **Acquire media & subtitles**: `python "${PLUGIN_ROOT}/scripts/fetch_media.py" "<URL or BV id>" -o "<dir>"`. It saves the best video+audio as MKV, the JPG cover, `<id>.info.json` (chapters) and the best original-language subtitle, and prints JSON with their paths.
   - **Bilibili**: logged in (`bili.py login`) it gets the highest quality the account can play and the uploader's CC subtitles; anonymous it falls back to low quality and no subtitles. Bilibili does not mark which manual track is the original, so pass `--sub-lang <code>` when the video has several. Multi-part videos download every part (`<BV>_pNN.mkv`) unless the URL has `?p=N`; pick parts with `bili.py download --pages 1,3-5`. To see parts, subtitle tracks and the heights this login can really download (`downloadable`), run `bili.py probe <BV>` first. `bili.py download --danmaku` also saves the danmaku XML, which can help translators with names and in-jokes.
   - **YouTube and others**: manual subtitles first, then YouTube `<lang>-orig` auto captions (word-timed; clean them with `ytclean.py`). On a bot-check error, retry with `--cookies-from-browser <browser>`.
   - Do not run full-video decode checks; the `ffprobe` summary in the JSON is enough.
2. **If no usable subtitles exist**: `python "${PLUGIN_ROOT}/scripts/transcribe.py" "<video>" -o work/whisper.json --language <code>`. It uses faster-whisper on an NVIDIA GPU, openai-whisper when CUDA libraries are missing, and CPU otherwise (slow, about real time). VAD stays off so singing is not dropped. On long concerts, transcribe a 60-second `--start/--duration` sample first to check language and quality.
3. **Concert lyric check**: For concerts, delegate `subtitle-researcher` to verify the official setlist, cover attributions, and ASR errors against the live audio (never fabricate skipped lyrics; preserve ad-libs as sung).
4. **Build skeleton**:
   ```bash
   python "${PLUGIN_ROOT}/scripts/make_skeleton.py" "<source.vtt|whisper.json>" --profile concert|sci --media "<video>" -o "work/skeleton.ass"
   ```
   Inspect `gaps_over_30s`; re-transcribe suspicious speech/singing gaps with `--start <seconds> --duration 15`, and merge the result by time.

### Step 2: Lock the Film-Level Anchor Sheet (`work/anchors.md`)
**Never split chunks for parallel translation before locking `work/anchors.md`!**
- **Concerts**: Full setlist with timestamps, Chinese & original song titles, cover attributions, locked chorus Hooks (100% consistent across MC intros, title cards, and lyrics), context-specific translations for recurring polysemous words, guest/band names, and confirmed `[观众接唱]` spans.
- **Science / Interviews**: Locked glossary of technical terms, people/brands, recurring thesis statements, famous quotes, and confirmed ASR typos requiring `orig_fix`.

### Delegation rules (hard limits)
Never hard-code a model or provider name in this workflow or in any briefing; pick from whatever is available in the current session.
1. **Reviewer = the strongest model available right now.** It is the last quality gate. **Translators = a cheaper, faster tier**, all on the same model. The role cards default to `model: inherit`, so set the model explicitly on each dispatch. The lead agent does not translate chunks itself.
2. **Reviewer count**: exactly **1** for ≤ 600 cues; **2** (first half / second half) for > 600 cues. **Never more than 2**, and never several reviewers on the same span for "cross-checking".
3. **Translator count** = number of chunks, nothing extra. **At most 1** `subtitle-researcher`, which never translates.
4. **If a model fails** (quota exhausted, rate limit, errors), switch to another available model of the same relative tier (reviewer tier ≥ translator tier) and continue. Do not stall waiting for a specific model.

### Step 3: Parallel Chunk Translation
1. Split `work/skeleton.ass` on **complete song or chapter boundaries** (110–190 cues per chunk; **never split one song across two translators**):
   ```bash
   python "${PLUGIN_ROOT}/scripts/xlate_chunks.py" split "work/skeleton.ass" --at 0:10:00,0:22:00 -d "work/chunks"
   ```
2. Delegate chunks in parallel to `subtitle-translator` agents. Pass each translator:
   - The genre style guide (`concert-style.md` or `sci-style.md`)
   - `work/anchors.md`
   - Its chunk input `work/chunks/chunk_NN.in.jsonl` and target output `work/chunks/chunk_NN.out.jsonl`
3. Each translator must run chunk self-check (`xlate_chunks.py check ... --part NN --profile concert|sci`) and achieve **0 errors, 0 blacklist hits** before returning.
4. Merge all chunks:
   ```bash
   python "${PLUGIN_ROOT}/scripts/xlate_chunks.py" merge "work/skeleton.ass" -d "work/chunks" -o "work/draft.ass" --log "work/merge.md"
   ```

### Step 4: Independent Review + Dual QA Gate
1. Export a compact review view (skips `Title`/`Note` lines):
   ```bash
   python "${PLUGIN_ROOT}/scripts/review_fixes.py" view "work/draft.ass" -o "work/view.txt"
   ```
2. Delegate to fresh `subtitle-reviewer` agent(s) that **did not participate in translation**, following the delegation rules above (1 reviewer, or 2 halves over 600 cues).
3. Reviewers output only changed lines to `work/fixes.jsonl`; apply them in one shot:
   ```bash
   python "${PLUGIN_ROOT}/scripts/review_fixes.py" apply "work/draft.ass" "work/fixes.jsonl" -o "work/reviewed.ass"
   ```
4. **Concert dressing** (concert profile only): Prepare `work/titles.tsv` (`<time>\t<zh_title>\t<orig_title>`) and run `concert_dress.py` for Song/Talk color separation and 5-second amber top title cards.
5. **Final QA Gate**:
   ```bash
   python "${PLUGIN_ROOT}/scripts/check_ass.py" "final.ass" --profile concert --media "<video>" --drift --smell
   # or for sci:
   python "${PLUGIN_ROOT}/scripts/check_ass.py" "final.ass" --profile sci --media "<video>" --smell
   ```
   - `errors` MUST be **0**.
   - `smell_blacklist` MUST be **0**.
   - `drift` MUST be **0** (except intentional live lyric changes, noted in delivery summary).
   - Every `smell_inverted` / `smell_euro_subj` / `smell_ai_filler` warning must be reviewed and resolved or explicitly justified.

### Step 5: Lossless MKV Mux, CC Export & Upload Delivery
1. Stream-copy mux without re-encoding:
   ```bash
   ffmpeg -v error -y -i "<source_video>" -i "<final.ass>" -map 0:v -map 0:a -map 1 -c copy \
     -metadata:s:s:0 language=chi -metadata:s:s:0 "title=简中/原文 双语" -disposition:s:0 default "<output.mkv>"
   ```
2. Verify 1:1 cue parity and physical packet interleaving:
   ```bash
   python "${PLUGIN_ROOT}/scripts/verify_mkv_ass.py" "<final.ass>" "<output.mkv>"
   ```
   If `misplaced_packets > 0`, remux with `mkvmerge` and re-verify.
3. Export non-overlapping dual-track CC subtitles (`.zh.srt` + `.<orig>.srt`, plus optional `--bcc` for Bilibili JSON):
   ```bash
   python "${PLUGIN_ROOT}/scripts/export_cc.py" "<final.ass>" -o "<dir>" --orig-lang <en|ja|de|fr> --bcc
   ```
4. **Publishing** (only after the user confirms; it is public):
   ```bash
   python "${PLUGIN_ROOT}/scripts/bili.py" upload "<source video>" --title "…" --desc-file desc.txt --tags 科普,中英字幕 --tid 201 --cover "<thumbnail.jpg>" --source "<original url>"
   python "${PLUGIN_ROOT}/scripts/bili.py" status <BV>        # inspect archive state; not a CC gate
   python "${PLUGIN_ROOT}/scripts/bili.py" cc <BV> "final.ass" --orig-lang en
   python "${PLUGIN_ROOT}/scripts/bili.py" notes <BV> "final.ass"          # optional: Note lines as top danmaku
   python "${PLUGIN_ROOT}/scripts/bili.py" dm <BV> "注：……" --time 125.0    # optional: one supplementary danmaku
   ```
   Upload the untouched source, never the soft-sub MKV or a re-encode. The description carries the original link and author plus Chinese chapter titles.
5. If the source video has burned-in hardsubs, sample 2–3 frames with `ffmpeg -ss <sec> -copyts -i <video> -frames:v 1 -vf "subtitles='final.ass'"` to confirm no overlap.

---

## 4. Bundled References & Examples

- Style guides: [references/concert-style.md](references/concert-style.md), [references/sci-style.md](references/sci-style.md)
- Tooling & commands: [references/tools.md](references/tools.md)
- Anchor & brief templates: [references/brief-template.md](references/brief-template.md)
- Examples: [references/examples/demo_ZH-JA.ass](references/examples/demo_ZH-JA.ass), [references/examples/sci_demo_EN.ass](references/examples/sci_demo_EN.ass), [references/examples/sci-fanwen.md](references/examples/sci-fanwen.md)
