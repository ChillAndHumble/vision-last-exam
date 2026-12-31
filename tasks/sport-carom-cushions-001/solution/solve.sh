#!/usr/bin/env bash
set -euo pipefail

WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$WORKSPACE_DIR"
cat <<'EOF' > "$WORKSPACE_DIR/answer.json"
{
  "predictions": {
    "clip_01": ["B", "R", "T"],
    "clip_02": ["B", "R", "T"],
    "clip_03": ["T", "L", "B"],
    "clip_04": ["B", "T", "R"],
    "clip_05": ["L", "T", "R"],
    "clip_06": ["L", "T", "B"],
    "clip_07": ["B", "R", "T"],
    "clip_08": ["B", "L", "T"],
    "clip_09": ["R", "T", "L"],
    "clip_10": ["T", "B", "L"]
  }
}
EOF
