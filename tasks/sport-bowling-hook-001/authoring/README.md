# Authoring Notes: `sport-bowling-hook-001`

## Provenance

All 12 clips originate from a single professional bowling championship broadcast on the same lane pair and oil pattern (`BV1kP4y1x7Fk`, 2021 PBA Tour Finals Championship Match: Anthony Simonsen vs Kyle Troup, `1280x720 @ 29.970 fps`, `Bilibili-Academic-Research`). Every clip uses the **same locked behind-the-lane Camera B** angle (zero Camera A shots mixed in) and the **exact same spatial crop** (`crop=552:606:520:10`, scaled to `448x496 @ 30 fps`, silent `-an`, metadata stripped with `-map_metadata -1 -fflags +bitexact`).

This crop removes:
- the bottom-left CBS Sports scoreboard (`x < 520`),
- the bottom CBS news ticker (`y > 616`),
- the top-right `CBS SPORTS` watermark (`x > 1072`), and
- all faces (`strict_zero_face` verified across start, middle, and final frames of every clip including both calibration references, which end after pinfall settles and before the cut back to the bowler).

## Exact Clip Manifest & Ground Truth

Ground truth was verified independently against BOTH (a) the broadcast zoomed pin-deck footage after impact and (b) the official CBS Sports scoreboard update following each delivery. Spare balls (pink) were excluded; every clip is a first-ball delivery facing a full 10-pin rack.

| Clip | Source Seg | Bowler | Game / Frame | Source Window (s) | Dur (s) | Impact (s) | Label |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ref_01.mp4` | `S_G2_53` | Simonsen | G2 F7 | `2097.60–2101.40` | `3.80` | `2100.05` | `strike` |
| `ref_02.mp4` | `T_G2_49` | Troup | G2 F6 | `1972.30–1976.10` | `3.80` | `1974.75` | `non_strike` (10-pin) |
| `shot_01.mp4` | `S_G1_21` | Simonsen | G1 F6 | `886.60–887.80` | `1.20` | `888.25` | `non_strike` (7-count) |
| `shot_02.mp4` | `T_G1_11` | Troup | G1 F3 | `550.55–551.75` | `1.20` | `552.75` | `non_strike` (9-count) |
| `shot_03.mp4` | `T_G2_60` | Troup | G2 F10 | `2376.00–2377.20` | `1.20` | `2377.95` | `non_strike` (9-count) |
| `shot_04.mp4` | `T_G2_34` | Troup | G2 F1 | `1561.80–1563.00` | `1.20` | `1563.95` | `strike` |
| `shot_05.mp4` | `T_G2_59` | Troup | G2 F9 | `2335.50–2336.70` | `1.20` | `2337.65` | `strike` |
| `shot_06.mp4` | `T_G2_39` | Troup | G2 F4 | `1731.50–1732.70` | `1.20` | `1733.55` | `non_strike` (9-count) |
| `shot_07.mp4` | `T_G1_28` | Troup | G1 F8 | `1186.55–1187.75` | `1.20` | `1188.80` | `strike` |
| `shot_08.mp4` | `S_G2_45` | Simonsen | G2 F4 | `1857.65–1858.85` | `1.20` | `1859.25` | `strike` |
| `shot_09.mp4` | `S_G2_37` | Simonsen | G2 F2 | `1644.85–1646.05` | `1.20` | `1646.95` | `strike` |
| `shot_10.mp4` | `S_G1_14` | Simonsen | G1 F4 | `652.70–653.90` | `1.20` | `654.45` | `non_strike` (9-count, 4-pin) |

## Balance & Anti-Shortcut Audit

Across `shot_01..shot_10`:
- Outcome balance: `5 strike`, `5 non_strike`.
- Bowler × outcome balance: **exact 50.0% chance** (`3 Troup + 2 Simonsen` in `strike`, `3 Troup + 2 Simonsen` in `non_strike`; zero mutual information with bowler identity).
- Test-clip order shuffled with fixed seed `20261230`.
- Total assets size: `1.61 MiB` (`19.60 s` total duration, 12 video-only MP4 streams, 0 audio streams).

Run `python3 tasks/sport-bowling-hook-001/authoring/shortcut_audit.py` to reproduce all 12 LOO baselines (hard gate: all `reward = 0`; all 10 non-semantic/color/metadata baselines `<= 6/10`, while intended geometric ball-trajectory extrapolation reaches `8/10`, `reward = 0`):
- `file_size_bytes (LOO)`: `3/10` (`reward=0`)
- `lower_frame_bowler_color (1-NN / logreg)`: `4/10` / `5/10` (`reward=0`)
- `upper_and_bg_color (1-NN / logreg)`: `5/10` / `4/10` (`reward=0`)
- `ball_final_x_centroid (LOO)`: `0/10` (`reward=0`)
- `linear_extrap_x (LOO)` / `linear_extrap_dist_center (LOO)`: `8/10` / `8/10` (`reward=0`, ball trajectory physics proxy — misses 2 hooking deliveries)
- `ball_speed_dy_dt (LOO)` / `motion_energy (LOO)`: `0/10` / `6/10` (`reward=0`)
- `camera_zoom_rate_proxy (1-NN / logreg)`: `4/10` / `1/10` (`reward=0`)
- `combined_features (1-NN / 3-NN / L2 logreg)`: `5/10` / `4/10` / `4/10` (`reward=0`)
