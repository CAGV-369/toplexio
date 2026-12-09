<p align="center"><img src="assets/logo/toplexio-icon-512.png" width="128" alt="Toplexio"></p>

# Toplexio SOFIA

**Free, open preparation for the TOEFL ITP® exam inside Claude** (Claude desktop / Cowork plugin).

*Made for Sofia, who inspired it. Each exam gets its own Toplexio edition; SOFIA is the first one.*

Toplexio builds a personal plan from your target score, exam date and available time, then runs your daily sessions: Structure and Reading practice, Listening with real audio (Kokoro TTS, offline), Speaking with Claude's voice mode, spaced-repetition vocabulary and full timed mock tests. You can move your goal or exam date at any time and the plan adapts; a weekly pace review compares the pace you need with your real pace and suggests adjustments. After each lesson Claude can write you a 20-30 second video script that continues your story (sharing it is optional). Teaching adapts to each student: a short profile (age, school level, goal, learning style, comfort with English) sets tone, language mix, examples and block length, and feedback after each lesson ("I didn't get it", "explain it more simply") changes difficulty, adds mini lessons and schedules reviews. Every activity is logged in your own folder, and a dashboard shows your estimated score, projection and weak spots.

> TOEFL ITP is a registered trademark of ETS. This product is not endorsed or approved by ETS. All content is original. Scores are estimates.

## Español

Toplexio SOFIA es una preparación gratuita y abierta para el examen TOEFL ITP® dentro de Claude. Nació para Sofia, y cada examen tendrá su propia edición. Configuras tu meta, fecha y tiempo; Toplexio arma tu plan, te guía cada día, genera audio real para Listening, practica Speaking con el modo de voz de Claude, incluye simulacros completos y un dashboard con tu progreso. Todo se guarda en tu propia carpeta.

## Install

1. Claude desktop with a paid plan (Pro, Max, Team or Enterprise).
2. Customize > Plugins > Add marketplace, and enter the GitHub repository (`CAGV-369/toplexio`), or upload the `toplexio.zip` file.
3. Start a task, connect a folder for your data (for example `Documents/Toplexio`), and say "Start Toplexio" / "Empezar Toplexio".

Listening audio for the whole bank is included with the plugin. Personalized scripts that Claude writes for a student are spoken in the browser with Kokoro (nothing to install). Python Kokoro (`pip install kokoro soundfile`) is only needed by maintainers to pregenerate audio.

Works wherever Claude Cowork runs (macOS, Windows, Linux beta). On iPhone, iPad and Android, speaking, vocabulary and practice work while the desktop app is open on your computer.

## What is in the plugin

| Path | What |
|---|---|
| `skills/` | toplexio (daily session), setup, practice, listening, mock, speaking, vocab, story (video scripts), dashboard |
| `engine/toplexio.py` | Python standard-library engine: log, scores, plan, SM-2, bank, mocks, dashboard, TTS |
| `data/bank/` | Original bank: 40 structure items, 5 reading passages, 245 listening scripts (7 full mock Listening sections; levels 1-3, many topics) |
| `data/audio/` | Pregenerated listening audio (built once with `tools/build_audio.sh`) |
| `templates/` | Offline dashboard and listening player |
| `i18n/` | Interface text (en, es); other languages are generated on demand |
| `docs/bank-format.md` | How to add your own questions |
| `docs/teaching-style.md` | How the teaching adapts to each student (profile, feedback signals, rules) |

## Your data

Your folder holds `config.json`, `historial.jsonl` (one line per event: answers, sessions, mocks, speaking, vocabulary, settings), `plan.json`, `vocab.json`, `simulacros/`, `audio/`, `banco/` (your own questions) and `dashboard.html`, `perfil.json` and `adaptacion.json` (profile and teaching adjustments; age never leaves this folder), plus `videos/` (your video scripts). Nothing is sent anywhere.

## Development

    python3 -m unittest discover -s tests

License: MIT. See NOTICE.
