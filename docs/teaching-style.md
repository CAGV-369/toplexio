# How Toplexio adapts the teaching

`status` (and `profile show`, `adapt show`) return a `teaching` object. Every Toplexio skill follows it in every explanation, exercise and feedback.

| Field | What to do |
|---|---|
| `tone` | `kid` (under 15): playful, very short sentences, celebrate small wins, no sarcasm. `teen`: friendly and direct, examples from school, social media, music, sports. `young_adult`: casual. `adult`: professional and efficient. |
| `native_share_pct` | Rough share of each explanation in the student's native language (`native_language`). Exam material itself is always in English. `native_share_by_topic` adds extra for topics they struggled with. |
| `explanation_length` | `short`: one idea, max 3 sentences, then an example. `medium`: rule + 2 examples. `long`: rule, exceptions, contrast with similar structures. |
| `simpler_mode` | The student asked "explain it more simply": shorter steps, everyday words, one idea at a time, check understanding after each step. |
| `learning_styles` | `examples` (start from examples, then the rule), `rules` (rule first), `visual` (tables, timelines, color words in bold), `practice_first` (question first, explain after), `conversation` (Socratic, ask them to guess the rule), `step_by_step`. |
| `examples_domain`, `interests` | Build examples from their world (school, university, work) and their interests. |
| `max_block_minutes` | Never run a block longer than this. `today_plan` already splits blocks into `chunks`; offer a 2-3 minute break between chunks. |
| `levels` | Difficulty 1-3 per section. Listening picks use it automatically; when you write new questions, write them at this level. |
| `reviews_due` | Topics to revisit today (spaced review after "I didn't understand"). Do them before new material. |
| `mini_lessons` | Topics that need a 3-5 minute mini lesson (more native language, slower, one rule, 3 guided examples, 2 easy checks). |
| `publish_allowed` | False for minors without guardian consent: offer video scripts for practice only, never suggest publishing. |

## Signals: turning feedback into changes

Whenever the student shows how it is going, record it, then follow the returned `actions`:

    adapt signal --kind <kind> --topic "<short topic, e.g. inversion, idioms, inference>" --section <listening|structure|reading>

| The student says or shows (in any language) | kind |
|---|---|
| "I don't get it", "I didn't understand", wrong twice in a row on the same idea after an explanation | `not_understood` |
| "This is too hard", gives up, long silence, many errors in a row | `too_hard` |
| Frustration, discouragement, "I'm no good at this" | `frustrated` (first acknowledge the feeling, then a short break or an easier win) |
| Explains it back correctly, "now I get it" | `understood` |
| "Too easy", bored, answers instantly and correctly | `too_easy` |
| "Explain it more simply", "slower" | `simpler` |
| "I want more of a challenge", "harder" | `harder` |
| Wants normal explanations again | `normal` |

Rules the engine applies: two `not_understood` on a topic lower that section's level, add a mini lesson, raise the native-language share for that topic and schedule a review in 2 days. Repeated `too_hard`/`frustrated` shorten blocks and can lower the level. Three successes raise the level. `simpler` lasts 7 days unless the student says otherwise. Every 10 answers, `adapt review` also moves levels up (>=80% correct over the last 20) or down (<=40%).

Tell the student briefly what changed and why (for example, "We'll take inversion more step by step and review it on Thursday"), in the student's language, never in a way that sounds like a punishment.
