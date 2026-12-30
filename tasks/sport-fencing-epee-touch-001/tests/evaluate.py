"""Offline strict binary {0, 1} verifier for sport-fencing-epee-touch-001."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

VALID_LABELS = frozenset({"left_only", "right_only", "double_touch"})


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(token: str) -> object:
    raise ValueError(f"non-standard JSON constant: {token}")


def _safe_err(exc: Exception) -> str:
    msg = str(exc)
    return msg.encode("ascii", errors="backslashreplace").decode("ascii")


def grade(pred_path: Path, expected: dict[str, str]) -> dict[str, object]:
    expected_keys = set(expected.keys())
    total = len(expected_keys)
    report: dict[str, object] = {
        "valid_format": False,
        "total": total,
        "matched": 0,
        "continuous_score": 0.0,
        "reward": 0,
    }
    try:
        raw = pred_path.read_text(encoding="utf-8")
        data = json.loads(
            raw,
            object_pairs_hook=unique_object,
            parse_constant=reject_constant,
        )
        if not isinstance(data, dict) or set(data.keys()) != {"predictions"}:
            raise ValueError("root must be a JSON object with exactly one key: predictions")
        preds = data["predictions"]
        if not isinstance(preds, dict):
            raise ValueError("predictions must be a JSON object mapping bout_01..bout_10 to outcomes")
        if set(preds.keys()) != expected_keys:
            raise ValueError(f"predictions keys must exactly match {sorted(expected_keys)}")
        for key, value in preds.items():
            if not isinstance(value, str) or value not in VALID_LABELS:
                raise ValueError(f"invalid outcome for {key}: must be one of {sorted(VALID_LABELS)}")
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError, OverflowError) as exc:
        report["error"] = _safe_err(exc)
        return report

    per_bout = {k: (preds[k] == expected[k]) for k in sorted(expected_keys)}
    matched = sum(1 for v in per_bout.values() if v)
    report.update(
        valid_format=True,
        per_bout_correct=per_bout,
        matched=matched,
        continuous_score=matched / total if total else 0.0,
        reward=1 if matched == total else 0,
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt", required=True, type=Path)
    parser.add_argument("--pred", required=True, type=Path)
    parser.add_argument("--reward", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    expected: dict[str, str] = json.loads(args.gt.read_text(encoding="utf-8"))["predictions"]
    report = grade(args.pred, expected)

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.reward.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    args.reward.write_text(f"{report['reward']}\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=True))


if __name__ == "__main__":
    main()
