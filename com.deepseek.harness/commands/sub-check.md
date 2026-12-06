---
description: Run mechanical, chorus-drift, and anti-translationese QA checks on a bilingual ASS subtitle file
argument-hint: "<subtitle.ass> [concert|sci] [--media <video>]"
---

# Bilingual Subtitle QA Check

Target: `$ARGUMENTS`

1. If `$ARGUMENTS` is empty, ask the user for the `.ass` file path.
2. Infer `--profile` (`concert` if `Song` style exists, otherwise `sci`) unless specified in `$ARGUMENTS`.
3. Run:
   ```bash
   python "${PLUGIN_ROOT}/scripts/check_ass.py" "<subtitle.ass>" --profile <concert|sci> --smell [--drift] [--media "<video>"]
   ```
4. Present a concise, actionable audit report:
   - Total cues by style and overall pass/fail status
   - Every **error** and **smell_blacklist** hit with line number and exact suggested fix
   - Grouped summary of **warnings** (`smell_euro_subj`, `smell_inverted`, `smell_ai_filler`, `drift`, line length/CPS) with top rewrite suggestions
5. Ask the user if they want the flagged issues automatically fixed via `review_fixes.py apply`.
