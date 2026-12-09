---
name: toplexio-vocab
description: Review and add English vocabulary with spaced repetition (SM-2) in Toplexio. Use for vocabulary blocks, when the student wants to save a word, or when they ask what words to review.
---

# Toplexio: Vocabulary

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## Review

1. `vocab due --limit 20`.
2. For each card: show the word; the student gives the meaning or uses it in a sentence; then reveal `meaning` and `example`.
3. Grade 0 to 5 (5 perfect, 3 correct with effort, below 3 wrong) and run `vocab review --word "<word>" --quality N`.

## Add

`vocab add --word "<word>" --meaning "<short meaning, in the student's native language if they prefer>" --example "<English sentence>" --source "<structure|reading|listening|speaking>"`.

Prefer academic words that appear in TOEFL ITP passages (science, history, social sciences) and words the student missed in practice.

`vocab stats` for a summary.
