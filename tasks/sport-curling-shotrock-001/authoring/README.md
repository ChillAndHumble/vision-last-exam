# Authoring Notes: `sport-curling-shotrock-001`

## Provenance

All 12 clips originate from a single 1080p Olympic curling broadcast (`BV192zTBrEuU`, Beijing 2022 Winter Olympics Women's Curling: CHN vs GBR, `1920x1080 @ 25 fps`, `Bilibili-Academic-Research`). CHN (red jackets) plays **red-handled stones**; GBR (white jackets) plays **yellow-handled stones**.

Every clip uses the exact same uniform overhead square crop (`crop=932:932:494:146`, scaled to `512x512 @ 25 fps`, CBR `450 kbps` H.264 `nal-hrd=cbr`, silent `-an`, metadata stripped with `-map_metadata -1 -fflags +bitexact`). This removes top-left scoreboard text and remaining-stone counter icons, the Olympic rings watermark, and side boards while preserving the overhead house geometry. Every frame of all 12 clips is strictly overhead (`strict_zero_face`).

## Exact Clip Manifest & Ground Truth (10 Distinct Ends)

Every test clip (`shot_01..shot_10`) is drawn from a **distinct end (`1ST..10TH END`)** to eliminate cross-clip end continuity. Ground truth was verified visually on unobstructed settled overhead frames using a green center-pin crosshair and concentric measurement rings centered on the white button pin inside the red 4-foot ring.

| Clip | Source Seg | End | Shooter | Outcome | Source Window (s) | Settled (s) | Dur (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ref_01.mp4` | `R_A189` | `E8_ref` | `red` | `red` | `7976.80–7982.40` | `7982.40` | `5.60` |
| `ref_02.mp4` | `Y_001` | `E1_ref` | `yellow` | `yellow` | `236.20–241.80` | `241.80` | `5.60` |
| `shot_01.mp4` | `E2_033` | `2ND` | `yellow` | `yellow` | `1562.00–1563.60` | `1576.50` | `1.60` |
| `shot_02.mp4` | `E7_143` | `7TH` | `red` | `red` | `6220.00–6221.60` | `6244.50` | `1.60` |
| `shot_03.mp4` | `E9_205` | `9TH` | `yellow` | `yellow` | `8536.00–8537.60` | `8560.50` | `1.60` |
| `shot_04.mp4` | `E6_104` | `6TH` | `yellow` | `red` | `4830.00–4831.60` | `4838.50` | `1.60` |
| `shot_05.mp4` | `E8_166` | `8TH` | `yellow` | `yellow` | `7100.00–7101.60` | `7128.50` | `1.60` |
| `shot_06.mp4` | `E3_054` | `3RD` | `red` | `yellow` | `2418.00–2419.60` | `2428.50` | `1.60` |
| `shot_07.mp4` | `E4_069` | `4TH` | `yellow` | `red` | `3062.00–3063.60` | `3084.50` | `1.60` |
| `shot_08.mp4` | `E1_010` | `1ST` | `yellow` | `yellow` | `570.00–571.60` | `576.50` | `1.60` |
| `shot_09.mp4` | `E10_242` | `10TH` | `red` | `red` | `9906.00–9907.60` | `9914.50` | `1.60` |
| `shot_10.mp4` | `E5_082` | `5TH` | `red` | `red` | `3578.00–3579.60` | `3586.50` | `1.60` |

## Balance & Anti-Shortcut Audit

Across `shot_01..shot_10` (shuffled with fixed seed `20261231`, `1.43 MiB` total assets, `27.20 s` total duration, `1/1024 ≈ 0.10%` random-guess chance):
- Final shot rock: **5 `red` / 5 `yellow` (`50.0%`)**
- Shooter team: **4 `red` / 6 `yellow`** (both classes appear for both shooters; shooter-only baseline = `7/10`, `reward = 0`)
- Distinct ends: **10/10** (zero cross-clip end continuity)

Run `python3 tasks/sport-curling-shotrock-001/authoring/shortcut_audit.py` to reproduce all 9 baselines (all score `reward = 0`, max LOO accuracy `7/10` = `70.0%`):
- `always_predict_shooter_color`: `7/10` (`reward=0`)
- `always_predict_pre_shot_leader`: `3/10` (`reward=0`)
- `file_size_bytes (LOO)`: `5/10` (`reward=0`, CBR `450k` equalizes 9/10 test clips to `84.5 KiB`)
- `global_and_upper_hsv (1-NN / logreg)`: `2/10` / `2/10` (`reward=0`)
- `incoming_stone_speed (LOO)`: `3/10` (`reward=0`)
- `camera_pan_and_energy (1-NN / logreg)`: `4/10` / `3/10` (`reward=0`)
- `final_frame_stone_pos (1-NN / logreg)`: `6/10` / `7/10` (`reward=0`)
- `house_color_pixel_ratio (LOO)`: `3/10` (`reward=0`)
- `combined_features (1-NN / 3-NN / L2 logreg)`: `1/10` / `2/10` / `5/10` (`reward=0`)
