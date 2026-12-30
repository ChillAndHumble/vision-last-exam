#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "${WORKSPACE_DIR}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "mapping": {
    "video_01": "audio_E",
    "video_02": "audio_D",
    "video_03": "audio_F",
    "video_04": "audio_B",
    "video_05": "audio_C",
    "video_06": "audio_A"
  }
}
EOF
