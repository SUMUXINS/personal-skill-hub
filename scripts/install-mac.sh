#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 not found. Install Python 3, then rerun." >&2
  exit 1
fi
python3 "$ROOT/scripts/hub.py" verify
python3 "$ROOT/scripts/hub.py" install "$@"
python3 "$ROOT/scripts/hub.py" doctor
