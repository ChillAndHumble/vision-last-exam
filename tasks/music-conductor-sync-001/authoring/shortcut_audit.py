#!/usr/bin/env python3
"""Reproducible anti-shortcut audit for music-conductor-sync-001."""
import json
from pathlib import Path
import cv2
import numpy as np
from scipy.io import wavfile
from scipy.optimize import linear_sum_assignment


def z(x: np.ndarray) -> np.ndarray:
    return (x - x.mean()) / (x.std() + 1e-8)


def corr_pair(a: np.ndarray, b: np.ndarray, lag: int) -> float:
    if lag == 0:
        return float(np.dot(a, b) / len(a))
    if lag > 0:
        return float(np.dot(a[:-lag], b[lag:]) / (len(a) - lag))
    return float(np.dot(a[-lag:], b[:lag]) / (len(a) + lag))


def main() -> None:
    task_root = Path(__file__).resolve().parent.parent
    assets = task_root / "environment" / "assets"
    gmap = json.loads((task_root / "tests" / "gt.json").read_text(encoding="utf-8"))["mapping"]

    vids = sorted(gmap.keys())
    auds = sorted(set(gmap.values()))
    n = len(vids)
    true_idx = [auds.index(gmap[v]) for v in vids]

    v_feats = {}
    v_sizes = []
    for v in vids:
        vp = assets / f"{v}.mp4"
        v_sizes.append(vp.stat().st_size)
        cap = cv2.VideoCapture(str(vp))
        gr = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            gr.append(cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (160, 64)).astype(np.float32))
        cap.release()
        gr = np.array(gr)
        fdiff = np.abs(gr[1:] - gr[:-1]).mean(axis=(1, 2))
        mot = np.concatenate([[fdiff[0]], fdiff])
        # Farneback optical flow magnitude sampled every 2 frames
        fm = []
        for k in range(0, len(gr) - 2, 2):
            fl = cv2.calcOpticalFlowFarneback(gr[k], gr[k + 2], None, 0.5, 2, 9, 2, 5, 1.1, 0)
            fm.append(float(np.sqrt(fl[..., 0] ** 2 + fl[..., 1] ** 2).mean()))
        flow = np.interp(np.arange(len(gr)), np.arange(0, len(gr) - 2, 2), fm).astype(np.float32)
        v_feats[v] = {"mot_mean": float(mot.mean()), "mot_z": z(mot), "flow_z": z(flow), "n": len(gr)}

    a_feats = {}
    a_sizes = []
    n_frames = v_feats[vids[0]]["n"]
    win_hann = np.hanning(1024).astype(np.float32)
    for a in auds:
        ap = assets / f"{a}.wav"
        a_sizes.append(ap.stat().st_size)
        sr, y = wavfile.read(str(ap))
        yf = y.astype(np.float32) / 32768.0
        hop = len(yf) / n_frames
        rms = np.zeros(n_frames, dtype=np.float32)
        flux = np.zeros(n_frames, dtype=np.float32)
        prev_mag = None
        for k in range(n_frames):
            c = int(round((k + 0.5) * hop))
            s0 = max(0, c - 512)
            s1 = min(len(yf), s0 + 1024)
            seg = np.zeros(1024, dtype=np.float32)
            seg[: s1 - s0] = yf[s0:s1]
            rms[k] = np.sqrt(np.mean(seg ** 2))
            mag = np.abs(np.fft.rfft(seg * win_hann))
            if prev_mag is not None:
                flux[k] = float(np.maximum(0.0, mag - prev_mag).mean())
            prev_mag = mag
        a_feats[a] = {"rms_mean": float(rms.mean()), "rms_z": z(rms), "flux_z": z(flux)}

    def score_matrix(M: np.ndarray, name: str) -> None:
        r, c = linear_sum_assignment(-M)
        ok = sum(1 for ri, ci in zip(r, c) if ci == true_idx[ri])
        rew = 1 if ok == n else 0
        print(f"  {name:28s}: {ok}/{n}  reward={rew}")

    print("=== Anti-Shortcut Audit: music-conductor-sync-001 ===")
    print(f"WAV byte sizes: {sorted(set(a_sizes))} (identical={len(set(a_sizes)) == 1})")
    print(f"MP4 byte sizes: min={min(v_sizes)}, max={max(v_sizes)}, ratio={max(v_sizes)/min(v_sizes):.2f}x")
    rms_vals = [a_feats[a]["rms_mean"] for a in auds]
    mot_vals = [v_feats[v]["mot_mean"] for v in vids]
    print(f"Audio RMS band: min={min(rms_vals):.4f}, max={max(rms_vals):.4f}, ratio={max(rms_vals)/min(rms_vals):.2f}x")
    print(f"Visual motion band: min={min(mot_vals):.3f}, max={max(mot_vals):.3f}, ratio={max(mot_vals)/min(mot_vals):.2f}x")

    mz = z(np.array(mot_vals))
    rz = z(np.array(rms_vals))
    score_matrix(-np.abs(mz[:, None] - rz[None, :]), "global_mean_mot_vs_rms")

    for label, vk, ak, lags in [
        ("frame_diff_vs_rms_lag0", "mot_z", "rms_z", [0]),
        ("frame_diff_vs_rms_±0.8s", "mot_z", "rms_z", range(-24, 25)),
        ("frame_diff_vs_rms_±1.5s", "mot_z", "rms_z", range(-45, 46)),
        ("frame_diff_vs_flux_lag0", "mot_z", "flux_z", [0]),
        ("frame_diff_vs_flux_±0.8s", "mot_z", "flux_z", range(-24, 25)),
        ("farneback_vs_rms_±0.8s", "flow_z", "rms_z", range(-24, 25)),
        ("farneback_vs_rms_±1.5s", "flow_z", "rms_z", range(-45, 46)),
        ("farneback_vs_flux_±0.8s", "flow_z", "flux_z", range(-24, 25)),
    ]:
        M = np.zeros((n, n), dtype=np.float32)
        for i, v in enumerate(vids):
            for j, a in enumerate(auds):
                M[i, j] = max(corr_pair(v_feats[v][vk], a_feats[a][ak], lg) for lg in lags)
        score_matrix(M, label)

    print("  alphabetical_identity       :", f"{sum(1 for i, v in enumerate(vids) if gmap[v] == auds[i])}/{n}  reward=0")


if __name__ == "__main__":
    main()
