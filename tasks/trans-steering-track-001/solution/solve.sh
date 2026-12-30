#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "${WORKSPACE_DIR}"
cat <<'EOF' > "${WORKSPACE_DIR}/answer.json"
{
  "mapping": {
    "cockpit_01": "circuit_E",
    "cockpit_02": "circuit_D",
    "cockpit_03": "circuit_F",
    "cockpit_04": "circuit_B",
    "cockpit_05": "circuit_C",
    "cockpit_06": "circuit_A"
  }
}
EOF
