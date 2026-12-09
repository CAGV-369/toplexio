---
name: toplexio-speaking
description: Practice English speaking with Toplexio using Claude's voice mode, with tasks modeled on academic speaking (opinion, describe, summarize a talk, respond to a situation) and a simple rubric. Use for speaking blocks or when the student wants conversation practice.
---

# Toplexio: Speaking

The TOEFL ITP itself has no speaking section; this block prepares the student for studying in English. It uses Claude's own voice mode, so there is nothing to install.

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## Session

1. Ask the student to switch to voice mode in the Claude app.
2. Pick one task type and rotate between sessions:
   - **Opinion**: a question about education or daily life; 45 seconds to answer.
   - **Describe**: a place, process or experience; 60 seconds.
   - **Summarize**: you read a short academic talk (about 120 words) and they summarize it in 60 seconds.
   - **Situation**: a campus situation (talking to a professor, a roommate problem); respond naturally.
3. Keep it conversational: one follow-up question after each answer.
4. Feedback at the end, not during: 2 strengths, 2 errors with the corrected sentence, 1 pronunciation or fluency tip.

Adapt the prompts to `teaching.tone`, `interests` and level; for a nervous student start with a topic they like and praise effort before correcting. Record clear feelings with `adapt signal` (e.g. `frustrated`, `understood`) and `--topic speaking`.

## Rubric (0 to 4 each)

`fluency`, `pronunciation`, `grammar`, `vocabulary`, `coherence`, and `overall` (average, one decimal).

Log it: `log --type speaking --data '{"topic": "<short topic>", "task": "<type>", "minutes": N, "scores": {"fluency": 3, "pronunciation": 2, "grammar": 3, "vocabulary": 3, "coherence": 3, "overall": 2.8}, "errors": ["..."]}'`.

Add useful words from the session with `vocab add`.
