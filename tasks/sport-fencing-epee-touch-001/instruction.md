Adjudicate the official electronic scoring outcome for each of the 10 real competitive women's epee fencing clips in `/workspace/` (`bout_01.mp4` through `bout_10.mp4`).

Each clip is a synchronized 30 fps audio-visual recording (2.00 s, 60 frames, 1024x358, 48 kHz mono piste audio) cropped strictly to the fencers and truncated right before the broadcast scoring lights illuminate. All scoreboards, scoring-light bars, and post-touch reactions have been removed.

Rules for epee adjudication (FIE standard):
- The entire body (mask, torso, arms, hands, legs, and feet) is a valid target.
- There is no right-of-way priority rule in epee.
- Hits on the grounded steel bell guard, opposing blade, or piste are non-scoring.
- The electronic scoring apparatus applies a 40-50 ms lockout window:
  - `"left_only"`: only the fencer on the left registers a valid touch (the right fencer misses, hits a non-scoring surface, or lands strictly after the lockout window).
  - `"right_only"`: only the fencer on the right registers a valid touch.
  - `"double_touch"`: both fencers land valid touches within the 40-50 ms lockout window.
- Every clip ends in a valid scoring touch (`left_only`, `right_only`, or `double_touch`); there are no zero-touch exchanges.

Write your answer to `/workspace/answer.json` as a single UTF-8 JSON object with the following exact schema (no extra keys, no duplicate keys, no comments):

```json
{
  "predictions": {
    "bout_01": "<outcome>",
    "bout_02": "<outcome>",
    "bout_03": "<outcome>",
    "bout_04": "<outcome>",
    "bout_05": "<outcome>",
    "bout_06": "<outcome>",
    "bout_07": "<outcome>",
    "bout_08": "<outcome>",
    "bout_09": "<outcome>",
    "bout_10": "<outcome>"
  }
}
```

Replace each `<outcome>` placeholder with one of the three exact lowercase strings: `"left_only"`, `"right_only"`, or `"double_touch"`.

Grading is strict binary `{0, 1}`: exact match on all 10 bouts scores `1`; any mismatch, missing key, extra key, duplicate key, or malformed JSON scores `0`.
