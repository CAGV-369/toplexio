---
name: toplexio-setup
description: Set up or change a Toplexio student profile for TOEFL ITP: target score, exam date, study days and minutes, languages, accent, and the starting point (diagnostic or previous score). Use on first use, when the student wants to change their goal or schedule, or when they report a previous TOEFL ITP or practice score.
---

# Toplexio: setup and starting point

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## First-time setup

1. `init` (creates `config.json`, `historial.jsonl` and the subfolders).
2. Show the first-run notice once, in the student's language, short and friendly (see `${CLAUDE_PLUGIN_ROOT}/LEGAL.md`), then log it with `log --type notice_shown --data '{"kind":"first_run"}'`:
   - Toplexio is free, independent study material. TOEFL ITP® is a registered trademark of ETS; Toplexio is not endorsed or approved by ETS.
   - Scores are estimates; they do not predict or guarantee an official result.
   - Explanations come from an AI (Claude) and can contain mistakes; when something looks wrong, ask or check it.
   - Progress files stay in the student's folder; what is typed or said in the chat is processed by Claude under Anthropic's terms.
   - Students under 18 should use Toplexio with a parent or guardian's knowledge.
3. Interview, one short question at a time, and save each answer with `config --set key=value`:
   - `ui_language` (ask first, in the language the student wrote in): code such as `es`, `en`, `pt`, `fr`.
   - `target_score` (310 to 677). Mention the CEFR cuts: B1 433, B2 543, C1 620.
   - `exam_date` (YYYY-MM-DD).
   - `study_days` (comma list of mon,tue,wed,thu,fri,sat,sun) and `minutes_per_day`.
   - `native_language`, `audio_accent` (american or british), `speaking` (true/false; the ITP has no speaking but it helps for studies abroad).
4. Learner profile (stored only in the student's folder, used to adapt the teaching; see `${CLAUDE_PLUGIN_ROOT}/docs/teaching-style.md`). Ask briefly and naturally, one at a time, and save with `profile set --set key=value ...`:
   - `name`: the name or nickname the student wants to see on the dashboard (optional).
   - `age` and `school_level` (primary, middle_school, high_school, university, graduate, working, other). Explain that the age stays only in their folder.
   - `exam_purpose` (e.g. "admission to high school program", "university", "job").
   - `learning_styles` (comma list: examples, rules, visual, practice_first, conversation, step_by_step). Offer them as simple choices ("Do you prefer to see examples first or the rule first?", asked in the student's language).
   - `english_comfort` from 1 (very uncomfortable) to 5 (very comfortable), and `interests` (comma list) for examples.
   - If the student is under 18, ask whether a parent or guardian authorizes publishing videos; save `guardian_ok_publish=true` only if the student says a guardian explicitly agreed. Otherwise video scripts are for practice only.
   The TOEFL ITP is designed for teenagers and adults; for a child under about 12, say kindly that it may be too early and that the material will be adapted as much as possible.
5. Starting point, `start_mode`:
   - **Previous score** (official ITP, ETS practice test, school placement): ask for the three section scores and the date, then
     `measure --kind baseline --listening N --structure N --reading N --date YYYY-MM-DD --source "<where>"`.
     If they only know the total, ask whether they remember sections; if not, split it evenly with `section_targets` logic (total × 3/10 per section) and say it is approximate.
   - **Diagnostic**: run a short mock with the **toplexio-mock** skill (`mock build` then grade), which records the result as `--kind mock`; then re-log the same section scores as `measure --kind diagnostic` so the dashboard labels it correctly.
6. `plan`. If `plan.status` is `exam_passed`, ask for the new exam date; if `exam_today` or `final_days`, switch to light review and rest advice. If `assumed_exam_date` is true, say the plan assumes 12 weeks until they set a date. Then explain the phases, the weekly blocks and the mock dates in plain words.
7. `dashboard` and tell the student where `dashboard.html` is (they open it in any browser).

## Interface language

`i18n/en.json` and `i18n/es.json` ship with the plugin. For any other `ui_language`, translate `${CLAUDE_PLUGIN_ROOT}/i18n/en.json` (same keys, keep `{n}` placeholders) and save it as `<student folder>/i18n/<code>.json`. The engine picks it up automatically.

## Changing the goal or the date later

The student can move the target score or the exam date at any time, up or down.
1. `goal check --target N --date YYYY-MM-DD` first, and explain the result in plain words: points needed, `required_per_week`, and the `level` (comfortable, demanding, very_demanding, unrealistic; `unknown` if there is no score yet). If it is unrealistic, say so honestly and offer alternatives (later date, lower target, more weekly time), but the decision is the student's.
2. `goal set --target N --date YYYY-MM-DD --reason "<their reason>"`. This records the change (history is never erased), archives the old plan in `planes/` and rebuilds the plan.
3. Explain what changed in the plan (phases, mock dates, weekly blocks) and run `dashboard`. The progress chart marks the date of the change.

Other settings go through `config --set`; changes to study days, minutes or speaking rebuild the plan automatically (`replanned: true`).
