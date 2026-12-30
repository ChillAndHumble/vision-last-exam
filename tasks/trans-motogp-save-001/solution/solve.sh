#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "predictions": {
    "shot_01": "save",
    "shot_02": "crash",
    "shot_03": "crash",
    "shot_04": "crash",
    "shot_05": "crash",
    "shot_06": "save",
    "shot_07": "save",
    "shot_08": "save",
    "shot_09": "crash",
    "shot_10": "save"
  }
}
EOF
