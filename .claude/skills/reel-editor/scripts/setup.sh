#!/usr/bin/env bash
# Creates the Python environment the reel scripts need, inside the skill folder (.venv, git-ignored).
# Usage: bash setup.sh            (core: Pillow, OpenCV, NumPy, SciPy, soundfile, PyYAML)
#        bash setup.sh --voice    (also faster-whisper, for word timings of a voiceover)
#        bash setup.sh --music    (also demucs, to pull music out of a reference reel)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-$(command -v python3.11 || command -v python3)}"
command -v ffmpeg >/dev/null || { echo "ffmpeg missing: brew install ffmpeg"; exit 1; }
[ -d "$HERE/.venv" ] || "$PY" -m venv "$HERE/.venv"
P="$HERE/.venv/bin/python"
"$P" -m pip install -q --upgrade pip
"$P" -m pip install -q pillow opencv-python-headless numpy scipy soundfile pyyaml
for a in "$@"; do
  case "$a" in
    --voice) "$P" -m pip install -q faster-whisper ;;
    --music) "$P" -m pip install -q demucs ;;
  esac
done
echo "ready: $P"
