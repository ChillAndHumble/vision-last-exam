#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "predictions": {
    "shot_01": "home_run",
    "shot_02": "flyout",
    "shot_03": "flyout",
    "shot_04": "flyout",
    "shot_05": "flyout",
    "shot_06": "home_run",
    "shot_07": "home_run",
    "shot_08": "home_run",
    "shot_09": "flyout",
    "shot_10": "home_run"
  }
}
EOF
