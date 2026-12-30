#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "predictions": {
    "shot_01": "non_strike",
    "shot_02": "non_strike",
    "shot_03": "non_strike",
    "shot_04": "strike",
    "shot_05": "strike",
    "shot_06": "non_strike",
    "shot_07": "strike",
    "shot_08": "strike",
    "shot_09": "strike",
    "shot_10": "non_strike"
  }
}
EOF
