# Reproducing `art-soap-tomography-001` (v2 — 100% Raw Wire-Cut Reveals)

## Source

Single-creator studio overhead cold-process soap tutorials and raw wire-cut videos from `卜卜老师的手工皂教室` (`mid:1914564754`) on Bilibili. All 10 true reveals and all 8 decoys are unedited interior wire-cut cross-sections (zero post-cut hand-painting, zero window/bird/car/pagoda stamps).

- **10 true clip+bar pairs** (random seed `2026123107`):
  - `BV1XS2NzTEXD` (梅里雪山): `14.0–153.0 s` pour (includes sun rod & purple sky) -> `171.0 s` raw cut
  - `BV1rH1fzwELZ` (跃入粉海): `18.0–121.0 s` pour -> `BV1qjUzzyEC7` `88.0 s` raw cut
  - `BV1LQUdzdEBw` (载着夕阳追晚霞): `16.0–96.0 s` pour -> `114.0 s` raw wire-cut
  - `BV1u3kYzAEoJ` (七姐妹白崖): `18.0–121.0 s` pour -> `124.5 s` raw wire-cut
  - `BV1LPk2zLE8y` (紫色的沼泽): `20.0–233.0 s` pour -> `238.5 s` raw wire-cut
  - `BV15ACTziERV` (春之花海): `16.0–165.0 s` pour -> `BV1VACTziEfS` `12.0 s` raw wire-cut
  - `BV1uxUGz9EgQ` (彩虹落在山那边): `20.0–81.0 s` pour -> `BV1MxUGz9Eyx` `32.0 s` unedited bar face
  - `BV1d7m9zjEq7` (金辉晚照雷峰塔): `18.0–113.0 s` pour -> `126.0 s` raw wire-cut
  - `BV1wmSpzVEsH` (奶油刮板): `26.0–84.0 s` pour -> `114.0 s` unedited bar face
  - `BV1tDUmzWEQF` (渐变分层): `16.0–85.0 s` pour -> `96.0 s` raw wire-cut
- **8 hard same-creator decoys** (distinct raw loaf-mold cross-sections):
  - `BV1Hs16z7ERg`, `BV18sCVz1EL6`, `BV1QeSPzuE3x`, `BV1UDUmzWE43`, `BV1rH1fzwEGE`, `BV1m21mzLEo1`, `BV19iy8zKEMF`, `BV1YoCez5EV7`

## Preprocessing

- Videos (`clip_01.mp4`–`clip_10.mp4`): uniform crop `480x252` at `(x=0, y=224)` (removes top watermark, any top-left PiP, overhead captions, and bottom subtitles; `strict_zero_face`), uniform temporal compression to `24–26 s`, `10 fps`, silent CBR `450 kbps` `libx264` (`yuv420p`, `-an -map_metadata -1 -fflags +bitexact -movflags +faststart`), `start_time = 0.000000`.
- Candidate cross-sections (`bar_A.png`–`bar_R.png`): tight interior face crop (excluding ruler ticks, cut wires, seams, and hands), rotated upright (`z = H` at top edge), resized to `320x320` 8-bit grayscale (`L`), iteratively standardized to global `mean ≈ 128.0`, `std ≈ 44.0`, stripped of metadata.

## Audit

Run `python authoring/shortcut_audit.py` to reproduce all 28 metadata/classical-CV/kymograph Hungarian `10×18` baselines.
