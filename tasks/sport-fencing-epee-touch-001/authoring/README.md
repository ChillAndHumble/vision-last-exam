# Authoring Notes: `sport-fencing-epee-touch-001`

## Source Provenance
- **Source platform:** Bilibili (`Bilibili-Academic-Research`)
- **Source ID:** `BV1Rq4y1g7bF` (*2020-2021 赛季全国击剑冠军赛（蓬莱站）暨十四运预赛第一站 女子重剑团体冠军赛 江苏 VS 辽宁*)
- **Why this match:** Single consistent 1080p @ 30.0 fps broadcast with 48 kHz live piste audio, opaque full fencing masks (`strict_zero_face`), royal-blue backdrop, zero commentator speech over live touches, zero electronic buzzer tones before the cut, and hardware-verified electronic scoring transitions (red/green lights + score increment).
- **Encoding:** Uniform `2.00 s` (`60` frames @ `30.0 fps`), `1024x358`, H.264 `yuv420p` (`-crf 20`), CBR `128 kbps` `48 kHz` mono AAC, stripped metadata (`-map_metadata -1 -fflags +bitexact`). Total size: `3.09 MiB` (`<= 30 MiB` Git limit).
- **Privacy (`strict_zero_face`):** Both fencers wear full opaque fencing masks across every frame of all 10 clips; all referee/spectator/scoreboard regions are cropped out.

## Bout Manifest & Objective Ground Truth

| Bout ID | Raw Event | Clip Start | Flash Onset (Excluded) | Score Transition | Ground Truth | Crop `(x, y, w, h)` | Size (B) |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | ---: |
| `bout_01` | `t_19_L` | `934.97s` | `936.97s` | `8-9 -> 9-9` | `left_only` | `[320, 420, 1280, 448]` | `320385` |
| `bout_02` | `t_07_D` | `551.60s` | `553.60s` | `1-3 -> 2-4` | `double_touch` | `[240, 420, 1200, 420]` | `333021` |
| `bout_03` | `t_50_D` | `2170.53s` | `2172.53s` | `21-19 -> 22-20` | `double_touch` | `[430, 420, 1200, 420]` | `369476` |
| `bout_04` | `t_31_L` | `1537.50s` | `1539.50s` | `14-13 -> 15-13` | `left_only` | `[260, 400, 1360, 476]` | `291487` |
| `bout_05` | `t_09_R` | `635.30s` | `637.30s` | `3-4 -> 3-5` | `right_only` | `[260, 420, 1280, 448]` | `325005` |
| `bout_06` | `t_33_D` | `1668.10s` | `1670.10s` | `15-13 -> 16-14` | `double_touch` | `[320, 420, 1280, 448]` | `299867` |
| `bout_07` | `t_22_L` | `1116.87s` | `1118.87s` | `10-9 -> 11-9` | `left_only` | `[300, 420, 1280, 448]` | `303012` |
| `bout_08` | `t_43_R` | `1913.10s` | `1915.10s` | `18-16 -> 18-17` | `right_only` | `[260, 400, 1360, 476]` | `346631` |
| `bout_09` | `t_11_R` | `719.70s` | `721.70s` | `4-6 -> 4-7` | `right_only` | `[220, 420, 1200, 420]` | `339328` |
| `bout_10` | `t_16_L` | `870.47s` | `872.47s` | `6-8 -> 7-8` | `left_only` | `[320, 420, 1280, 448]` | `312854` |

Class balance: `4 left_only`, `3 right_only`, `3 double_touch` (randomly shuffled with seed `20261230`). Uniform random-guess pass chance: $1/3^{10} = 0.00169\%$.

## Proof Artifacts
- `gt_proof.jpg`: 10-row contact frame + uncropped `PRE -> BOX -> NEW` scoreboard transition verification sheet.
- `clip_preview.jpg`: 10-row sanitized clip preview (`f=0, 40, 57, 59`) confirming zero watermarks, zero scoring lights, zero celebration leaks, and strict zero-face framing.
- `shortcut_audit.py`: Automated checks confirming majority-class, file-size, audio-only, and naive left-vs-right motion-energy baselines all fail (`reward = 0`).

## AI Usage Disclosure
Drafted with assistance from Antigravity coding/research agents (dataset scouting, automated flash/score-jump mining, media sanitization, Harbor 1.4 scaffolding, and robustness testing). Human contributor review and airgapped frontier model self-evaluation (`TASK_DESIGN.md §2.2`) are required prior to opening a PR.
