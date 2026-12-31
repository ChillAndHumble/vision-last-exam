#!/usr/bin/env bash
set -euo pipefail

TASK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_DIR="${VLE_WORKSPACE_DIR:-/workspace}"

mkdir -p "$WORKSPACE_DIR"
cp "$TASK_DIR/tests/gt.json" "$WORKSPACE_DIR/answer.json"
