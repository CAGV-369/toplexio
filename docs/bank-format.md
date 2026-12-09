# Toplexio question bank format

Bank files are JSON arrays in `data/bank/` (shipped with the plugin) or in the student's `banco/` folder (their own questions). Both are loaded together. Check any file with:

    python3 engine/toplexio.py --dir <student folder> bank validate --file <file.json>

Ids must be unique across all files. `answer` is the index (0-3) of the correct option. `skill` is a short reusable label (it groups results in the dashboard). Write original content only; never copy ETS questions.

## Structure: sentence completion

    {"id": "my-c001", "kind": "item", "section": "structure", "type": "completion",
     "stem": "Not until 1869 ___ completed.", "options": ["the railroad was", "was the railroad", "the railroad", "railroad being"],
     "answer": 1, "skill": "inversion", "explanation": "..."}

The stem must contain `___`.

## Structure: error identification

`parts` has 9 strings: text, A, text, B, text, C, text, D, text. The four underlined segments are positions 1, 3, 5, 7.

    {"id": "my-e001", "kind": "item", "section": "structure", "type": "error",
     "parts": ["The ", "results", " of the study ", "was", " published ", "in", " a journal ", "last", " year."],
     "answer": 1, "skill": "subject-verb agreement", "explanation": "..."}

## Reading: passage

    {"id": "my-rd001", "kind": "passage", "section": "reading", "title": "...", "paragraphs": ["...", "..."],
     "questions": [{"id": "my-rd001-q01", "skill": "main idea", "question": "...", "options": ["", "", "", ""], "answer": 0, "explanation": "..."}]}

A full mock uses 5 passages of 10 questions.

## Listening: script

`part` is A (short dialogue, 1 question), B (longer conversation, 3-5 questions) or C (talk, 3-5 questions). `speaker` is W (woman), M (man), N (narrator) or P (professor); voices are mapped in `data/voices.json`. Every question needs a spoken `prompt`; options are only shown on screen.

    {"id": "my-ls-a001", "kind": "script", "section": "listening", "part": "A",
     "lines": [{"speaker": "W", "text": "..."}, {"speaker": "M", "text": "..."}],
     "questions": [{"id": "my-ls-a001-q1", "prompt": "What does the man mean?", "options": ["", "", "", ""], "answer": 2, "skill": "idiom", "explanation": "..."}]}

A full mock uses Part A 30, Part B 8, Part C 12 questions.

Optional script fields: `level` (1 easier, 2, 3 harder) and `topic` (a short tag such as `housing` or `biology`); `bank pick --level --topic` prefers matching scripts. To add scripts for one student run `bank add --file <file.json>`: ids may be left out, entries are validated and stored in the student's `guiones/` folder.
