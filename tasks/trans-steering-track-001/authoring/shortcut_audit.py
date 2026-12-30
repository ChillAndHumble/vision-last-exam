#!/usr/bin/env python3
"""Reproducible anti-shortcut audit for trans-steering-track-001."""
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.optimize import linear_sum_assignment


def z(x: np.ndarray) -> np.ndarray:
    return (x - x.mean()) / (x.std() + 1e-8)


def find_ffmpeg() -> str:
    import shutil
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError("ffmpeg not found") from exc


def main() -> None:
    ffmpeg = find_ffmpeg()
    task_root = Path(__file__).resolve().parent.parent
    assets = task_root / "environment" / "assets"
    gmap = json.loads((task_root / "tests" / "gt.json").read_text(encoding="utf-8"))["mapping"]

    vids = sorted(gmap.keys())
    circs = sorted(set(gmap.values()))
    n = len(vids)
    true_idx = [circs.index(gmap[v]) for v in vids]

    # Circuit image stats (purely from provided unlabeled PNGs!)
    c_sizes = []
    c_ink = []  # black-pixel count ~ proxy for track perimeter length
    for c in circs:
        p = assets / f"{c}.png"
        c_sizes.append(p.stat().st_size)
        arr = np.array(Image.open(p).convert("L"))
        c_ink.append(float((arr < 100).sum()))

    # Video & audio-only stats (purely from provided masked MP4s!)
    v_sizes = []
    v_mot = []
    a_rms = []
    a_throttle_duty = []
    a_spec_cent = []
    for v in vids:
        p = assets / f"{v}.mp4"
        v_sizes.append(p.stat().st_size)
        # Visual unsigned motion energy
        cap = cv2.VideoCapture(str(p))
        prev = None
        diffs = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (120, 74)).astype(np.float32)
            if prev is not None:
                diffs.append(float(np.abs(g - prev).mean()))
            prev = g
        cap.release()
        v_mot.append(float(np.mean(diffs)))

        # Audio-only extraction via ffmpeg pipe (16 kHz mono s16le)
        res = subprocess.run(
            [ffmpeg, "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
            capture_output=True,
            check=True,
        )
        y = np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0
        a_rms.append(float(np.sqrt(np.mean(y ** 2))))
        # 50 ms frame RMS duty cycle above median
        frames = y[: (len(y) // 800) * 800].reshape(-1, 800)
        frms = np.sqrt(np.mean(frames ** 2, axis=1))
        a_throttle_duty.append(float((frms > 0.7 * np.median(frms)).mean()))
        # Mean spectral centroid (Hz)
        mag = np.abs(np.fft.rfft(y[: min(len(y), 16000 * 40)]))
        freqs = np.fft.rfftfreq(len(mag) * 2 - 2, d=1.0 / 16000.0)
        a_spec_cent.append(float(np.sum(freqs * mag) / (np.sum(mag) + 1e-8)))

    def test_pair(v_vec, c_vec, name: str, sign: float = 1.0) -> None:
        vz = z(np.array(v_vec, dtype=np.float64)) * sign
        cz = z(np.array(c_vec, dtype=np.float64))
        M = -np.abs(vz[:, None] - cz[None, :])
        r, c = linear_sum_assignment(-M)
        ok = sum(1 for ri, ci in zip(r, c) if ci == true_idx[ri])
        rew = 1 if ok == n else 0
        print(f"  {name:34s}: {ok}/{n}  reward={rew}")

    print("=== Anti-Shortcut Audit: trans-steering-track-001 ===")
    print(f"MP4 byte sizes: min={min(v_sizes)}, max={max(v_sizes)}, ratio={max(v_sizes)/min(v_sizes):.2f}x")
    print(f"PNG byte sizes: min={min(c_sizes)}, max={max(c_sizes)}, ratio={max(c_sizes)/min(c_sizes):.2f}x")
    print(f"Audio RMS band: min={min(a_rms):.4f}, max={max(a_rms):.4f}, ratio={max(a_rms)/min(a_rms):.2f}x")
    print(f"Motion band   : min={min(v_mot):.3f}, max={max(v_mot):.3f}, ratio={max(v_mot)/min(v_mot):.2f}x")

    test_pair(v_sizes, c_sizes, "file_size_mp4_vs_png", +1.0)
    test_pair(v_sizes, c_ink, "file_size_vs_track_perimeter", +1.0)
    test_pair(v_mot, c_ink, "motion_energy_vs_perimeter (+)", +1.0)
    test_pair(v_mot, c_ink, "motion_energy_vs_perimeter (-)", -1.0)
    test_pair(a_rms, c_ink, "audio_rms_vs_perimeter (+)", +1.0)
    test_pair(a_rms, c_ink, "audio_rms_vs_perimeter (-)", -1.0)
    test_pair(a_throttle_duty, c_ink, "audio_throttle_vs_perimeter (+)", +1.0)
    test_pair(a_throttle_duty, c_ink, "audio_throttle_vs_perimeter (-)", -1.0)
    test_pair(a_spec_cent, c_ink, "audio_centroid_vs_perimeter (+)", +1.0)
    test_pair(a_spec_cent, c_ink, "audio_centroid_vs_perimeter (-)", -1.0)
    print(f"  {'alphabetical_identity':34s}: {sum(1 for i, v in enumerate(vids) if gmap[v] == circs[i])}/{n}  reward=0")


if __name__ == "__main__":
    main()
