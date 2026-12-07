# English Set — Scope and Status

**This is not a translation of the Indonesian set.** English AI-slop markers
do not map onto Indonesian ones, and the fix for each language is different.

## What works today

| Component | English support |
|---|---|
| `lint_id.py` | **Indonesian only.** Do not run on English text. |
| `slop_scan.py` | Indonesian catalog only. Phrases will not match English. |
| `specificity_gate.py` | ~60% effective. Claim and evidence patterns are Indonesian; English superlatives (`best`, `highest`) are not caught. |
| `manuscript_check.py` | Inherits the above. |
| `terminology_ledger.py` | **Fully works** — language-agnostic. |
| `docx_track_changes.py` | **Fully works** — language-agnostic. |

## What this directory provides

Reference guidance only, for when the author writes in English or needs an
English abstract. The rules are advisory; nothing here is machine-enforced
yet.

| File | Covers |
|---|---|
| `register-and-voice.md` | Modern academic English register, passive vs active, hedging |
| `ai-slop-catalog.md` | English slop phrases with replacements |

## Why not just translate

Three concrete divergences that make translation wrong:

| Feature | Indonesian | English |
|---|---|---|
| Passive voice | Preferred in Methods | Discouraged; active preferred |
| Em dash for apposition | Not conventional | Standard |
| Author pronoun | Avoid `saya`; prefer passive | `We` is normal and expected |
| Sentence length | 18–28 words typical | 15–25 words typical |
| Nominalisation | Heavy (fix: unwrap) | Heavy (same fix) |
| Hedging | `dapat dikatakan bahwa` | `it can be said that` (both fatal) |

The shared problem is nominalisation and hedging. The divergent problem is
voice and punctuation. Treat them as two rule sets, not one.

## Roadmap

An English linter would need:

1. `rules_en.py` with ~40 rules (different code space: `EN001`…)
2. `slop-katalog-en.json`
3. English claim/evidence patterns in `specificity_gate.py`
4. A separate eval corpus

Until that exists, use the reference files as a checklist and rely on
`specificity_gate.py` for the structural gate — vagueness is the same
disease in both languages.