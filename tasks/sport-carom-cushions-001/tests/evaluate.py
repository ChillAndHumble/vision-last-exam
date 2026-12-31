#!/usr/bin/env python3
"""Strict all-or-nothing verifier for sport-carom-cushions-001."""
import argparse
import json
from pathlib import Path

EXPECTED_KEYS = [f"clip_{i:02d}" for i in range(1, 11)]
VALID_RAILS = {"T", "B", "L", "R"}


def _no_dups(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"Duplicate JSON key: {k}")
        obj[k] = v
    return obj


def _no_bad_const(val):
    raise ValueError(f"Disallowed JSON constant: {val}")


def _write_outputs(reward_path: Path, report_path: Path, reward: int, report: dict) -> None:
    reward_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    reward_path.write_text(f"{reward}\n", encoding="utf-8")
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--reward", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    gt_path = Path(args.gt)
    pred_path = Path(args.pred)
    reward_path = Path(args.reward)
    report_path = Path(args.report)

    gt = json.loads(gt_path.read_text(encoding="utf-8"))["predictions"]

    try:
        raw = pred_path.read_text(encoding="utf-8")
        raw.encode("utf-8")
        data = json.loads(raw, object_pairs_hook=_no_dups, parse_constant=_no_bad_const)
    except Exception as exc:
        _write_outputs(reward_path, report_path, 0, {"ok": False, "error": str(exc), "correct": 0, "total": 10, "reward": 0})
        return

    if not isinstance(data, dict) or list(data.keys()) != ["predictions"]:
        _write_outputs(reward_path, report_path, 0, {"ok": False, "error": "Root must be {'predictions': {...}}", "correct": 0, "total": 10, "reward": 0})
        return

    preds = data["predictions"]
    if not isinstance(preds, dict) or set(preds.keys()) != set(EXPECTED_KEYS):
        _write_outputs(reward_path, report_path, 0, {"ok": False, "error": "Must contain exactly clip_01..clip_10", "correct": 0, "total": 10, "reward": 0})
        return

    correct = 0
    for k in EXPECTED_KEYS:
        val = preds[k]
        if not isinstance(val, list) or len(val) != 3 or not all(isinstance(x, str) and x in VALID_RAILS for x in val):
            _write_outputs(reward_path, report_path, 0, {"ok": False, "error": f"Invalid sequence for {k}", "correct": 0, "total": 10, "reward": 0})
            return
        if val == gt[k]:
            correct += 1

    reward = 1 if correct == len(EXPECTED_KEYS) else 0
    _write_outputs(reward_path, report_path, reward, {"ok": True, "correct": correct, "total": len(EXPECTED_KEYS), "reward": reward})


if __name__ == "__main__":
    main()
