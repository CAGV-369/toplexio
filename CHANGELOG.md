# Changelog

All notable changes to Toplexio SOFIA. Versions follow [Semantic Versioning](https://semver.org/); dates are 2026.

## [0.6.0] - December 9

### Added
- **Brand identity.** Mountain logo with a nod to Monterrey's Cerro de la Silla (flag at the summit, rising sun, dotted path); horizontal, vertical, wordmark, icon and one-color versions in `assets/logo/`.
- "Amanecer" palette (indigo to petroleum with an amber accent) and a "Día claro" light variant.
- Atkinson Hyperlegible font (SIL OFL), embedded in the dashboard and listening player so they work offline.
- Brand manual (Spanish PDF) and English brand guidelines in `docs/brand/`.
- Optional student `name` in the profile, shown in the dashboard greeting.
- First-run notice in setup (ETS, estimated scores, AI mistakes, privacy, minors).
- Legal and project documents: `LEGAL.md`, `PRIVACY.md`, `TRADEMARKS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, user guide, architecture and engine CLI reference.

### Changed
- Dashboard and listening player recolored to the brand palette; the previous pink/orange gradient was removed.
- README rewritten with screenshots, installation, features, data and legal sections.

## [0.5.0] - December 9

### Added
- Adaptive teaching: learner profile (`perfil.json`), teaching-style rules (`docs/teaching-style.md`) and `adapt signal|review|show|reset`, which change difficulty, add mini lessons and schedule reviews from lesson feedback.
- Minors without guardian consent cannot mark videos for publication.

## [0.4.1] - December 9

### Added
- Listening bank of 245 original scripts with bundled audio (Kokoro), enough for 7 full Listening sections.
- Personalized listening scripts spoken in the browser with kokoro-js (nothing to install).
- Public GitHub marketplace distribution.

## [0.4.0] - December 9

### Added
- Pregenerated listening audio and offline player.

## [0.3.0] - December 9

### Added
- "Toplexio SOFIA" edition name and ETS notice everywhere.
- Goal and exam-date changes with automatic replanning (`goal`).
- Weekly pace review with suggested adjustments (`pace`) and a Pace card in the dashboard.

## [0.2.0] - December 9

### Added
- Short video script (20-30 s) after each lesson, optional publishing and achievements (`story`).
- Simulated-student test harness (`tests/simulate_students.py`).

## [0.1.0] - December 8

### Added
- First version: setup, diagnostic or previous score, phased study plan, Structure and Reading practice, listening, speaking with Claude's voice mode, SM-2 vocabulary, mock tests, history log and HTML dashboard. English and Spanish interface.
