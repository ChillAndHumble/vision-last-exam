# Authoring Notes: `sport-curling-shotrock-001`

## Provenance

All 14 clips originate from a single 1080p Olympic curling broadcast (`BV192zTBrEuU`, Beijing 2022 Winter Olympics Women's Curling: CHN vs GBR, `1920x1080 @ 25 fps`, `Bilibili-Academic-Research`). CHN (red jackets) plays **red-handled stones**; GBR (white jackets) plays **yellow-handled stones**.

Every clip uses the exact same uniform overhead square crop (`crop=980:980:470:84`, scaled to `512x512 @ 25 fps`, silent `-an`, metadata stripped with `-map_metadata -1 -fflags +bitexact`). This removes top-left remaining-stone counter icons (`y < 84`), Olympic rings watermark, and side boards while preserving the overhead sheet and 12-ft house. Every frame of all 14 clips is strictly overhead (`strict_zero_face`).

## Exact Clip Manifest & Ground Truth

Ground truth was verified visually on settled overhead frames using a green center-pin crosshair and concentric measurement rings drawn on the red 4-foot button.

| Clip | Source Seg | Cell | Shooter | Pre-Shot Leader | Outcome | Source Window (s) | Settled (s) | Dur (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ref_01.mp4` | `A_189` | A (flip) | `red` | `yellow` | `red` | `7976.80–7982.40` | `7982.40` | `5.60` |
| `ref_02.mp4` | `C_001` | C (flip) | `yellow` | `red` | `yellow` | `236.20–241.80` | `241.80` | `5.60` |
| `shot_01.mp4` | `A_178` | A (flip) | `red` | `yellow` | `red` | `7516.40–7518.00` | `7522.90` | `1.60` |
| `shot_02.mp4` | `B_040` | B (hold) | `red` | `yellow` | `yellow` | `1930.00–1931.60` | `1936.00` | `1.60` |
| `shot_03.mp4` | `C_088` | C (flip) | `yellow` | `red` | `yellow` | `3875.80–3877.40` | `3884.80` | `1.60` |
| `shot_04.mp4` | `A_242` | A (flip) | `red` | `yellow` | `red` | `9906.20–9907.80` | `9914.00` | `1.60` |
| `shot_05.mp4` | `C_205` | C (flip) | `yellow` | `red` | `yellow` | `8535.80–8537.40` | `8544.30` | `1.60` |
| `shot_06.mp4` | `D_039` | D (hold) | `yellow` | `red` | `red` | `1878.00–1879.60` | `1883.50` | `1.60` |
| `shot_07.mp4` | `B_139` | B (hold) | `red` | `yellow` | `yellow` | `6087.80–6089.40` | `6095.20` | `1.60` |
| `shot_08.mp4` | `D_169` | D (hold) | `yellow` | `red` | `red` | `7210.00–7211.60` | `7219.50` | `1.60` |
| `shot_09.mp4` | `C_166` | C (flip) | `yellow` | `red` | `yellow` | `7099.80–7101.40` | `7108.30` | `1.60` |
| `shot_10.mp4` | `A_070` | A (flip) | `red` | `yellow` | `red` | `3116.00–3117.60` | `3122.80` | `1.60` |
| `shot_11.mp4` | `D_229` | D (hold) | `yellow` | `red` | `red` | `9443.80–9445.40` | `9452.30` | `1.60` |
| `shot_12.mp4` | `B_042` | B (hold) | `red` | `yellow` | `yellow` | `2022.60–2024.20` | `2028.20` | `1.60` |

## Orthogonal 2×2 Balance & Anti-Shortcut Audit

Across `shot_01..shot_12` (shuffled with fixed seed `20261231`, `1.66 MiB` total assets, `30.40 s` total duration):
- Final shot rock: **6 `red` / 6 `yellow` (`50.0%`)**
- Shooter team: **6 `red` / 6 `yellow` (`50.0%`)**
- Outcome type: **6 `flip` / 6 `hold` (`50.0%`)**
- Exact cell counts: `3A + 3B + 3C + 3D`

Run `python3 tasks/sport-curling-shotrock-001/authoring/shortcut_audit.py` to reproduce all 9 baselines (all score `reward = 0`, max LOO accuracy `7/12` = `58.3%`):
- `always_predict_shooter_color`: `6/12` (`reward=0`)
- `always_predict_pre_shot_leader`: `6/12` (`reward=0`)
- `file_size_bytes (LOO)`: `3/12` (`reward=0`)
- `global_and_upper_hsv (1-NN)`: `7/12` (`reward=0`; 12-dim small-N `logreg=9/12`, `reward=0`)
- `incoming_stone_speed (LOO)`: `5/12` (`reward=0`)
- `camera_pan_and_energy (1-NN / logreg)`: `5/12` / `1/12` (`reward=0`)
- `final_frame_stone_pos (1-NN / logreg)`: `7/12` / `5/12` (`reward=0`)
- `house_color_pixel_ratio (LOO)`: `7/12` (`reward=0`)
- `combined_features (1-NN / 3-NN / L2 logreg)`: `5/12` / `6/12` / `7/12` (`reward=0`)
