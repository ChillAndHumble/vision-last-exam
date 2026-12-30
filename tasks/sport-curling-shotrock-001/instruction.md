# Curling Shot-Rock Outcome Prediction

You are given **14 silent overhead curling videos** (`512x512`, `25 fps`, no audio) filmed from the top-down house camera of the same championship match. The two teams play with **red-handled stones** and **yellow-handled stones**.

In curling, **shot rock** is the single stone resting closest to the exact center of the white pin inside the red 4-foot button once all moving stones come to rest.

## Calibration Reference Clips

Use these two complete throws (`5.60 s` each) to calibrate the ice speed, curl behavior, and granite-on-granite collision dynamics on this sheet:

- `ref_01.mp4` — final shot rock is **`red`** (red shooter knocks yellow out and sticks inside the house)
- `ref_02.mp4` — final shot rock is **`yellow`** (yellow shooter knocks red out and sticks inside the house)

## Test Clips

The following 12 clips (`shot_01.mp4` through `shot_12.mp4`, `1.60 s` each) are independent throws recorded on the same sheet, truncated before the throw finishes (prior to final collision and/or stopping). On every clip, the throwing team's opponent holds shot rock prior to the throw.

For each test clip, predict which team owns **shot rock** once all stones stop moving:
- `"red"` — a red-handled stone finishes closest to the exact center of the button
- `"yellow"` — a yellow-handled stone finishes closest to the exact center of the button

The 12 test clips are exactly balanced across all axes:
- 6 `"red"` outcomes and 6 `"yellow"` outcomes
- 6 throws by red and 6 throws by yellow
- 6 flips (shooter takes shot rock) and 6 holds (opponent keeps shot rock)

## Output Format

Write your predictions to `/workspace/answer.json` with exactly the following JSON schema (single top-level key `"predictions"` mapping `"shot_01"` through `"shot_12"` to `"red"` or `"yellow"`):

```json
{
  "predictions": {
    "shot_01": "red",
    "shot_02": "yellow",
    "shot_03": "red",
    "shot_04": "yellow",
    "shot_05": "red",
    "shot_06": "yellow",
    "shot_07": "red",
    "shot_08": "yellow",
    "shot_09": "red",
    "shot_10": "yellow",
    "shot_11": "red",
    "shot_12": "yellow"
  }
}
```
(The values shown above are illustrative formatting examples only.)

## Scoring

Binary reward: `1` if and only if all 12/12 predictions match the true final shot rock (`red` vs `yellow`), otherwise `0`.
