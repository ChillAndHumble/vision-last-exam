# Authoring Notes: `sport-curling-shotrock-001`

## Provenance

All 12 clips originate from a single 1080p Olympic curling broadcast (`BV192zTBrEuU`, Beijing 2022 Winter Olympics Women's Curling: CHN vs GBR, `1920x1080 @ 25 fps`, `Bilibili-Academic-Research`). CHN (red jackets) plays **red-handled stones**; GBR (white jackets) plays **yellow-handled stones**.

Every clip uses the exact same uniform overhead square crop (`crop=916:916:502:162`, scaled to `512x512 @ 25 fps`, CBR `450 kbps` H.264 `nal-hrd=cbr`, silent `-an`, metadata stripped with `-map_metadata -1 -fflags +bitexact`, verified `start_time = 0.000000` across all 12 files). This removes 100% of top-left scoreboard text, border lines, remaining-stone counter icons, Olympic rings watermarks, and side boards while preserving the overhead house geometry. Every frame of all 12 clips is strictly overhead (`strict_zero_face`).

## Exact Clip Manifest & Ground Truth (10 Distinct Ends, Active `2.40 s` Windows)

Every test clip (`shot_01..shot_10`, shuffled with unique seed `2026123102`) is drawn from a **distinct end (`1ST..10TH END`)** to eliminate cross-clip end continuity. In response to review feedback on `shot_02`, static End-7 clip `E7_143` was replaced with active End-7 delivery `E7_139` (`6087.00–6089.40 s`), and all 10 test clips were adjusted to `2.40 s` (`60 frames @ 25 fps`) active house-entry windows where the incoming stone is clearly moving prior to final collision/settling.

Ground truth was verified visually on unobstructed settled overhead frames using a green center-pin crosshair and concentric measurement rings centered on the white button pin inside the red 4-foot ring.

| Clip | Source Seg | End | Shooter | Outcome | Source Window (s) | Settled (s) | Dur (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ref_01.mp4` | `R_A189` | `E8_ref` | `red` | `red` | `7976.80–7982.40` | `7982.40` | `5.60` |
| `ref_02.mp4` | `Y_001` | `E1_ref` | `yellow` | `yellow` | `236.20–241.80` | `241.80` | `5.60` |
| `shot_01.mp4` | `E4_069` | `4TH` | `yellow` | `red` | `3063.00–3065.40` | `3084.50` | `2.40` |
| `shot_02.mp4` | `E8_166` | `8TH` | `yellow` | `yellow` | `7101.20–7103.60` | `7128.50` | `2.40` |
| `shot_03.mp4` | `E7_139` | `7TH` | `red` | `red` | `6087.00–6089.40` | `6095.50` | `2.40` |
| `shot_04.mp4` | `E3_054` | `3RD` | `red` | `yellow` | `2418.40–2420.80` | `2428.50` | `2.40` |
| `shot_05.mp4` | `E2_033` | `2ND` | `yellow` | `yellow` | `1562.60–1565.00` | `1576.50` | `2.40` |
| `shot_06.mp4` | `E6_104` | `6TH` | `yellow` | `red` | `4830.20–4832.60` | `4838.50` | `2.40` |
| `shot_07.mp4` | `E9_205` | `9TH` | `yellow` | `yellow` | `8537.00–8539.40` | `8560.50` | `2.40` |
| `shot_08.mp4` | `E5_082` | `5TH` | `red` | `red` | `3578.20–3580.60` | `3586.50` | `2.40` |
| `shot_09.mp4` | `E1_010` | `1ST` | `yellow` | `yellow` | `570.40–572.80` | `576.50` | `2.40` |
| `shot_10.mp4` | `E10_242` | `10TH` | `red` | `red` | `9906.20–9908.60` | `9914.50` | `2.40` |

## Balance & Anti-Shortcut Audit

Across `shot_01..shot_10` (`1.86 MiB` total assets, `35.20 s` total duration, `1/1024 ≈ 0.10%` random-guess chance):
- Final shot rock: **5 `red` / 5 `yellow` (`50.0%`)**
- Shooter team: **4 `red` / 6 `yellow`** (both classes appear for both shooters; shooter-only baseline = `7/10`, `reward = 0`)
- Distinct ends: **10/10** (zero cross-clip end continuity)
- Single-frame corner/color checks (last frame): `top_left_mean <= 7/10`, `top_right_mean <= 7/10`, `yellow_hsv_px <= 7/10`, `red_hsv_px <= 7/10`, `dark_px <= 7/10` (`reward = 0`; top-left border fully removed with pure white ice `206.7–241.0`).

Run `python3 tasks/sport-curling-shotrock-001/authoring/shortcut_audit.py` to reproduce all 9 baselines (all score `reward = 0`):
- `always_predict_shooter_color`: `7/10` (`reward=0`)
- `always_predict_pre_shot_leader`: `3/10` (`reward=0`)
- `file_size_bytes (LOO)`: `6/10` (`reward=0`, CBR `450k` equalizes 8/10 test clips to `128.7 KiB`)
- `global_and_upper_hsv (1-NN / logreg)`: `5/10` / `6/10` (`reward=0`)
- `incoming_stone_speed (LOO)`: `8/10` (`reward=0`, intended motion physics proxy)
- `camera_pan_and_energy (1-NN / logreg)`: `8/10` / `5/10` (`reward=0`)
- `final_frame_stone_pos (1-NN / logreg)`: `5/10` / `6/10` (`reward=0`)
- `house_color_pixel_ratio (LOO)`: `0/10` (`reward=0`)
- `combined_features (1-NN / 3-NN / L2 logreg)`: `4/10` / `6/10` / `7/10` (`reward=0`)

## Frontier Model Self-Evaluation

- **v3 (current `2.40 s` active-entry clips):** `Gemini 4 (gemini-4-neon-high)` in an airgapped Antigravity agent harness (`web_search = 0`, Python/OpenCV/SciPy/FFmpeg code execution enabled) — **`reward = 0` (`9/10` correct)**. The evaluator confirmed all 10/10 test clips show a clearly moving incoming stone with zero static clips or broadcast overlays, stabilized rail-camera frames to `0.49–0.86 px`, calibrated velocity-dependent ice friction and granite restitution from `ref_01`/`ref_02`, and ran 2D rigid-body Monte Carlo simulations, missing 1 tight takeout shot under partial sweeper occlusion.
