# Anchor Sheet & Subagent Brief Templates

Before splitting a long video into parallel translation chunks, the coordinator MUST produce `work/anchors.md` so every translator and reviewer shares one locked source of truth.

---

## 1. Film-Level Anchor Sheet (`work/anchors.md`)

### A. Concert / Live Show Template
```markdown
# Anchor Sheet: <Artist - Concert Title (City / Year)>

- **Source**: <URL or filename>, <resolution / duration>, <language>.
- **Profile**: `concert` (follow `concert-style.md` Five Iron Rules).

## 1. Setlist, Title Cards & Locked Chorus Hooks (100% Unified)
| # | Time Span | Chinese Title | Original Title (Cover Note) | Locked Chorus Hook | Tone / Register |
|---|---|---|---|---|---|
| 01 | 0:02:59–0:07:30 | 飞翔 | Flieger | 自由，自由，自由，我们乘风飞翔 | High-energy pop |

## 2. Context-Dependent Polysemous Words (No One-Size-Fits-All Literalism)
- `<term>`: Context A -> `<zh A>`; Context B -> `<zh B>` (Banned: `<bad literal>`)

## 3. Proper Nouns & Audience Sing-Along Spans
- People / Places / Band: ...
- Confirmed `[观众接唱]` spans: ...
```

### B. Science / Engineering / Interview Template
```markdown
# Anchor Sheet: <Channel - Video Title>

- **Source**: <URL or filename>, <resolution / duration>, <language>.
- **Profile**: `sci` (follow `sci-style.md`).
- **Voice & Register**: <e.g., conversational first-person explainer, rigorous terminology>.

## 1. People, Brands & Proper Nouns (100% Unified)
| Original | Locked Chinese | Notes |
|---|---|---|
| Alice / Bob | 爱丽丝 / 鲍勃 | Thought-experiment observers |

## 2. Core Technical Glossary (100% Unified)
| Original | Locked Chinese | Notes / Avoid |
|---|---|---|
| event horizon | 事件视界 | Short form "horizon" -> 视界 |

## 3. Recurring Key Phrases & Quotes
- Key thesis: `<original>` -> `<locked Chinese>`
- Direct quotes: ...

## 4. Confirmed ASR / Source Typos (`orig_fix`)
- `i=<index>`: `<wrong>` -> `<correct>` (basis: <reason>)
```

---

## 2. Delegating Subagents

- **Researcher (`subtitle-researcher`)**: Use for concerts without verified lyrics/setlists. Verify setlist, covers, `[观众接唱]` spans, and ASR errors before locking `work/anchors.md`.
- **Translators (`subtitle-translator`)**: Spawn one per chunk on complete song/chapter boundaries (110–190 cues each). Pass the style guide path, `work/anchors.md`, `chunk_NN.in.jsonl`, target `chunk_NN.out.jsonl`, and the exact `xlate_chunks.py check` command.
- **Independent Reviewer (`subtitle-reviewer`)**: Spawn fresh agent(s) that did **not** translate any chunk. For >600 cues, split `work/view.txt` into first-half and second-half parallel reviewers. Require output strictly as changed-only `fixes.jsonl`.
