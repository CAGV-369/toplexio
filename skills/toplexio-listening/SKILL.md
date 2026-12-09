---
name: toplexio-listening
description: Practice TOEFL ITP Listening (Parts A, B and C) with Toplexio using real audio generated locally with Kokoro TTS and an offline player. Use for listening blocks, to install or test the audio, or when the student wants listening exercises.
---

# Toplexio: Listening

Listening uses real audio. Scripts (`kind: script` in the bank) are turned into WAV files with **Kokoro** (Apache-2.0, runs offline after the first download) and played in `listening.html`, which limits plays like the real exam. The student never sees the transcript before answering.

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## Audio files

The plugin ships pregenerated audio for its own scripts (American accent) in `data/audio/american/`. `tts` and `player` use it automatically, so most students never install anything. Kokoro is only needed for the British accent, a different speed, or new scripts the student or Claude writes.

## Optional: install Kokoro

1. Check: `python3 -c "import kokoro, soundfile"`.
2. If missing: `pip install kokoro soundfile` (on Linux also `apt-get install espeak-ng` if available). The first run downloads the model (about 330 MB).
   If the install fails while building `spacy` or `thinc`, use Python 3.10 to 3.12 (for example `python3.12 -m venv ~/.toplexio-venv` and install there, then run the engine with that Python). The model is downloaded from Hugging Face, so `huggingface.co` must be reachable the first time.
3. Test: `tts --script <any script id>`. If it fails, report the exact error to the student; do not fall back to other TTS services.

## Personalized scripts (no installation needed)

Besides the shared bank, write new scripts for this student: topics they like, their level, and the traps they keep missing (idioms, negatives, suggestions, implied meaning). Use the bank format (`${CLAUDE_PLUGIN_ROOT}/docs/bank-format.md`), original content only, with `"level"` (1-3) and `"topic"`; leave out `id` and question ids. Write them to a temporary JSON file and run `bank add --file <file>`: it validates them, assigns `my-...` ids and stores them in `<student folder>/guiones/<date>-<topic>.json`. If it reports problems, fix those entries and add them again; never edit files in `guiones/` by hand. Personalized scripts count for practice and statistics; mocks use only the shared bank.

`player` embeds pregenerated audio when it exists. For scripts without audio, the page creates the audio in the student's browser with Kokoro: the student presses **Prepare audio**; the first time it downloads the voice model (~90 MB, needs internet) and then keeps it. Nothing is installed on their computer. Tell the student this the first time.

## Level of the scripts

The shared bank has about 245 scripts (enough for 6 full mock Listening sections plus practice), tagged by `level` (1 easier, 3 harder) and `topic`. Map the student's current Listening estimate to `--level`: below 44 → 1, 44-52 → 2, 53 or more → 3. Add `--topic <tag>` when they asked for a topic. Picking prefers unseen scripts, then the closest level and topic.

## Adapting

`bank pick --section listening` already uses the student's listening level from `teaching.levels`. For personalized scripts, write at that level and around their `interests`. If the student says the audio was too fast or they understood nothing, `adapt signal --kind too_hard --section listening --topic <part or trap>` and use `--speed 0.9` for the player if their level is 1.

## A listening block

1. Pick scripts: `bank pick --section listening --part A --n 6 --level <1-3>` (or B / C). Part A: short dialogues, one question each. Part B: longer conversations. Part C: talks.
2. Get audio for each: `tts --script <id>` (returns the pregenerated file when it exists; otherwise needs Kokoro) (add `--speed 0.9` in the foundations phase if the student is struggling).
3. Build the player: `player --scripts id1,id2,... --max-plays 1` (use 2 in the foundations phase). Tell the student to open `listening.html`.
4. The student answers in the chat (e.g. "1 B, 2 D"). Then `key --ids ...`, log each with `answer --section listening --qtype <part> --skill <skill> ...`.
5. Only now, show the transcript of the questions they missed and explain the trap (idioms, negatives, suggestions, implied meaning).
6. If the student says they replayed, log `log --type audio_replay --data '{"script": "<id>"}'`.
