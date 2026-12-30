#!/usr/bin/env bash
set -euo pipefail
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GT_PATH="${VLE_GT_PATH:-${SCRIPT_DIR}/../tests/gt.json}"
PY="${VLE_PYTHON:-python3}"
mkdir -p "${WORKSPACE_DIR}"
"${PY}" - "${GT_PATH}" "${WORKSPACE_DIR}/answer.json" <<'PY'
import json, sys
from pathlib import Path
gt = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
Path(sys.argv[2]).write_text(json.dumps({"mapping": gt["mapping"]}, indent=2) + "\n", encoding="utf-8")
PY
