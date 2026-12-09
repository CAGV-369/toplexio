"""Print docs/engine-cli.md from the engine's --help output.

Usage: python3 tools/gen_cli_docs.py > docs/engine-cli.md
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "engine", "toplexio.py")

DESCRIPTIONS = [
    ("init", "Setup"), ("config", "Setup"), ("profile", "Setup"), ("measure", "Setup"),
    ("status", "Daily session"), ("plan", "Daily session"), ("answer", "Daily session"), ("log", "Daily session"),
    ("key", "Daily session"), ("vocab", "Daily session"), ("adapt", "Daily session"),
    ("bank", "Content"), ("mock", "Content"), ("player", "Content"), ("tts", "Content (maintainers)"),
    ("goal", "Progress"), ("pace", "Progress"), ("dashboard", "Progress"), ("story", "Video story"),
]


def help_text(*args):
    r = subprocess.run([sys.executable, ENGINE, *args, "--help"], capture_output=True, text=True)
    return r.stdout.strip()


def main():
    out = [
        "# Engine command reference",
        "",
        "`engine/toplexio.py` is the Python standard-library engine behind every skill. Claude calls it; "
        "students never need to. Every command prints one JSON object (`{\"ok\": true, ...}` on success, "
        "`{\"ok\": false, \"error\": \"...\"}` on failure).",
        "",
        "```bash",
        'python3 engine/toplexio.py --dir "<student folder>" <command> [options]',
        "```",
        "",
        "`--dir` is the student's folder, where all state lives. The plugin folder holds the code, templates, "
        "translations and the shared item bank.",
        "",
        "Generated from `--help` by `python3 tools/gen_cli_docs.py > docs/engine-cli.md`.",
        "",
        "| Command | Group |",
        "|---|---|",
    ]
    out += [f"| [`{c}`](#{c}) | {g} |" for c, g in DESCRIPTIONS]
    out.append("")
    for c, _ in DESCRIPTIONS:
        out += [f"## {c}", "", "```text", help_text(c), "```", ""]
    print("\n".join(out))


if __name__ == "__main__":
    main()
