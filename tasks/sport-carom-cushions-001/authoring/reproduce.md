# Reproducing `sport-carom-cushions-001`

## Sources

Two professional dead-vertical overhead three-cushion carom billiards broadcasts on Bilibili (`strict_zero_face` tight table-only crops, zero scoreboards, zero watermarks):

1. `BV1iq4y1D7Rg` — 2016 Three-Cushion Champions Cup (Marco Zanetti vs Torbjorn Blomdahl, `852x480`, `29.97 fps`, 7 clips). Crop: `crop=592:322:126:76`.
2. `BV1NL4y1q7po` — PBA Team League (Lee Mi-rae vs Kim Se-yeon, `852x480`, `30.00 fps`, 3 clips). Crop: `crop=590:320:132:46,scale=592:322:flags=lanczos`.

Clips are shuffled with unique seed **`2026123111`**. Every clip starts strictly on the continuous overhead shot (verified backward frame-by-frame up to `2.0 s` before cue release) and ends strictly **`4` frames (`~130-140 ms`) before first cushion contact (`t_c1`)**.

## Clip Manifest

| Clip | Source BV | Shot ID | `t_start` | `t_launch` | `t_cut` | `t_c1` | `t_c2` | `t_c3` | GT Seq |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `clip_01` | `BV1NL4y1q7po` | `P09_W` | `369.967s` | `371.97s` | `372.17s` | `372.30s` | `373.07s` | `373.93s` | `BRT` |
| `clip_02` | `BV1iq4y1D7Rg` | `Z69_W` | `2772.536s` | `2774.40s` | `2774.77s` | `2774.90s` | `2775.77s` | `2776.07s` | `BRT` |
| `clip_03` | `BV1iq4y1D7Rg` | `Z74_W` | `2914.178s` | `2915.23s` | `2915.50s` | `2915.63s` | `2916.10s` | `2916.74s` | `TLB` |
| `clip_04` | `BV1iq4y1D7Rg` | `Z41_W` | `1730.128s` | `1732.14s` | `1732.50s` | `1732.64s` | `1733.84s` | `1734.61s` | `BTR` |
| `clip_05` | `BV1iq4y1D7Rg` | `Z80_W` | `3071.001s` | `3071.53s` | `3072.03s` | `3072.17s` | `3072.84s` | `3074.50s` | `LTR` |
| `clip_06` | `BV1iq4y1D7Rg` | `Z55_W` | `2327.625s` | `2329.64s` | `2329.97s` | `2330.11s` | `2331.71s` | `2335.38s` | `TBT` |
| `clip_07` | `BV1NL4y1q7po` | `P16_W` | `714.867s` | `716.87s` | `717.47s` | `717.60s` | `718.50s` | `719.33s` | `BRT` |
| `clip_08` | `BV1iq4y1D7Rg` | `Z16_W` | `659.759s` | `660.77s` | `661.17s` | `661.30s` | `662.33s` | `663.24s` | `BTR` |
| `clip_09` | `BV1NL4y1q7po` | `P04_W` | `161.967s` | `163.97s` | `164.53s` | `164.67s` | `165.63s` | `170.10s` | `RTL` |
| `clip_10` | `BV1iq4y1D7Rg` | `Z88_W` | `3287.351s` | `3289.34s` | `3289.87s` | `3290.00s` | `3291.74s` | `3293.24s` | `TBL` |

## Encoding

Exact frame trim (`trim=start:end,setpts=PTS-STARTPTS`), uniform `592x322`, `30 fps`, silent CBR `900 kbps` `libx264` (`yuv420p`, `-an -map_metadata -1 -fflags +bitexact -movflags +faststart`), `start_time = 0.000000`. Total asset size: `2183948 bytes` (`2.08 MiB`, `20.65 s`).

## Verification & Audit

- Run `python authoring/shortcut_audit.py` to test zero-spin specular raycasters (`tail=2f..8f`), physical cushion restitution sweep, LOO-CV & in-sample oracle 3-param sweeps, priors, and metadata baselines directly on `environment/assets/clip_01.mp4`-`clip_10.mp4`.
- All 10 ground-truth bounce sequences were verified visually across trajectory overlays and frame-by-frame cushion-impact strips (all contacts `>35 px` from corners).
