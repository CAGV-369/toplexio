---
name: toplexio-practice
description: Practice TOEFL ITP Structure and Written Expression (sentence completion and error identification) and Reading with Toplexio, logging every answer. Use for structure, grammar or reading practice blocks, or when the student asks for exercises.
---

# Toplexio: Structure and Reading practice

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## Getting questions

- Structure: `bank pick --section structure [--qtype completion|error] --n 10`. Unseen items come first.
- Reading: `bank pick --section reading --n 1` returns a passage with its questions.
- Answers are hidden. Get them only after the student answers: `key --ids id1,id2,...`.
- If the bank runs low, write new original items in the bank format (see `${CLAUDE_PLUGIN_ROOT}/docs/bank-format.md`), save them to `<student folder>/banco/generated-<date>.json`, and run `bank validate --file <path>` before using them. Never copy ETS questions.

## Presenting

- Completion: show the stem with the blank and options (A) to (D).
- Error identification: rebuild the sentence from `parts`, underlining the four marked segments as **A**, **B**, **C**, **D**; ask which one must be changed.
- Reading: show the passage with numbered lines or paragraphs, then the questions one by one or all together, as the student prefers.
- Exam rhythm: Structure is about 37 seconds per question; Reading about 66 seconds. In later phases, ask the student to time themselves.

## Adapting while you teach

Explain following `teaching` from `status` (see `${CLAUDE_PLUGIN_ROOT}/docs/teaching-style.md`). If the student says they did not understand, try once more with a different approach (simpler words, more of their language, a new example from their interests); if it still does not click, `adapt signal --kind not_understood --topic <topic> --section <section>` and follow the actions (usually a mini lesson now and a review in 2 days). "Explain it more simply" → `adapt signal --kind simpler`. After every 10 logged answers run `adapt review`.

## After each answer

1. `answer --item <id> --section <structure|reading> --qtype <type> --skill <skill from key> --given <A-D> --correct <true|false> --seconds <if known> --error-type <short label>`
   - `--error-type`: a short, reusable label for what went wrong (e.g. `subject-verb agreement`, `parallel structure`, `reduced clause`, `vocabulary in context`, `inference`). Reuse labels so the dashboard groups them.
2. Explain briefly why the right answer is right and why theirs is wrong, using the `explanation` from `key`, adapted to the student's level and native language.
3. Offer 1 to 3 useful words for vocabulary (toplexio-vocab, `vocab add`).

After 10 questions or a passage, summarize: score, pattern of errors, one tip.
