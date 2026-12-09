# Toplexio SOFIA

**Free, open preparation for the TOEFL ITP® exam inside Claude** (Claude desktop / Cowork plugin).

*Made for Sofia, who inspired it. Each exam gets its own Toplexio edition; SOFIA is the first one.*

Toplexio builds a personal plan from your target score, exam date and available time, then runs your daily sessions: Structure and Reading practice, Listening with real audio (Kokoro TTS, offline), Speaking with Claude's voice mode, spaced-repetition vocabulary and full timed mock tests. You can move your goal or exam date at any time and the plan adapts; a weekly pace review compares the pace you need with your real pace and suggests adjustments. After each lesson Claude can write you a 20-30 second video script that continues your story (sharing it is optional). Every activity is logged in your own folder, and a dashboard shows your estimated score, projection and weak spots.

> TOEFL ITP is a registered trademark of ETS. This product is not endorsed or approved by ETS. All content is original. Scores are estimates.

## Español

Toplexio SOFIA es una preparación gratuita y abierta para el examen TOEFL ITP® dentro de Claude. Nació para Sofia, y cada examen tendrá su propia edición. Configuras tu meta, fecha y tiempo; Toplexio arma tu plan, te guía cada día, genera audio real para Listening, practica Speaking con el modo de voz de Claude, incluye simulacros completos y un dashboard con tu progreso. Todo se guarda en tu propia carpeta.

## Install

1. Claude desktop with a paid plan (Pro, Max, Team or Enterprise).
2. Customize > Plugins > Add marketplace, and enter the GitHub repository (`owner/toplexio`), or upload the `toplexio.zip` file.
3. Start a task, connect a folder for your data (for example `Documents/Toplexio`), and say "Start Toplexio" / "Empezar Toplexio".

Listening audio is included with the plugin. Kokoro (`pip install kokoro soundfile`) is only needed for the British accent or new scripts.

Works wherever Claude Cowork runs (macOS, Windows, Linux beta). On iPhone, iPad and Android, speaking, vocabulary and practice work while the desktop app is open on your computer.

## What is in the plugin

| Path | What |
|---|---|
| `skills/` | toplexio (daily session), setup, practice, listening, mock, speaking, vocab, story (video scripts), dashboard |
| `engine/toplexio.py` | Python standard-library engine: log, scores, plan, SM-2, bank, mocks, dashboard, TTS |
| `data/bank/` | Original starter bank: 40 structure items, 3 reading passages, 16 listening scripts |
| `data/audio/` | Pregenerated listening audio (built once with `tools/build_audio.sh`) |
| `templates/` | Offline dashboard and listening player |
| `i18n/` | Interface text (en, es); other languages are generated on demand |
| `docs/bank-format.md` | How to add your own questions |

## Your data

Your folder holds `config.json`, `historial.jsonl` (one line per event: answers, sessions, mocks, speaking, vocabulary, settings), `plan.json`, `vocab.json`, `simulacros/`, `audio/`, `banco/` (your own questions) and `dashboard.html`, plus `videos/` (your video scripts). Nothing is sent anywhere.

## Development

    python3 -m unittest discover -s tests

License: MIT. See NOTICE.
