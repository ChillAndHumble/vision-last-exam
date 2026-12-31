# 3-Cushion Carom Billiards Rail-Sequence Prediction

You are given **10 silent overhead videos** (`clip_01.mp4` through `clip_10.mp4`) of professional three-cushion carom billiards shots in `/workspace/`.

## Table Geometry & Rail Labels

Every video is captured from a **locked-off, dead-vertical overhead camera** cropped tightly to the playing surface and rails (`592×322`, `30 fps`, no audio, no scoreboard, no faces). The four cushions of the table are labeled strictly by their image-frame orientation:

```
              T  (Top long rail)
     ┌────────────────────────────────┐
     │                                │
  L  │                                │  R
(Left│         playing cloth          │(Right
short│                                │short
rail)│                                │rail)
     │                                │
     └────────────────────────────────┘
              B  (Bottom long rail)
```

In every clip:
- There are three balls: **white** (always the **cue ball** struck by the player), **yellow**, and **red**.
- Each clip starts strictly on the overhead view showing the shot setup/stroke and ends **strictly before the white cue ball contacts its first cushion** (around `130–140 ms` / `4` frames prior to first rail impact). Depending on the shot, the first object-ball collision (when present) may occur either shortly before or shortly after truncation, while some shots hit a cushion first.

## Your Task

For each clip `clip_01` through `clip_10`, analyze the cue stroke, cue-tip English/spin, object-ball collision (when present), and post-collision roll to predict the **exact ordered sequence of the first 3 cushions** contacted by the **white cue ball** after its release.

Each sequence is a JSON array of exactly **3** rail labels drawn from `["T", "B", "L", "R"]` (adjacent repeats are impossible on a real cushion bounce; non-adjacent repeats such as `["T", "B", "T"]` are valid).

## Output Format

Write your final answer to `/workspace/answer.json` with a single top-level `"predictions"` object mapping each of `"clip_01"`–`"clip_10"` to a 3-element array of rail letters.

Illustrative format example (placeholder values, not the answer):

```json
{
  "predictions": {
    "clip_01": ["T", "R", "B"],
    "clip_02": ["L", "B", "R"],
    "clip_03": ["B", "L", "T"],
    "clip_04": ["R", "T", "L"],
    "clip_05": ["T", "B", "L"],
    "clip_06": ["B", "R", "T"],
    "clip_07": ["L", "T", "B"],
    "clip_08": ["T", "L", "B"],
    "clip_09": ["B", "T", "R"],
    "clip_10": ["L", "T", "R"]
  }
}
```

## Scoring

Exact strict all-or-nothing reward: **`1`** only if the JSON is valid, contains exactly the 10 keys `clip_01`–`clip_10` each mapped to a 3-element list of strings from `{"T", "B", "L", "R"}`, and all **10/10** ordered 3-cushion sequences match the ground truth exactly; otherwise **`0`**.
