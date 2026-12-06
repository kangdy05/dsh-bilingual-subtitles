---
description: Deeply rework an existing bilingual ASS subtitle file to eliminate translationese while preserving clean timings
argument-hint: "<existing.ass> [concert|sci]"
---

# Bilingual Subtitle Anti-Translationese Rework

Target: `$ARGUMENTS`

Rework the provided `.ass` subtitle file using the `bilingual-subtitles` skill (`${PLUGIN_ROOT}/skills/bilingual-subtitles/SKILL.md`) and its anti-translationese guidelines (`${PLUGIN_ROOT}/skills/bilingual-subtitles/references/concert-style.md` or `sci-style.md`).

## Steps

1. **Back up & inspect**:
   - If `$ARGUMENTS` is empty, ask the user for the `.ass` file path and genre (`concert` or `sci`).
   - Copy the original `.ass` to `<name>.bak.ass` before making any edits.
   - Run baseline QA: `python "${PLUGIN_ROOT}/scripts/check_ass.py" "<file.ass>" --profile <concert|sci> --smell` (add `--drift` for concert).
2. **Lock `work/anchors.md`**:
   - Export `work/view.txt` via `python "${PLUGIN_ROOT}/scripts/review_fixes.py" view "<file.ass>" -o "work/view.txt"`.
   - Lock terminology, song titles/Hooks, recurring expressions, and any remaining ASR errors in `work/anchors.md`.
3. **Full polish & independent review**:
   - Delegate `subtitle-reviewer` agent(s) (split into two halves if >600 cues) to rewrite Europeanized subjects, trailing clauses, literalisms, AI filler, and stiff dialogue into idiomatic Chinese, outputting only changed entries to `work/fixes.jsonl`.
   - Apply fixes with `python "${PLUGIN_ROOT}/scripts/review_fixes.py" apply "<file.ass>" "work/fixes.jsonl" -o "<output.ass>"`.
   - For concerts, run `concert_dress.py` if title cards or Song/Talk colors need updating.
4. **Final QA**:
   - Re-run `check_ass.py` with `--smell` (and `--drift` for concert) until **0 errors** and **0 blacklist hits**.
   - Report before/after QA metrics, total revised lines, and 3–5 concrete before-vs-after examples.
