#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "predictions": {
    "shot_01": "red",
    "shot_02": "yellow",
    "shot_03": "yellow",
    "shot_04": "red",
    "shot_05": "yellow",
    "shot_06": "red",
    "shot_07": "yellow",
    "shot_08": "red",
    "shot_09": "yellow",
    "shot_10": "red",
    "shot_11": "red",
    "shot_12": "yellow"
  }
}
EOF
