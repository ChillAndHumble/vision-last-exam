#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "predictions": {
    "shot_01": "yellow",
    "shot_02": "red",
    "shot_03": "yellow",
    "shot_04": "red",
    "shot_05": "yellow",
    "shot_06": "yellow",
    "shot_07": "red",
    "shot_08": "yellow",
    "shot_09": "red",
    "shot_10": "red"
  }
}
EOF
