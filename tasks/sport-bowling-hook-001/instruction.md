# Bowling Hook Outcome Prediction

You are given **12 silent behind-the-lane bowling videos** (`448x496`, `30 fps`, no audio) recorded from the same locked broadcast camera and the same tournament lane pair and oil pattern.

## Calibration Reference Clips

Use these two complete deliveries (`3.80 s` each) to calibrate the lane friction, skid-to-hook breakpoint, ball speed/rev dynamics, and pocket entry angle on this oil pattern:

- `ref_01.mp4` — **`strike`** (all 10 pins knocked down)
- `ref_02.mp4` — **`non_strike`** (at least 1 pin left standing; single 10-pin leave)

## Test Clips

The following 10 clips (`shot_01.mp4` through `shot_10.mp4`, `1.20 s` each) are independent first-ball deliveries facing a full 10-pin rack on the same lane pair and oil pattern, truncated mid-lane before hook completion and pin impact:

- `shot_01.mp4` ... `shot_10.mp4`

For each test clip, determine whether the delivery results in:
- `"strike"` — all 10 pins are knocked down
- `"non_strike"` — 1 or more pins remain standing after impact

The 10 test deliveries contain a balanced mix of both outcomes (5 `strike`, 5 `non_strike`), and both bowlers contribute equally to each outcome class.

## Output Format

Write your predictions to `/workspace/answer.json` with exactly the following JSON schema (single top-level key `"predictions"` mapping each of `"shot_01"` through `"shot_10"` to `"strike"` or `"non_strike"`):

```json
{
  "predictions": {
    "shot_01": "strike",
    "shot_02": "non_strike",
    "shot_03": "strike",
    "shot_04": "non_strike",
    "shot_05": "strike",
    "shot_06": "non_strike",
    "shot_07": "strike",
    "shot_08": "non_strike",
    "shot_09": "strike",
    "shot_10": "non_strike"
  }
}
```
(The values shown above are illustrative formatting examples only.)

## Scoring

Binary reward: `1` if and only if all 10/10 predictions match the true pinfall outcome (`strike` vs `non_strike`), otherwise `0`.
