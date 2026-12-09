# Privacy

*Last updated: December 9, 2026*

Toplexio is built so that the student's data stays with the student.

## What Toplexio stores, and where

Everything Toplexio records is saved **only in the folder the student chooses** (for example `Documents/Toplexio`) on their own computer:

| File | Contents |
|---|---|
| `config.json` | Target score, exam date, study days and minutes, languages, accent |
| `perfil.json` | Optional profile: name or nickname, age, school level, learning preferences, interests, guardian consent for videos |
| `historial.jsonl` | One line per event: answers, sessions, mocks, speaking, vocabulary, settings changes |
| `plan.json`, `planes/` | Current and archived study plans |
| `vocab.json` | Spaced-repetition deck |
| `adaptacion.json` | Teaching adjustments from lesson feedback |
| `simulacros/`, `banco/`, `guiones/`, `audio/`, `videos/` | Mocks, the student's own questions, listening scripts, audio and video scripts |
| `dashboard.html`, `listening.html` | Generated pages that open offline in any browser |

The student can read, copy, back up or delete this folder at any time. Deleting it erases all Toplexio data.

## What Toplexio does not do

- No accounts, servers, analytics, cookies, ads or telemetry. The project receives no data from students.
- The engine (`engine/toplexio.py`) makes no network requests during normal use. (The maintainer-only `tts` command uses Python Kokoro, which downloads its voice model once.)
- Age is used only on the student's computer to adapt the teaching style.

## What goes through Claude

Toplexio runs inside Claude. What the student types or says in the chat (answers, voice in speaking practice, lesson feedback) is processed by Anthropic under the student's Claude account, according to Anthropic's terms and privacy policy. Claude reads the student's Toplexio files during a session to personalize the lesson. Avoid sharing sensitive personal information that the lesson does not need.

## Network use by the listening player

- Bundled listening audio plays offline.
- Only for **personalized scripts** that have no bundled audio, the listening page downloads the open-source `kokoro-js` library (jsDelivr CDN) and the Kokoro voice model (Hugging Face) to speak the script inside the browser. No student data is sent; these services receive the usual request information (such as IP address) under their own policies. The files are cached by the browser after the first download.

## Videos and social networks

Toplexio only writes video scripts. Recording and publishing are always optional and done by the student outside Toplexio. If the student saves a video link, it is stored only in their folder. For students under 18, Toplexio marks videos for publication only when the student says a parent or guardian explicitly agreed, and social networks have their own age limits.

## Parents and guardians

A parent or guardian can review or delete the student's folder at any time. Questions: open an issue at <https://github.com/CAGV-369/toplexio/issues> (do not post personal data there).

---

**Resumen:** Toplexio guarda todo solo en la carpeta del alumno, no tiene servidores ni telemetría. Lo que se escribe o dice en el chat lo procesa Claude bajo los términos de Anthropic. El reproductor descarga kokoro-js y su modelo solo para guiones personalizados. Publicar videos es opcional y, en menores, requiere autorización del tutor.
