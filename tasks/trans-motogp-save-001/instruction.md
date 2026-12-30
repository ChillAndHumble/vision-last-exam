# Motorcycle Instability Outcome Prediction

You are given **12 silent trackside motorcycle-racing videos** (`640x360`, `25 fps`, no audio) filmed on dry daytime asphalt circuits. Every clip has been uniformly interior-cropped so no scoring graphics, timers, subtitles, or watermarks are visible.

## Calibration Reference Clips

Use these two complete instability sequences in `/workspace/` to calibrate the distinction between a recovered save and a crash:

- `ref_01.mp4` (`3.40 s`) — **`save`**: the front end tucks at extreme lean angle, yet the rider stabilizes the motorcycle and continues riding upright.
- `ref_02.mp4` (`3.20 s`) — **`crash`**: the front end loses traction at lean angle and the motorcycle goes down onto the tarmac.

## Test Clips

The following 10 clips (`shot_01.mp4` through `shot_10.mp4`, `1.40 s` each) show independent traction-loss and instability events, truncated strictly while the rider is still on the motorcycle on dry asphalt (before any separation, ground slide, or full recovery):

- `shot_01.mp4` ... `shot_10.mp4`

For each test clip, inspect the tire-slip, lean-angle, suspension, handlebar, and body-position dynamics and predict whether the incident ends in:
- `"save"` — the rider regains control and stays on the motorcycle
- `"crash"` — the rider loses control and crashes

## Output Format

Write your predictions to `/workspace/answer.json` with exactly the following JSON schema (a single top-level key `"predictions"` mapping each of `"shot_01"` through `"shot_10"` to `"save"` or `"crash"`):

```json
{
  "predictions": {
    "shot_01": "save",
    "shot_02": "crash",
    "shot_03": "save",
    "shot_04": "crash",
    "shot_05": "save",
    "shot_06": "crash",
    "shot_07": "save",
    "shot_08": "crash",
    "shot_09": "save",
    "shot_10": "crash"
  }
}
```
(The values shown above are illustrative formatting examples only.)

## Scoring

Binary reward: `1` if and only if all 10/10 predictions match the true outcome (`save` vs `crash`), otherwise `0`.
