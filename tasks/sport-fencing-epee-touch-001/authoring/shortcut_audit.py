"""Offline anti-shortcut audit for sport-fencing-epee-touch-001.

Tests non-target baselines that must NOT solve the task (reward = 0):
  1. Blind text/label-order periodicity & constant-class baseline.
  2. File-size / container / duration metadata baseline.
  3. Audio-only tabular baseline (RMS, peak, spectral centroid, band energies,
     high-frequency ratio, peak time) with leave-one-out 1-NN and centroid classifiers.
  4. Naive classical CV motion-energy baseline (left vs right frame-difference energy
     around the final 10 frames).
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import wave
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

TASK_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = TASK_DIR / "environment" / "assets"
GT_PATH = TASK_DIR / "tests" / "gt.json"
LABELS = ["left_only", "right_only", "double_touch"]


def get_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def loo_nearest_centroid(X: np.ndarray, y: np.ndarray) -> float:
    correct = 0
    n = len(y)
    for i in range(n):
        mask = np.arange(n) != i
        Xt, yt = X[mask], y[mask]
        mu = Xt.mean(axis=0)
        sd = Xt.std(axis=0) + 1e-8
        Zt = (Xt - mu) / sd
        zq = (X[i] - mu) / sd
        best_c, best_d = None, 1e18
        for c in set(yt):
            centroid = Zt[yt == c].mean(axis=0)
            d = float(np.sum((zq - centroid) ** 2))
            if d < best_d:
                best_d, best_c = d, c
        if best_c == y[i]:
            correct += 1
    return correct / n


def loo_1nn(X: np.ndarray, y: np.ndarray) -> float:
    correct = 0
    n = len(y)
    for i in range(n):
        mask = np.arange(n) != i
        Xt, yt = X[mask], y[mask]
        mu = Xt.mean(axis=0)
        sd = Xt.std(axis=0) + 1e-8
        Zt = (Xt - mu) / sd
        zq = (X[i] - mu) / sd
        dists = np.sum((Zt - zq) ** 2, axis=1)
        if yt[int(np.argmin(dists))] == y[i]:
            correct += 1
    return correct / n


def main() -> None:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))["predictions"]
    keys = sorted(gt.keys())
    y = np.array([LABELS.index(gt[k]) for k in keys])
    ff = get_ffmpeg()

    # 1. Constant-class / majority baseline
    maj_acc = Counter(y).most_common(1)[0][1] / len(y)
    print(f"[1] Majority-class blind baseline: {maj_acc*len(y):.0f}/{len(y)} ({maj_acc*100:.1f}%) reward={int(maj_acc==1.0)}")

    # 2. Metadata / file-size baseline
    sizes = np.array([[(ASSETS_DIR / f"{k}.mp4").stat().st_size] for k in keys], dtype=np.float64)
    print(f"[2] File-size stats: min={int(sizes.min())}, max={int(sizes.max())}, mean={int(sizes.mean())}")
    sz_nc = loo_nearest_centroid(sizes, y)
    sz_nn = loo_1nn(sizes, y)
    print(f"    LOO centroid={sz_nc*100:.1f}%, LOO 1-NN={sz_nn*100:.1f}%, reward={int(max(sz_nc, sz_nn)==1.0)}")

    # 3. Audio-only tabular baseline
    aud_feats = []
    with tempfile.TemporaryDirectory() as td:
        for k in keys:
            wav_p = Path(td) / f"{k}.wav"
            subprocess.run(
                [ff, "-y", "-i", str(ASSETS_DIR / f"{k}.mp4"), "-vn", "-ar", "48000", "-ac", "1", str(wav_p)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            with wave.open(str(wav_p), "rb") as wf:
                sr = wf.getframerate()
                x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
            tail = x[int(1.6 * sr):]
            spec = np.abs(np.fft.rfft(tail))
            freqs = np.fft.rfftfreq(len(tail), 1.0 / sr)
            tot = spec.sum() + 1e-12
            centroid = float((freqs * spec).sum() / tot)
            b_lo = float(spec[(freqs >= 100) & (freqs < 1000)].sum() / tot)
            b_mid = float(spec[(freqs >= 1000) & (freqs < 4000)].sum() / tot)
            b_hi = float(spec[(freqs >= 4000) & (freqs < 12000)].sum() / tot)
            rms = float(np.sqrt(np.mean(x ** 2)))
            rms_tail = float(np.sqrt(np.mean(tail ** 2)))
            pk = float(np.max(np.abs(tail)))
            pk_t = float(np.argmax(np.abs(tail)) / sr)
            aud_feats.append([rms, rms_tail, pk, pk_t, centroid, b_lo, b_mid, b_hi])
    Xa = np.array(aud_feats)
    a_nc = loo_nearest_centroid(Xa, y)
    a_nn = loo_1nn(Xa, y)
    print(f"[3] Audio-only LOO centroid={a_nc*100:.1f}%, LOO 1-NN={a_nn*100:.1f}%, reward={int(max(a_nc, a_nn)==1.0)}")

    # 4. Classical CV motion-energy (left vs right half) in final 10 frames
    cv_feats = []
    for k in keys:
        cap = cv2.VideoCapture(str(ASSETS_DIR / f"{k}.mp4"))
        frames = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32))
        cap.release()
        diffs = [np.abs(frames[i] - frames[i - 1]) for i in range(max(1, len(frames) - 10), len(frames))]
        mean_d = np.mean(diffs, axis=0)
        w = mean_d.shape[1]
        le = float(mean_d[:, :w // 2].mean())
        re = float(mean_d[:, w // 2:].mean())
        cv_feats.append([le, re, le - re, le / (re + 1e-6)])
    Xc = np.array(cv_feats)
    c_nc = loo_nearest_centroid(Xc, y)
    c_nn = loo_1nn(Xc, y)
    print(f"[4] Motion-energy LOO centroid={c_nc*100:.1f}%, LOO 1-NN={c_nn*100:.1f}%, reward={int(max(c_nc, c_nn)==1.0)}")

    # 5. Random-guess probability check
    print(f"[5] Uniform random-guess pass probability: 1 / 3^{len(y)} = {1.0 / (3**len(y)):.6%}")


if __name__ == "__main__":
    main()
