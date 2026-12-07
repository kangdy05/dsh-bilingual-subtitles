---
description: Publish finished bilingual subtitles to Bilibili — upload the source video if needed, submit zh + original CC tracks for review, post supplementary danmaku
argument-hint: "<final.bilingual.ass> (--video <source video>... | --bvid <BV id>) [--orig-lang en] [--notes]"
---

# Publish to Bilibili: `$ARGUMENTS`

Every Bilibili action here is public. Confirm the plan with the user before the first non-dry-run call. All commands are `python "${PLUGIN_ROOT}/scripts/bili.py" …` and print JSON.

1. **Login**: `whoami`. If it fails, run `login`, give the user the QR image path from its stderr, and wait for it to finish (up to 3 minutes).
2. **Video** (only with `--video` and no `--bvid`): `upload "<source video>" --title … --desc-file … --tags … --tid … --cover … [--source <original url>]`. Upload the untouched source, never a re-encode. Several files become one multi-part video; name the parts with `--part-titles "a,b"`. Run with `--dry-run` first. Keep the returned BV id.
3. **Archive status**: `status <BV>` reports archive review and part CIDs. Neither a non-public nor a rejected archive is a reason to skip the CC submission; the subtitle API response decides whether it was accepted.
4. **CC tracks**: `cc <BV> "<ass>" --orig-lang <bilibili lan code> --dry-run`, check cue counts and first/last cues against the ASS, then run it without `--dry-run`. For part N of a multi-part video add `--page-index N-1` (the same applies to `notes` and `dm`). It submits the Chinese upper line as `zh` and the original lower line as `--orig-lang`. `Note`/`Title` lines are merged into the cues they overlap.
5. **Supplementary danmaku** (when the user wants them, or with `--notes`):
   - every `Note` line of the ASS: `notes <BV> "<ass>" --dry-run`, show the list, then run without `--dry-run`;
   - extra context (term explanations, errata, background): `dm <BV> "<text ≤100 chars>" --time <seconds>`.
   Top yellow danmaku are the default. Danmaku cannot be deleted through this tool, so double-check text and time first.
6. Report the BV link, each CC track's cue count and API result, and the danmaku sent. `submitted` is not a review verdict or player visibility; report those only if separately verified. If the script's CC endpoint rejects the request, report its actual error and offer the authenticated Creator Center subtitle editor; do not automatically resubmit accepted tracks.
