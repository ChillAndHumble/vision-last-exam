#!/usr/bin/env python3
"""Deterministic binary {0, 1} verifier for music-conductor-sync-001."""
import argparse
import json
from pathlib import Path


def _write_result(reward_path: Path, report_path: Path, reward: int, report: dict) -> None:
    reward_path.write_text(f"{reward}\n", encoding="utf-8")
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _no_duplicate_keys_hook(pairs):
    obj = {}
    stripped_seen = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key: {k!r}")
        sk = k.strip()
        if sk in stripped_seen:
            raise ValueError(f"whitespace-stripped key collision: {k!r} vs {stripped_seen[sk]!r}")
        stripped_seen[sk] = k
        obj[k] = v
    return obj


def _reject_constant(token: str):
    raise ValueError(f"non-standard JSON constant not allowed: {token}")


def _has_surrogate(obj) -> bool:
    if isinstance(obj, str):
        return any(0xD800 <= ord(ch) <= 0xDFFF for ch in obj)
    if isinstance(obj, list):
        return any(_has_surrogate(x) for x in obj)
    if isinstance(obj, dict):
        return any(_has_surrogate(k) or _has_surrogate(v) for k, v in obj.items())
    return False


def _fail(reward_path: Path, report_path: Path, reason: str) -> None:
    _write_result(reward_path, report_path, 0, {"reward": 0, "error": reason})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--reward", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()

    reward_path = Path(args.reward)
    report_path = Path(args.report)
    reward_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    gt = json.loads(Path(args.gt).read_text(encoding="utf-8"))
    gmap: dict[str, str] = gt["mapping"]
    expected_keys = set(gmap.keys())
    expected_vals = set(gmap.values())

    pred_path = Path(args.pred)
    if not pred_path.is_file():
        _fail(reward_path, report_path, "missing answer.json")
        return

    try:
        raw = pred_path.read_text(encoding="utf-8")
        if not raw.strip():
            raise ValueError("empty answer.json")
        pred = json.loads(
            raw,
            object_pairs_hook=_no_duplicate_keys_hook,
            parse_constant=_reject_constant,
        )
    except Exception as exc:
        _fail(reward_path, report_path, f"invalid JSON: {exc}")
        return

    if _has_surrogate(pred):
        _fail(reward_path, report_path, "unpaired surrogate in JSON")
        return

    if not isinstance(pred, dict):
        _fail(reward_path, report_path, "root JSON value must be an object")
        return

    if set(pred.keys()) != {"mapping"}:
        _fail(reward_path, report_path, f"expected single top-level key 'mapping', got {sorted(pred.keys())}")
        return

    pmap = pred["mapping"]
    if not isinstance(pmap, dict):
        _fail(reward_path, report_path, "'mapping' must be a JSON object")
        return

    norm_pmap = {}
    for k, v in pmap.items():
        if not isinstance(k, str) or not isinstance(v, str):
            _fail(reward_path, report_path, "all keys and values in 'mapping' must be strings")
            return
        ks = k.strip()
        vs = v.strip()
        if vs.endswith(".wav"):
            vs = vs[:-4]
        norm_pmap[ks] = vs

    if set(norm_pmap.keys()) != expected_keys:
        _fail(
            reward_path,
            report_path,
            f"mapping keys mismatch: expected {sorted(expected_keys)}, got {sorted(norm_pmap.keys())}",
        )
        return

    if set(norm_pmap.values()) != expected_vals or len(norm_pmap.values()) != len(expected_vals):
        _fail(
            reward_path,
            report_path,
            f"mapping values must be a bijection over {sorted(expected_vals)}",
        )
        return

    correct = 0
    details = {}
    for vid in sorted(expected_keys):
        exp = gmap[vid]
        got = norm_pmap[vid]
        ok = (got == exp)
        if ok:
            correct += 1
        details[vid] = {"expected": exp, "got": got, "ok": ok}

    total = len(expected_keys)
    reward = 1 if correct == total else 0
    _write_result(
        reward_path,
        report_path,
        reward,
        {
            "reward": reward,
            "correct": correct,
            "total": total,
            "is_bijection": True,
            "details": details,
        },
    )


if __name__ == "__main__":
    main()
