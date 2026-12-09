---
name: toplexio-story
description: At the end of a Toplexio lesson, interview the student about how it went (feelings included) and write a 20 to 30 second video script that continues their story toward the exam; record the link if they publish it. Use after each lesson, or when the student asks for their video script or wants to register a video link.
---

# Toplexio: the story of each lesson

After each lesson the student gets a very short video script that tells one episode of their journey to the exam. Publishing is **always optional**. The real evidence that the lesson happened is the log; a link only adds to their story and unlocks achievements on the dashboard. Never pressure, never make the next lesson depend on it. If `config.video_scripts` is false, skip this skill unless the student asks.

## Engine and student folder

All data lives in the student's own folder (suggested: `Documents/Toplexio`). If no folder is connected, ask the student to connect or choose one before anything else, and remember its path for the session.

Run the engine with:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/engine/toplexio.py" --dir "<student folder>" <command> ...
```

Every command prints JSON. Never edit `historial.jsonl` by hand: every event goes through the engine so the dashboard stays correct.

Talk to the student in `config.ui_language`. Explanations may use the student's native language (`config.native_language`), but the exam material itself is always in English.

## 1. Short interview (before writing anything)

Ask 3 or 4 short questions, one at a time, warm and natural, in the student's language. Adapt them to what actually happened today (run `story context` first to see today's activity):
- What was the hardest moment today? Did anything frustrate you?
- Was there a moment where something clicked or you felt proud?
- Did you feel accompanied, or alone with the material?
- In one sentence, what do you take away from today? How do you feel about the exam right now (1 to 5)?

Accept short or negative answers. Frustration and doubt are part of the story; do not turn them into forced positivity. Save the answers:

`story checkin --data '{"lesson": "structure", "mood": 3, "hardest": "...", "frustrated": "...", "accompanied": "...", "learned": "...", "takeaway": "...", "proud": "..."}'`

After saving the check-in, turn what the student said into signals so the teaching adapts (see `${CLAUDE_PLUGIN_ROOT}/docs/teaching-style.md`): e.g. "I didn't get inversion" → `adapt signal --kind not_understood --topic inversion --section structure`; "listening frustrated me" → `--kind frustrated --section listening`; "today I finally got idioms" → `--kind understood --topic idioms --section listening`. Tell the student in one sentence what you will change next time.

## 2. Write the script

Use `story context`: episode number, day X of Y, scores, today's numbers, the check-in, and the last 3 episodes (keep continuity: pick up the previous cliffhanger, do not repeat the same hook).

Length 20 to 30 seconds spoken (about 50 to 75 words). Written in `language` from the context, in first person, as the student would really talk. Format:

```
EPISODE N · Day X of Y · Goal: NNN
[0-3 s] HOOK (on screen + said): one line that makes people stop.
[3-10 s] WHAT I DID: today's concrete exercise, with one real number.
[10-20 s] HOW I FELT: the real emotional moment from the check-in.
[20-25 s] PROGRESS: one data point (streak, score, 8/10, new word).
[25-30 s] NEXT: what comes tomorrow, inviting people to follow.
ON-SCREEN TEXT: 3 to 5 words per beat.
SHOT IDEAS: 2 simple ideas filmable with a phone (face to camera, screen of the exercise, notebook).
CAPTION: one line + #Toplexio and 2 or 3 relevant hashtags.
```

Rules:
- Tell a story, not a lesson: a person, a struggle, a small win, what is next.
- Use only the student's real data and words. Never invent results.
- Do not imply ETS endorses anything. "TOEFL ITP" may be named only to describe the exam they are preparing for.
- No personal data: no school name, city, full name, or exam center. If the student is a minor, do not offer publishing.
- Offer one alternative hook so they can choose.

Save it: `story save --text-file <tmp file with the script> --summary "<one line of what happened>" --cliffhanger "<what is next>" --seconds 25 --lesson <section>`. It is stored in `videos/episodio-NNN.md`.

## 3. The link (optional)

If `teaching.publish_allowed` is false (a minor without guardian consent), present the script as speaking practice ("record it for yourself and listen back") and do not suggest publishing or ask for a link.


If the student publishes and pastes the link: `story link --url <link>`. Celebrate any `new_achievements` briefly. If they do not publish, that is fine; do not ask again in the same session.
