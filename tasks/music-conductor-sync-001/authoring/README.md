# `music-conductor-sync-001` — Authoring & Verification Notes

## Overview

Match **6 silent 10.00 s conductor-only symphony video clips** (`video_01.mp4`..`video_06.mp4`) to their **6 shuffled native orchestral audio excerpts** (`audio_A.wav`..`audio_F.wav`).

- **Domain / Capability / Modality:** `D09 Music & Acoustics` · `I. Micro-Perception` · `audio_visual` (`face_policy = "public_video_exception"`)
- **Random-guess probability:** `1 / 6! = 0.139%` (`< 5%`)
- **Total asset size:** `8.94 MiB` (`<= 30 MiB`, committed directly in Git)

## Source Provenance

- **Platform / ID:** Bilibili `BV1Zh411X7cQ` (`Beethoven.Symphony.No.5.Abbado.Berlin.PO.BONUS.Conductor.Camera.2001.BluRay.720p`, `Bilibili-Academic-Research`)
- **Native stream:** `1280x720` HEVC @ `29.97 fps`, `48 kHz` stereo AAC (`327 kb/s`), `39:43.51`
- **Why single-concert / uniform crop:** Every excerpt comes from the exact same live performance, same conductor (Claudio Abbado), same tuxedo, same dark concert-hall background, and same camera framing. Temporal max-projection across all 300 frames per candidate revealed occasional foreground violin bows near the bottom edges; a uniform top crop `crop=1280:500:0:0` scaled to `896x350` @ `30 fps` (`300` exact frames, `0` audio streams, metadata stripped via `-map_metadata -1 -fflags +bitexact`) eliminates **100%** of musicians, bows, music stands, subtitles, and watermarks (`authoring/clip_preview.jpg`).
- **Audio:** Exact `10.000 s` mono `44.1 kHz` 16-bit PCM WAV (`882,044` bytes identical across all 6 files, metadata stripped).
- **Real-time AV sync verification:** Verified frame-by-frame against a sharp post-pause *tutti* onset (`t = 92.22 s`), where Abbado executes the preparatory upbeat at `-0.20..-0.10 s`, drives the downward *ictus* at `0.00..+0.20 s`, and the Berlin Philharmonic erupts from `RMS = 0.036` to `0.081` at `+0.30..+0.40 s` — the textbook orchestral acoustic/ensemble response lag behind the baton.

## Selected Excerpts (`authoring/clip_manifest.json`)

Shuffled with fixed seed `20261230` into a strict derangement (`0/6` alphabetical identity matches):

| Video | Audio | Source Timestamp | Excerpt |
| :--- | :--- | :--- | :--- |
| `video_01.mp4` | `audio_E.wav` | `08:42.8–08:52.8` | Mvt II excerpt A |
| `video_02.mp4` | `audio_D.wav` | `02:45.8–02:55.8` | Mvt I excerpt A |
| `video_03.mp4` | `audio_F.wav` | `05:41.8–05:51.8` | Mvt I excerpt C |
| `video_04.mp4` | `audio_B.wav` | `17:37.2–17:47.2` | Mvt II excerpt B |
| `video_05.mp4` | `audio_C.wav` | `03:03.8–03:13.8` | Mvt I excerpt B |
| `video_06.mp4` | `audio_A.wav` | `35:31.3–35:41.3` | Mvt IV excerpt A |

*(Visual motion vs. audio RMS & spectrogram proof: `authoring/gt_proof.jpg`.)*

## Anti-Shortcut Audit (`authoring/shortcut_audit.py`)

Differentiates sharply from `v0.1` percussive impact sync tasks (`art-av-tapdance-sync-001`, `bio-av-horse-gait-sync-001`, `ind-av-lathe-sync-001`):

- **WAV byte sizes:** `[882044]` (identical)
- **MP4 byte sizes:** `591,096`–`752,106` B (`1.27×` ratio)
- **Audio RMS band:** `0.0211`–`0.0376` (`1.78×` ratio)
- **Visual motion band:** `2.713`–`3.760` (`1.39×` ratio)
- `global_mean_mot_vs_rms`: **`0/6`** (`reward = 0`)
- `frame_diff_vs_rms_lag0`: **`0/6`** (`reward = 0`)
- `frame_diff_vs_rms_±0.8s`: **`1/6`** (`reward = 0`)
- `frame_diff_vs_rms_±1.5s`: **`1/6`** (`reward = 0`)
- `frame_diff_vs_flux_lag0`: **`0/6`** (`reward = 0`)
- `frame_diff_vs_flux_±0.8s`: **`1/6`** (`reward = 0`)
- `farneback_vs_rms_±0.8s`: **`1/6`** (`reward = 0`)
- `farneback_vs_rms_±1.5s`: **`1/6`** (`reward = 0`)
- `farneback_vs_flux_±0.8s`: **`1/6`** (`reward = 0`)
- `alphabetical_identity`: **`0/6`** (`reward = 0`)
