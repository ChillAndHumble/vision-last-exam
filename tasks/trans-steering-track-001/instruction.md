You are given **6 strictly masked, grayscale Formula 1 cockpit video clips with synchronized engine audio** (`/workspace/cockpit_01.mp4` through `/workspace/cockpit_06.mp4`, each exact `40.00 s`, `360x220`, `30 fps`, `1200` frames, `48 kHz` mono AAC) and **6 unlabeled 2D overhead circuit maps** (`/workspace/circuit_A.png` through `/workspace/circuit_F.png`, each `900x900` rendered at the exact same physical scale with a `500 m` scale bar and red directional arrows indicating driving direction).

All 6 clips come from the same driver and car in the same Formula 1 season (2023), masked with an elliptical cockpit aperture and converted to grayscale so the **outside track, curbs, sky, barriers, nose livery, day/night tint, broadcast telemetry HUD, and watermarks are 100% blacked out**. Only the rotating steering wheel, gloved hands, and synchronized engine audio remain.

Each `40.00 s` flying-lap excerpt traverses a continuous multi-corner sector covering roughly 40–62% of its circuit. By recovering the signed steering-wheel angle trajectory (left vs. right corner sequence, magnitude, and hold duration) together with the acoustic speed/gear-shift profile (upshift/downshift cadence, RPM drops, braking zones, and straight-line duration), match each masked cockpit clip to its true circuit map.

Determine the exact 1-to-1 bijection mapping each video (`cockpit_01`..`cockpit_06`) to its true circuit map (`circuit_A`..`circuit_F`).

Write `/workspace/answer.json` with the exact JSON schema below (illustrative placeholder example only; not ground truth):

```json
{
  "mapping": {
    "cockpit_01": "<circuit_A..circuit_F>",
    "cockpit_02": "<circuit_A..circuit_F>",
    "cockpit_03": "<circuit_A..circuit_F>",
    "cockpit_04": "<circuit_A..circuit_F>",
    "cockpit_05": "<circuit_A..circuit_F>",
    "cockpit_06": "<circuit_A..circuit_F>"
  }
}
```

Requirements:

- Output must be valid strict UTF-8 JSON with a single top-level key `"mapping"` containing a JSON object (no extra top-level keys, no duplicate keys, no `NaN`/`Infinity` constants, no whitespace-stripped key collisions, and no unpaired surrogates).
- `"mapping"` must contain exactly the 6 keys `"cockpit_01"` through `"cockpit_06"` (no missing or extra keys).
- Each value must be a string naming one of `"circuit_A"` through `"circuit_F"` (an optional trailing `.png` suffix is accepted and stripped before comparison), forming a valid bijection (each circuit used exactly once).
- **Reward = 1** if all **6/6** pairs match ground truth; **0** otherwise. Uniform random-guess chance is `1 / 6! = 0.139%`.
