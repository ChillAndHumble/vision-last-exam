# Authoring Notes: `sport-baseball-homerun-001`

## Provenance & Uniform Processing

All 12 clips originate from two 720p MLB postseason broadcasts at the **same ballpark (Dodger Stadium)** under `Bilibili-Academic-Research`:
- **Calibration references (`ref_01.mp4`, `ref_02.mp4`):** `BV1jm12zdE6r` (2025 NLCS Game 4, MIL @ LAD, `gamePk=813031`), full `6.50 s` plays (`t_contact - 1.00 s` through `t_contact + 5.50 s`).
- **All 10 test clips (`shot_01.mp4` .. `shot_10.mp4`):** `BV1CyeG68Et2` (2025 World Series Game 3, 18-inning game, TOR @ LAD, `gamePk=813032`), truncated to **exact `1.40 s` (`42 frames @ 30 fps`)** spanning `[t_contact - 1.00 s, t_contact + 0.40 s]`, keeping every clip strictly on the center-field pitching camera before any outfield tracking cut.

Every clip uses the **exact same native 1:1 spatial crop** (`crop=640:576:264:0,fps=30`, H.264 `libx264 -preset slow -crf 23 -pix_fmt yuv420p`, `48 kHz` stereo AAC `128k`, metadata stripped with `-map_metadata -1 -fflags +bitexact -movflags +faststart`). This crop removes 100% of the FOX bottom-right scorebug, FOX top-right blur, and TBS top-left scorebug while keeping full pitcher, mound, batter, catcher, umpire, and launch sky. Front-row spectators behind home plate appear in broadcast framing, so `face_policy = "public_video_exception"`.

Total assets size: `3.88 MiB` (`27.00 s` total duration, 12 synchronized audio-visual MP4s).

## Four-Way Orthogonal Balance & Ground Truth

Ground truth outcomes, exit velocities, launch angles, and distances are verified independently against BOTH official MLB Stats API Statcast data (`gamePk=813032`, `813031`) AND uncropped broadcast outfield landing/catch frames (see `provenance.json`). Exact bat-ball contact times (`t_contact`) were aligned via high-pass (`>= 1.5 kHz`) audio-peak detection verified visually at `30 fps`.

Across `shot_01..shot_10` (shuffled seed `20261231`), **both** `home_run` and `flyout` satisfy exact four-way parity:
- **Outcome:** `5 home_run`, `5 flyout`
- **Team:** `4 LAD (white) + 1 TOR (grey)` in both classes
- **Batter handedness:** `3 L-bat + 2 R-bat` in both classes
- **Pitcher handedness:** `4 RHP + 1 LHP` in both classes (eliminating mound-falloff / camera-pan confounding)

## Anti-Shortcut Audit (17 Baselines: Visual + Audio + Metadata)

Run `python3 tasks/sport-baseball-homerun-001/authoring/shortcut_audit.py` to reproduce all 17 LOO baselines (all score `reward = 0`, max LOO accuracy `7/10` = `70.0%`):
- `majority_class`: `0/10` (`0.0%`)
- `file_size_1nn` / `file_size_lr`: `5/10` (`50.0%`) / `6/10` (`60.0%`)
- `global_hsv_stats` / `border_hsv_stats`: `2/10` (`20.0%`) / `4/10` (`40.0%`)
- `laplacian_sharpness`: `4/10` (`40.0%`)
- `optical_flow_mag`: `4/10` (`40.0%`)
- `last_5_frames_flow_pan`: `3/10` (`30.0%`) *(dropped from `8/10` after balancing `4 RHP + 1 LHP`!)*
- `last_frame_hsv_stats` / `last_frame_grad_orient`: `3/10` (`30.0%`) / `4/10` (`40.0%`)
- `audio_pre_contact_rms` / `audio_post_contact_rms` / `audio_post_minus_pre_db`: `5/10` / `7/10` / `4/10`
- `audio_spectral_cent_bw` / `audio_log_bands`: `5/10` (`50.0%`) / `4/10` (`40.0%`)
- `combined_standard_lr` / `combined_knn3`: `3/10` (`30.0%`) / `3/10` (`30.0%`)
