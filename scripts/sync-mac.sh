#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Not a Git repository yet. Create/clone the private repo before using sync." >&2
  exit 1
fi
git pull --ff-only
bash "$ROOT/scripts/install-mac.sh"
