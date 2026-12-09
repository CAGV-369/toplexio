---
name: toplexio-mock
description: Run a full timed TOEFL ITP mock test (Listening 35 min, Structure 25 min, Reading 55 min) or a short diagnostic with Toplexio and grade it into estimated section and total scores. Use on scheduled mock dates, for the diagnostic, or when the student asks for a simulation.
---

# Toplexio: mock tests and diagnostic

Mock tests are included for every student, free, from the first version.

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## Build

`mock build` creates `simulacros/mock-<date>.json` with the blueprint 50 listening (A 30, B 8, C 12), 40 structure (15 completion, 25 error), 50 reading (5 passages × 10). If the bank is too small it builds a shorter mock and returns a warning; tell the student the estimate is less reliable.

## Run, in exam order and with the official times

1. **Listening (35 min).** For each script in `listening_scripts`: `tts` it, then `player --scripts ... --max-plays 1`. The student answers in the chat by question id or number.
2. **Structure (25 min).** `mock show --mock <id> --section structure` returns the 40 items without answers; present them all.
3. **Reading (55 min).** `mock show --mock <id> --section reading`; show each passage and its questions.

Tell the student the start and end time of each section and ask them not to pause. Do not give feedback until the end.

## Grade

Save the answers as JSON `{"<question id>": "A"}` (letters A-D, or option index 0-3) in `simulacros/<mock id>-answers.json`, then `mock grade --mock <mock id> --answers <that file>`. This logs every answer and the mock score.

Report: total, sections, CEFR, distance to target, the 3 most frequent error types and what changes in the plan. Then `plan` (the plan adapts to the new gaps) and `dashboard`.

Scores are estimates (linear conversion; ETS conversion tables are not public). Always say so.

## Diagnostic

Same as a mock. If the student has little time, a half mock is acceptable; after grading, log `measure --kind diagnostic` with the section scores returned.
