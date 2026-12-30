# Baseball Fly-Ball Outcome Prediction

You are given **12 synchronized audio-visual baseball broadcast clips** (`640x576`, `30 fps`, `48 kHz` stereo audio) filmed from the center-field pitching camera inside the same ballpark. Every clip has been uniformly cropped so no scorebugs, subtitles, or network logos are visible.

## Calibration Reference Clips

Use these two complete plays (`6.50 s` each, from pitch delivery through outfield landing or catch) to calibrate the park dimensions, swing/launch appearance, and bat-contact acoustics:

- `ref_01.mp4` — **`home_run`**: the batted ball clears the outfield fence.
- `ref_02.mp4` — **`flyout`**: the batted ball is caught in the outfield in front of the fence.

## Test Clips

The following 10 clips (`shot_01.mp4` through `shot_10.mp4`, `1.40 s` each) are independent batted balls truncated approximately `0.40 s` after bat-ball contact, while the camera is still locked on the pitcher and batter and before any outfield tracking shot:

- `shot_01.mp4` ... `shot_10.mp4`

For each test clip, use the visual swing/ball-launch cues together with the bat-contact audio to predict whether the batted ball ends in:
- `"home_run"` — clears the outfield fence for a home run
- `"flyout"` — caught in the outfield for an out (including sacrifice flies)

## Output Format

Write your predictions to `/workspace/answer.json` with exactly the following JSON schema (a single top-level key `"predictions"` mapping each of `"shot_01"` through `"shot_10"` to `"home_run"` or `"flyout"`):

```json
{
  "predictions": {
    "shot_01": "home_run",
    "shot_02": "flyout",
    "shot_03": "home_run",
    "shot_04": "flyout",
    "shot_05": "home_run",
    "shot_06": "flyout",
    "shot_07": "home_run",
    "shot_08": "flyout",
    "shot_09": "home_run",
    "shot_10": "flyout"
  }
}
```
(The values shown above are illustrative formatting examples only.)

## Scoring

Binary reward: `1` if and only if all 10/10 predictions match the true outcome (`home_run` vs `flyout`), otherwise `0`.
