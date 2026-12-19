#!/usr/bin/env bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Year on Disk
# @raycast.mode fullOutput

# Optional parameters:
# @raycast.icon 💿
# @raycast.packageName Year on Disk
# @raycast.argument1 { "type": "text", "placeholder": "Year (default 2026)", "optional": true }

# Documentation:
# @raycast.description Mine local AI, Git, iMessage, Apple Mail, and browser logs into a website, 9:16 video, 16:9 Raycast-style video, and 4:5 Instagram pack. Zero uploads.
# @raycast.author Elorati
# @raycast.authorURL https://yearondisk.com

set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
YEAR="${1:-$(date +%Y)}"
OUT_DIR="${HOME}/Desktop/yearondisk-${YEAR}"

exec "$ROOT_DIR/bin/yearondisk" --year "$YEAR" --out-dir "$OUT_DIR"
