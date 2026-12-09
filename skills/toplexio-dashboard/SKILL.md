---
name: toplexio-dashboard
description: Build and explain the Toplexio progress dashboard (estimated score vs target, section scores, history and projection, plan, study time, errors, vocabulary, speaking). Use when the student asks how they are doing, for their progress, stats or dashboard.
---

# Toplexio: Dashboard

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

1. `dashboard` writes `<student folder>/dashboard.html`, a single offline file the student opens in any browser. It is regenerated from `historial.jsonl` every time, so it is always current.
2. Tell the student where the file is and summarize in 3 to 5 lines: score vs target, projection (if there are two or more measures), streak and minutes vs planned, top error type, one recommendation.
3. The **Pace** card shows required vs real pace, plan adherence and up to 3 recommendations. If they are behind, follow the pace review in the **toplexio** skill and apply changes only if the student agrees.
