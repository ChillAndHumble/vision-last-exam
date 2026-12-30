# `trans-steering-track-001` — Authoring & Verification Notes

## Overview

Match **6 strictly masked grayscale F1 cockpit steering-wheel + engine-audio clips** (`cockpit_01.mp4`..`cockpit_06.mp4`, exact `40.00 s` each) to **6 unlabeled, scale-normalized 2D overhead circuit maps** (`circuit_A.png`..`circuit_F.png`).

- **Domain / Capability / Modality:** `D06 Transportation & Aerospace` · `III. Super-Decoding` · `audio_visual` (`face_policy = "strict_zero_face"`)
- **Random-guess probability:** `1 / 6! = 0.139%` (`< 5%`)
- **Total asset size:** `7.31 MiB` (`<= 30 MiB`, committed directly in Git)

## Source Provenance

- **Onboard videos (`Bilibili-Academic-Research`):** Six 1080p @ `30 fps` commentary-free 2023 Max Verstappen (Red Bull RB19) pole-lap onboards (`BV1fT411Y7Xp`, `BV1TG411y7ar`, `BV1dP411z78G`, `BV1Mz4y1n7Kt`, `BV1Uh41137Bv`, `BV1UB4y1f7bs`). All 6 audio tracks were aurally audited to confirm pure Honda RBPT V6 engine sound with zero commentary or radio speech.
- **Circuit maps (MIT License, see `NOTICE`):** Rendered from `bacinger/f1-circuits` GPS GeoJSON centerlines (`br-1940`, `au-1953`, `be-1925`, `bh-2002`, `at-1969`, `qa-2004`) at exact uniform physical scale (`2500 m × 2500 m` canvas @ `900×900 px`, `500 m` scale bar, red directional chevrons, zero text labels/names/turn numbers, PNG metadata stripped).
- **Masking & de-identification:** Uniform elliptical cockpit aperture (`360×220`, grayscale `format=gray` with exposure normalization `eq=contrast=1.20:brightness=0.05`, metadata stripped via `-map_metadata -1 -fflags +bitexact`) blacks out 100% of outside track, curbs, sky, barriers, nose livery, day/night tint, telemetry HUD, watermarks, helmet top, and static cockpit rim stickers (`authoring/clip_preview.jpg`, `authoring/gt_proof.jpg`). Equal `40.00 s` (`1200` frames) eliminates lap-duration shortcuts.
- **Transparent glove-sponsor note:** All 6 clips are authentic 2023 RB19 race-weekend captures; the European-leg gloves (`Spa`, `Austria`) display `Esso` while the flyaway-leg gloves (`Bahrain`, `Interlagos`, `Albert Park`, `Lusail`) display `Mobil`. Even for an expert who mapped sponsor livery to race region, the residual random-guess chance is `1 / (2! × 4!) = 1/48 = 2.08%` (`< 5%`).

## Selected 40.00 s Sectors (`authoring/clip_manifest.json`)

Shuffled with fixed seed `20261230` into a strict derangement (`0/6` alphabetical matches):

| Video | Circuit | Real Circuit | Source BV | Sector Window |
| :--- | :--- | :--- | :--- | :--- |
| `cockpit_01.mp4` | `circuit_E.png` | Bahrain (`bh-2002`) | `BV1fT411Y7Xp` | `20.0–60.0 s` |
| `cockpit_02.mp4` | `circuit_D.png` | Interlagos (`br-1940`) | `BV1TG411y7ar` | `14.0–54.0 s` |
| `cockpit_03.mp4` | `circuit_F.png` | Spa-Francorchamps (`be-1925`) | `BV1dP411z78G` | `24.0–64.0 s` |
| `cockpit_04.mp4` | `circuit_B.png` | Red Bull Ring (`at-1969`) | `BV1Mz4y1n7Kt` | `14.0–54.0 s` |
| `cockpit_05.mp4` | `circuit_C.png` | Albert Park (`au-1953`) | `BV1Uh41137Bv` | `14.0–54.0 s` |
| `cockpit_06.mp4` | `circuit_A.png` | Lusail (`qa-2004`) | `BV1UB4y1f7bs` | `16.0–56.0 s` |

## Anti-Shortcut Audit (`authoring/shortcut_audit.py`)

- **MP4 byte sizes:** `1,115,963`–`1,443,266` B (`1.29×` ratio)
- **PNG byte sizes:** `22,295`–`41,204` B (`1.85×` ratio)
- **Audio RMS band:** `0.1011`–`0.2553` (`2.52×` ratio)
- **Visual motion band:** `3.124`–`4.157` (`1.33×` ratio)
- **All 11 naive baselines score `reward = 0` (`0/6`–`3/6`):**
  - `file_size_mp4_vs_png`: **`1/6`**
  - `file_size_vs_track_perimeter`: **`1/6`**
  - `motion_energy_vs_perimeter (+) / (-)`: **`3/6` / `0/6`**
  - `audio_rms_vs_perimeter (+) / (-)`: **`1/6` / `0/6`**
  - `audio_throttle_vs_perimeter (+) / (-)`: **`0/6` / `1/6`**
  - `audio_centroid_vs_perimeter (+) / (-)`: **`1/6` / `1/6`**
  - `alphabetical_identity`: **`0/6`**
