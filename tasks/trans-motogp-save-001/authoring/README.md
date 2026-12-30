# Authoring Notes: `trans-motogp-save-001`

## Provenance & Uniform Processing

All 12 clips originate from clean 1080p MotoGP trackside broadcast footage on Bilibili (`Bilibili-Academic-Research`, see `provenance.json` for exact BV IDs and timestamps). Every clip uses the **exact same uniform interior 16:9 crop** (`crop=1344:756:288:162`, scaled via Lanczos to `640x360 @ 25 fps`, H.264 `libx264 -preset slow -crf 23 -pix_fmt yuv420p`, strictly silent `-an`, metadata stripped with `-map_metadata -1 -fflags +bitexact -movflags +faststart`).

This uniform crop eliminates:
- all corner broadcast logos, timing towers, year badges, and watermarks,
- all bottom-frame subtitles, and
- all unhelmeted faces (`strict_zero_face` visually verified across all 12 clips; only closed full-face racing helmets with visors appear).

All 10 test clips (`shot_01.mp4` .. `shot_10.mp4`) are strictly unique incidents (no duplicate multi-angle replays across splits), filmed on dry daytime asphalt from trackside cameras, and truncated to **exactly `1.40 s` (`35 frames @ 25 fps`)** while the rider is still on the motorcycle on asphalt prior to separation, ground slide, gravel entry, or upright recovery.

## Livery & Era Balancing

To prevent color, rider, livery, or video-compression shortcuts:
- Calibration references: both `ref_01.mp4` (`save`, `3.40 s`) and `ref_02.mp4` (`crash`, `3.20 s`) depict front-end tuck incidents of the same `#93` Repsol Honda bike.
- Test set (`seed = 20261231`): exact `3 Repsol #93 + 2 non-Repsol` parity in **both** `save` (`shot_01`, `shot_06`, `shot_08` + `shot_07`, `shot_10`) and `crash` (`shot_02`, `shot_04`, `shot_05` + `shot_03`, `shot_09`).
- Total assets size: `1.70 MiB` (`20.60 s` total duration, 0 audio streams).

## Ground Truth & Anti-Shortcut Audit

Every test label was visually verified against post-cutoff continuation frames (`+0.4 s` to `+3.5 s` after `f_last`) in the source videos; every crash clearly separates/goes down and every save cleanly recovers control.

Run `python3 tasks/trans-motogp-save-001/authoring/shortcut_audit.py` to reproduce all 12 LOO non-semantic baselines (gate: `reward = 0` and accuracy `<= 7/10`):
- `majority_class`: `0/10` (`0.0%`, `reward=0`)
- `file_size_1nn` / `file_size_lr`: `5/10` (`50.0%`) / `4/10` (`40.0%`) (`reward=0`)
- `global_hsv_stats`: `5/10` (`50.0%`, `reward=0`)
- `border_hsv_stats`: `4/10` (`40.0%`, `reward=0`)
- `laplacian_sharpness`: `5/10` (`50.0%`, `reward=0`)
- `optical_flow_mag`: `0/10` (`0.0%`, `reward=0`)
- `temporal_flow_ratio`: `7/10` (`70.0%`, `reward=0`)
- `last_frame_hsv_gravel`: `5/10` (`50.0%`, `reward=0`)
- `last_frame_grad_orient`: `3/10` (`30.0%`, `reward=0`)
- `combined_standard_lr`: `5/10` (`50.0%`, `reward=0`)
- `combined_knn3`: `5/10` (`50.0%`, `reward=0`)
