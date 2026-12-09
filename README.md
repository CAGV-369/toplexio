<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/toplexio-horizontal-on-dark.svg">
    <img src="assets/logo/toplexio-horizontal.svg" width="360" alt="Toplexio SOFIA">
  </picture>
</p>

<p align="center"><b>Step by step, to the summit.</b><br>
Free, open preparation for the TOEFL ITP® exam, inside Claude.</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-0.6.0-393475">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-155470">
  <img alt="Claude plugin" src="https://img.shields.io/badge/Claude-plugin-FAA419">
  <img alt="Languages" src="https://img.shields.io/badge/UI-English%20%7C%20Espa%C3%B1ol-C2410C">
</p>

<p align="center"><a href="#español">Español</a> · <a href="docs/user-guide.md">User guide</a> · <a href="LEGAL.md">Legal</a> · <a href="PRIVACY.md">Privacy</a> · <a href="CHANGELOG.md">Changelog</a></p>

> **TOEFL ITP® is a registered trademark of ETS. This product is not endorsed or approved by ETS.** All content is original. Scores are estimates. [More](LEGAL.md)

---

**Toplexio SOFIA** is a free plugin for the Claude desktop app that turns Claude into a personal TOEFL ITP coach. It builds a plan from your target score, exam date and available time, runs your daily lessons with real listening audio and voice speaking practice, gives you full timed mock tests, adapts the teaching to you, and shows your progress in a colorful dashboard. Everything is saved in your own folder.

*Made for Sofia, who inspired it. Each exam gets its own Toplexio edition; SOFIA is the first one.*

<p align="center"><img src="docs/img/dashboard-overview.png" width="760" alt="Toplexio dashboard: estimated score, section cards, score history, pace and study time"></p>

## Features

| | |
|---|---|
| 🎯 **Personal plan** | Target score (310-677), exam date, study days and minutes become a phased plan with checkpoint mocks. Change any of them and the plan rebuilds, keeping your history. |
| 🧭 **Diagnostic or previous score** | Start with a short diagnostic, or enter a previous official or practice score. |
| 🎧 **Listening with real audio** | 245 original scripts with natural synthetic voices (Kokoro), enough for 7 full Listening sections, in an offline player that plays each recording once, like the exam. |
| ✍️ **Structure and Reading** | Sentence completion, error identification and academic reading passages, each with explanations. |
| 🗣️ **Speaking** | Conversation practice with Claude's voice mode (not on the ITP, but essential for studying in English). |
| 🧠 **Vocabulary** | Spaced repetition (SM-2) with the words you actually missed. |
| ⏱️ **Mock tests** | Full timed mocks with the real blueprint: Listening 50, Structure 40, Reading 50. |
| 🌱 **Adaptive teaching** | A short profile and your feedback after each lesson change the tone, examples, difficulty and block length. |
| 📈 **Dashboard and pace** | Estimated score, projection to exam day, weekly pace review, weak spots, streaks and achievements. Works offline, light and dark mode, phone friendly. |
| 🎬 **Your story** | An optional 20-30 second video script after each lesson to share your journey. |
| 🌎 **Multilingual** | Interface in English and Spanish; Claude can teach in other languages too. |

<table>
<tr>
<td><img src="docs/img/dashboard-plan.png" alt="Study plan with phases and week view"></td>
<td><img src="docs/img/listening-player.png" alt="Listening player with tap-to-answer options"></td>
</tr>
<tr>
<td align="center"><sub>Plan: phases, mocks and this week</sub></td>
<td align="center"><sub>Listening player</sub></td>
</tr>
<tr>
<td><img src="docs/img/dashboard-skills.png" alt="Skills tab"></td>
<td align="center"><img src="docs/img/phone.png" width="260" alt="Dashboard on a phone"><br><img src="docs/img/dark-mode.png" alt="Dark mode"></td>
</tr>
<tr>
<td align="center"><sub>Skills and weak spots</sub></td>
<td align="center"><sub>Phone and dark mode</sub></td>
</tr>
</table>

<sub>Screenshots use sample data for a fictional student.</sub>

## Install

**You need** the Claude desktop app (Windows, macOS or Linux) with a paid plan (Pro, Max, Team or Enterprise). Nothing else: no Python, Node or audio software to install.

1. In Claude desktop open **Customize > Plugins > Add marketplace**.
2. Enter **`CAGV-369/toplexio`** and install **Toplexio SOFIA**.
3. Start a new task, connect a folder for your progress (for example `Documents/Toplexio`) and say **"Start Toplexio"**.

Updates install automatically when you start a new chat.

## How to use it

| Say | What happens |
|---|---|
| "Start Toplexio" | First-run notice, setup and diagnostic |
| "Let's study" / "What do I study today?" | Today's session, adapted to your plan and feedback |
| "I want a mock test" | Full timed mock, graded into section and total scores |
| "Show my dashboard" | Builds `dashboard.html` in your folder |
| "My exam moved to July 15" | Checks the new goal and rebuilds the plan |
| "Am I going to make it?" | Pace review with honest numbers and suggestions |
| "I didn't get it" / "Too easy" | Adjusts difficulty, adds a mini lesson or a review |

Full walkthrough: **[User guide](docs/user-guide.md)**.

## Your data and privacy

Your progress lives only in the folder you choose: settings, profile, an event history, plans, vocabulary, mocks and the generated dashboard. There are no accounts, servers, analytics or telemetry. What you type or say in the chat is processed by Claude under Anthropic's terms. Details: **[PRIVACY.md](PRIVACY.md)**.

## Documentation

| Document | For |
|---|---|
| [User guide](docs/user-guide.md) | Students, parents, teachers |
| [Teaching style](docs/teaching-style.md) | How the teaching adapts to each student |
| [Question bank format](docs/bank-format.md) | Adding your own questions |
| [Architecture](docs/architecture.md) | How the plugin, skills and engine fit together |
| [Engine CLI reference](docs/engine-cli.md) | Every engine command |
| [Brand guidelines](docs/brand/README.md) | Logo, colors, typography ([full manual, PDF](docs/brand/toplexio-brand-manual-es.pdf)) |
| [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) | Contributors |
| [Changelog](CHANGELOG.md) | Release history |

## Repository layout

```text
.claude-plugin/   plugin and marketplace manifests
skills/           toplexio (daily session), setup, practice, listening, mock, speaking, vocab, story, dashboard
engine/           toplexio.py, the standard-library engine (history, scores, plan, pace, SM-2, bank, mocks, pages)
data/bank/        original item bank: 40 structure items, 5 reading passages, 245 listening scripts
data/audio/       pregenerated listening audio
templates/        dashboard and listening player
i18n/             interface text (en, es)
assets/           logo files and the embedded Atkinson Hyperlegible font
docs/             guides, reference, brand and screenshots
tools/            maintainer tools (audio generation, bank builders, CLI docs)
tests/            unit tests and simulated students
```

## Development

```bash
python3 -m unittest discover -s tests
python3 tests/simulate_students.py
```

Listening audio is generated by maintainers on a local machine with Python Kokoro (`tools/build_audio.sh`). See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

- Larger Structure (~240 items) and Reading (~30 passages) banks for more full mocks.
- Fresh questions generated by Claude when the bank runs low.
- Future editions for other exams under their own names.

## License and legal

- Code and content: **[MIT](LICENSE)**. Third-party components: [NOTICE](NOTICE).
- The Toplexio name and logo are trademarks of the project and are **not** covered by the MIT License: [TRADEMARKS.md](TRADEMARKS.md).
- TOEFL® and TOEFL ITP® are registered trademarks of ETS. Toplexio is not endorsed or approved by ETS, and it is an independent project not made or endorsed by Anthropic. Scores are estimates with no guarantee; AI explanations can contain mistakes: [LEGAL.md](LEGAL.md).

---

## Español

**Toplexio SOFIA** es un plugin gratuito para Claude desktop que convierte a Claude en tu coach personal para el examen **TOEFL ITP®**. *Paso a paso, hasta la cima.*

- **Plan personal** según tu meta (310-677), fecha de examen, días y minutos; se rehace si cambias algo, sin perder tu historial.
- **Diagnóstico** o puntaje previo como punto de partida.
- **Listening con audio real** (245 guiones originales, 7 secciones completas), **Structure y Reading** con explicaciones, **Speaking** con el modo de voz de Claude y **vocabulario** con repetición espaciada.
- **Simulacros** completos y cronometrados.
- **Enseñanza adaptativa** según tu perfil y cómo te fue en cada lección.
- **Dashboard** colorido con puntaje estimado, proyección, ritmo semanal y logros; funciona sin internet y en el celular.
- **Tu historia:** guion opcional de video de 20-30 segundos después de cada lección.

**Instalación:** Claude desktop (plan de pago) > Personalizar > Plugins > Agregar marketplace > `CAGV-369/toplexio`. Conecta una carpeta (por ejemplo `Documentos/Toplexio`) y di **"Empezar Toplexio"**. No hay que instalar nada más. Guía completa: [docs/user-guide.md](docs/user-guide.md#guía-rápida-en-español).

**Privacidad:** todo se guarda solo en tu carpeta; no hay cuentas, servidores ni telemetría ([PRIVACY.md](PRIVACY.md)).

**Avisos:** TOEFL® y TOEFL ITP® son marcas registradas de ETS; este producto no está avalado ni aprobado por ETS. Los puntajes son estimaciones sin garantía y la IA puede equivocarse. El nombre y el logo de Toplexio no se licencian con MIT ([LEGAL.md](LEGAL.md), [TRADEMARKS.md](TRADEMARKS.md)). Manual de marca: [PDF](docs/brand/toplexio-brand-manual-es.pdf).
