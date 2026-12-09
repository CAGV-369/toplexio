#!/usr/bin/env bash
# One-time setup on macOS/Linux: create a Python 3.12 environment with Kokoro and pregenerate all audio.
# Usage: bash tools/build_audio.sh [american|british]
set -euo pipefail
cd "$(dirname "$0")/.."
PY=$(command -v python3.12 || command -v python3.11 || command -v python3.10 || true)
if [ -z "$PY" ]; then echo "Needs Python 3.10-3.12 (macOS: brew install python@3.12)"; exit 1; fi
if [[ "$(uname)" == "Darwin" ]] && ! command -v espeak-ng >/dev/null; then echo "Tip: brew install espeak-ng (improves pronunciation of rare words)"; fi
[ -d .venv-tts ] || "$PY" -m venv .venv-tts
.venv-tts/bin/pip install -q --upgrade pip
.venv-tts/bin/pip install -q kokoro soundfile
.venv-tts/bin/python tools/build_audio.py --accent "${1:-american}"
