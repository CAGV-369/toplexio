# Architecture

Toplexio is a **Claude plugin**: a set of skills (instructions Claude follows) plus a small Python engine that keeps the student's state. There is no server. Claude is the teacher; the engine is the gradebook.

```text
 Student ──chat / voice──▶ Claude (desktop app, Cowork)
                             │  reads skills/*/SKILL.md
                             │  runs python3 engine/toplexio.py --dir <folder> <command>
                             ▼
                   engine/toplexio.py  ──JSON──▶ Claude
                             │
            ┌────────────────┼──────────────────────────┐
            ▼                ▼                          ▼
  plugin folder (read-only)          student folder (read/write, private)
  data/bank, data/audio,             config.json, perfil.json, historial.jsonl,
  templates, i18n, assets            plan.json, vocab.json, simulacros/, ...
                                     dashboard.html, listening.html (offline)
```

## Components

| Path | Role |
|---|---|
| `.claude-plugin/` | `plugin.json` (name, version, description) and `marketplace.json` (lets Claude install from this GitHub repository and auto-update) |
| `skills/toplexio` | Entry point: opens every session, reads `status`, routes to the other skills, weekly pace review |
| `skills/toplexio-setup` | First-run notice, goal, schedule, learner profile, starting point (diagnostic or previous score), goal changes |
| `skills/toplexio-practice` | Structure & Written Expression and Reading practice with explanations |
| `skills/toplexio-listening` | Listening practice with the offline player |
| `skills/toplexio-speaking` | Speaking practice with Claude's voice mode |
| `skills/toplexio-vocab` | Spaced-repetition vocabulary (SM-2) |
| `skills/toplexio-mock` | Full timed mock tests and the diagnostic |
| `skills/toplexio-story` | Short video script after each lesson, optional publishing and achievements |
| `skills/toplexio-dashboard` | Builds and explains the progress dashboard |
| `engine/toplexio.py` | Standard-library engine: history log, scoring, plan, pace, SM-2, item bank, mocks, adaptive teaching, dashboard and player generation |
| `templates/` | `dashboard.html` and `player.html`; the engine injects data, translations, the embedded font and the logo |
| `i18n/` | Interface strings (`en`, `es`); Claude can generate other languages on demand |
| `data/bank/` | Original item bank (JSON) |
| `data/audio/american/` | Pregenerated listening audio |
| `assets/` | Logo files and the embedded font |
| `tools/` | Maintainer tools: audio generation with Python Kokoro, bank generators, CLI docs |
| `tests/` | Unit tests and simulated students |

## Design principles

1. **The student owns the data.** Everything is in their folder; the history is an append-only JSON Lines log, so the dashboard can always be rebuilt and nothing is lost when plans change.
2. **No installation for students.** The engine uses only the Python standard library that Claude's environment provides. Pages are single HTML files with embedded fonts and data that open offline.
3. **Claude teaches, the engine counts.** Skills tell Claude how to teach; the engine makes scores, plans and schedules deterministic and testable.
4. **Every command prints JSON**, including errors, so Claude can react without parsing free text.
5. **Honest numbers.** Scores use a linear conversion per section (official ETS tables are not public) and are always labeled as estimates. Pace thresholds are heuristics.

## Key models

- **Score.** Each section maps correct answers linearly to 31-68 (Reading 31-67); the total is (L + S + R) × 10 / 3, range 310-677. CEFR cuts (B1 433, B2 543, C1 620 total) come from ETS.
- **Plan.** From today to the exam date: setup week, foundations (~37%), exam format (~37%), mocks (remaining weeks) and a final taper week. Checkpoint mocks about every four weeks. Daily blocks are split by the student's minutes and max block length. Changing the goal, date or schedule archives the old plan in `planes/` and rebuilds it.
- **Pace.** Required points per week vs the real trend from diagnostic, baseline and mocks, plus plan adherence over 14 days, produce a status (ahead, on track, behind) and a suggested change.
- **Adaptive teaching.** The profile sets tone, language mix, examples and block length (`docs/teaching-style.md`). Lesson feedback signals (`adapt signal`) adjust per-topic difficulty, add mini lessons and schedule reviews.
- **Vocabulary.** SM-2 spaced repetition in `vocab.json`.

## Audio

- The bundled bank is spoken by Kokoro (Apache-2.0), generated once by maintainers on a local machine (`tools/build_audio.sh`) and shipped as compressed audio.
- Personalized scripts are spoken inside the browser by `kokoro-js`, downloaded on demand (see [PRIVACY.md](../PRIVACY.md)).
- Speaking practice uses Claude's own voice mode; Toplexio records only the student's self-assessment and minutes.

## Testing

```bash
python3 -m unittest discover -s tests      # engine unit tests
python3 tests/simulate_students.py         # end-to-end runs with simulated students and edge cases
```
