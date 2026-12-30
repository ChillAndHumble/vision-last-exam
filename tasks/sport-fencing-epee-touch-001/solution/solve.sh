#!/usr/bin/env bash
set -euo pipefail

workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
printf '%s\n' '{"predictions": {"bout_01": "left_only", "bout_02": "double_touch", "bout_03": "double_touch", "bout_04": "left_only", "bout_05": "right_only", "bout_06": "double_touch", "bout_07": "left_only", "bout_08": "right_only", "bout_09": "right_only", "bout_10": "left_only"}}' > "$workspace/answer.json"
