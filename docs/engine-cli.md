# Engine command reference

`engine/toplexio.py` is the Python standard-library engine behind every skill. Claude calls it; students never need to. Every command prints one JSON object (`{"ok": true, ...}` on success, `{"ok": false, "error": "..."}` on failure).

```bash
python3 engine/toplexio.py --dir "<student folder>" <command> [options]
```

`--dir` is the student's folder, where all state lives. The plugin folder holds the code, templates, translations and the shared item bank.

Generated from `--help` by `python3 tools/gen_cli_docs.py > docs/engine-cli.md`.

| Command | Group |
|---|---|
| [`init`](#init) | Setup |
| [`config`](#config) | Setup |
| [`profile`](#profile) | Setup |
| [`measure`](#measure) | Setup |
| [`status`](#status) | Daily session |
| [`plan`](#plan) | Daily session |
| [`answer`](#answer) | Daily session |
| [`log`](#log) | Daily session |
| [`key`](#key) | Daily session |
| [`vocab`](#vocab) | Daily session |
| [`adapt`](#adapt) | Daily session |
| [`bank`](#bank) | Content |
| [`mock`](#mock) | Content |
| [`player`](#player) | Content |
| [`tts`](#tts) | Content (maintainers) |
| [`goal`](#goal) | Progress |
| [`pace`](#pace) | Progress |
| [`dashboard`](#dashboard) | Progress |
| [`story`](#story) | Video story |

## init

```text
usage: toplexio init [-h]

options:
  -h, --help  show this help message and exit
```

## config

```text
usage: toplexio config [-h] [--set [SET ...]]

options:
  -h, --help       show this help message and exit
  --set [SET ...]
```

## profile

```text
usage: toplexio profile [-h] [--set [SET ...]] {show,set}

positional arguments:
  {show,set}

options:
  -h, --help       show this help message and exit
  --set [SET ...]
```

## measure

```text
usage: toplexio measure [-h] --kind {diagnostic,baseline,mock}
                        [--listening LISTENING] [--structure STRUCTURE]
                        [--reading READING] [--date DATE] [--source SOURCE]
                        [--note NOTE]

options:
  -h, --help            show this help message and exit
  --kind {diagnostic,baseline,mock}
  --listening LISTENING
  --structure STRUCTURE
  --reading READING
  --date DATE
  --source SOURCE       e.g. 'TOEFL ITP official', 'ETS practice test',
                        'school placement'
  --note NOTE
```

## status

```text
usage: toplexio status [-h]

options:
  -h, --help  show this help message and exit
```

## plan

```text
usage: toplexio plan [-h]

options:
  -h, --help  show this help message and exit
```

## answer

```text
usage: toplexio answer [-h] [--item ITEM] --section SECTION [--qtype QTYPE]
                       [--skill SKILL] [--given GIVEN] --correct CORRECT
                       [--seconds SECONDS] [--error-type ERROR_TYPE]
                       [--context CONTEXT]

options:
  -h, --help            show this help message and exit
  --item ITEM
  --section SECTION
  --qtype QTYPE
  --skill SKILL
  --given GIVEN
  --correct CORRECT
  --seconds SECONDS
  --error-type ERROR_TYPE
  --context CONTEXT
```

## log

```text
usage: toplexio log [-h] --type TYPE [--data DATA]

options:
  -h, --help   show this help message and exit
  --type TYPE
  --data DATA
```

## key

```text
usage: toplexio key [-h] --ids IDS

options:
  -h, --help  show this help message and exit
  --ids IDS
```

## vocab

```text
usage: toplexio vocab [-h] [--word WORD] [--meaning MEANING]
                      [--example EXAMPLE] [--source SOURCE]
                      [--quality QUALITY] [--limit LIMIT]
                      {add,due,review,stats}

positional arguments:
  {add,due,review,stats}

options:
  -h, --help            show this help message and exit
  --word WORD
  --meaning MEANING
  --example EXAMPLE
  --source SOURCE
  --quality QUALITY     0-5, SM-2 scale
  --limit LIMIT
```

## adapt

```text
usage: toplexio adapt [-h] [--kind KIND] [--topic TOPIC] [--section SECTION]
                      [--note NOTE]
                      {signal,review,show,reset}

positional arguments:
  {signal,review,show,reset}

options:
  -h, --help            show this help message and exit
  --kind KIND           not_understood, too_hard, frustrated, understood,
                        too_easy, simpler, harder, normal (comma list ok)
  --topic TOPIC
  --section SECTION
  --note NOTE
```

## bank

```text
usage: toplexio bank [-h] [--level LEVEL] [--topic TOPIC] [--section SECTION]
                     [--qtype QTYPE] [--part PART] [--n N] [--seed SEED]
                     [--file FILE] [--with-answers]
                     {pick,stats,validate,add}

positional arguments:
  {pick,stats,validate,add}

options:
  -h, --help            show this help message and exit
  --level LEVEL         Listening: prefer scripts of this difficulty (1-3)
  --topic TOPIC         Listening: prefer scripts with this topic tag
  --section SECTION
  --qtype QTYPE
  --part PART
  --n N
  --seed SEED
  --file FILE
  --with-answers
```

## mock

```text
usage: toplexio mock [-h] [--section {listening,structure,reading}]
                     [--mock MOCK] [--answers ANSWERS] [--seed SEED] [--full]
                     {build,show,grade}

positional arguments:
  {build,show,grade}

options:
  -h, --help            show this help message and exit
  --section {listening,structure,reading}
  --mock MOCK
  --answers ANSWERS     JSON file or JSON string {question_id: option_index}
  --seed SEED
  --full
```

## player

```text
usage: toplexio player [-h] --scripts SCRIPTS [--max-plays MAX_PLAYS] [--live]
                       [--speed SPEED]

options:
  -h, --help            show this help message and exit
  --scripts SCRIPTS     Comma-separated script ids
  --max-plays MAX_PLAYS
  --live                Speak every script in the browser even if pregenerated
                        audio exists
  --speed SPEED
```

## tts

```text
usage: toplexio tts [-h] --script SCRIPT [--speed SPEED] [--no-questions]
                    [--force]

options:
  -h, --help       show this help message and exit
  --script SCRIPT  Script id from the bank or a path to a script JSON
  --speed SPEED
  --no-questions
  --force          Regenerate even if pregenerated audio exists
```

## goal

```text
usage: toplexio goal [-h] [--target TARGET] [--date DATE] [--reason REASON]
                     {check,set,history}

positional arguments:
  {check,set,history}

options:
  -h, --help           show this help message and exit
  --target TARGET
  --date DATE
  --reason REASON
```

## pace

```text
usage: toplexio pace [-h] [--log]

options:
  -h, --help  show this help message and exit
  --log       Record this check in the history
```

## dashboard

```text
usage: toplexio dashboard [-h]

options:
  -h, --help  show this help message and exit
```

## story

```text
usage: toplexio story [-h] [--data DATA] [--text TEXT] [--text-file TEXT_FILE]
                      [--summary SUMMARY] [--cliffhanger CLIFFHANGER]
                      [--seconds SECONDS] [--lesson LESSON] [--url URL]
                      [--episode EPISODE]
                      {context,checkin,save,link,list}

positional arguments:
  {context,checkin,save,link,list}

options:
  -h, --help            show this help message and exit
  --data DATA           checkin answers as JSON
  --text TEXT
  --text-file TEXT_FILE
  --summary SUMMARY
  --cliffhanger CLIFFHANGER
  --seconds SECONDS
  --lesson LESSON
  --url URL
  --episode EPISODE
```

