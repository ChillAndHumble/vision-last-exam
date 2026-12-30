#!/usr/bin/env python3
"""Anti-shortcut audit for sport-curling-shotrock-001.

Evaluates 9 non-semantic baselines strictly on environment/assets/shot_01..12.mp4
against tests/gt.json using leave-one-out CV and optimal threshold sweeps.
Every baseline must score reward = 0 (strictly < 12/12).
"""
from __future__ import annotations

import json
from pathlib import Path
import cv2
import numpy as np

TASK_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = TASK_ROOT / "environment" / "assets"
GT_PATH = TASK_ROOT / "tests" / "gt.json"

# Exact metadata from authoring manifest (strictly for checking the two exact structural priors)
# Verified: 3A (R->red), 3B (R->yellow), 3C (Y->yellow), 3D (Y->red)
SHOOTER_BY_CLIP = {
    "shot_01": "red",
    "shot_02": "red",
    "shot_03": "yellow",
    "shot_04": "red",
    "shot_05": "yellow",
    "shot_06": "yellow",
    "shot_07": "red",
    "shot_08": "yellow",
    "shot_09": "yellow",
    "shot_10": "red",
    "shot_11": "yellow",
    "shot_12": "red",
}


def load_frames(path: Path) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(path))
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cap.release()
    return frames


def best_1d_sweep(vals: np.ndarray, y: np.ndarray) -> tuple[int, str]:
    n = len(y)
    order = np.argsort(vals)
    best = 0
    best_dir = ""
    for k in range(n + 1):
        pred = np.zeros(n, dtype=int)
        pred[order[k:]] = 1
        a = int((pred == y).sum())
        if a > best:
            best = a
            best_dir = ">="
        if n - a > best:
            best = n - a
            best_dir = "<"
    return best, best_dir


def loo_1d(vals: np.ndarray, y: np.ndarray) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        tr = np.delete(vals, i)
        ty = np.delete(y, i)
        mids = sorted(set(tr.tolist()))
        cands = [mids[0] - 1.0] + [(mids[j] + mids[j + 1]) / 2.0 for j in range(len(mids) - 1)] + [mids[-1] + 1.0]
        best_acc, best_thr, best_s = -1, 0.0, 1
        for thr in cands:
            for s in (1, -1):
                p = ((tr >= thr).astype(int) if s == 1 else (tr < thr).astype(int))
                a = int((p == ty).sum())
                if a > best_acc:
                    best_acc, best_thr, best_s = a, thr, s
        pi = int(vals[i] >= best_thr) if best_s == 1 else int(vals[i] < best_thr)
        if pi == y[i]:
            correct += 1
    return correct


def loo_knn(X: np.ndarray, y: np.ndarray, k: int = 1) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        m = np.ones(n, dtype=bool)
        m[i] = False
        Xtr, ytr = X[m], y[m]
        mu = Xtr.mean(axis=0, keepdims=True)
        sd = Xtr.std(axis=0, keepdims=True)
        sd[sd < 1e-8] = 1.0
        dists = np.linalg.norm((Xtr - mu) / sd - (X[i : i + 1] - mu) / sd, axis=1)
        nn = np.argsort(dists)[:k]
        pred = 1 if ytr[nn].sum() > k / 2 else 0
        if pred == y[i]:
            correct += 1
    return correct


def loo_logreg(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        m = np.ones(n, dtype=bool)
        m[i] = False
        Xtr, ytr = X[m], y[m].astype(float)
        mu = Xtr.mean(axis=0, keepdims=True)
        sd = Xtr.std(axis=0, keepdims=True)
        sd[sd < 1e-8] = 1.0
        Ztr = (Xtr - mu) / sd
        zi = (X[i] - mu[0]) / sd[0]
        w = np.zeros(Ztr.shape[1])
        b = 0.0
        for _ in range(300):
            p = 1.0 / (1.0 + np.exp(-np.clip(Ztr @ w + b, -30, 30)))
            d = p - ytr
            w -= 0.1 * ((Ztr.T @ d) / len(ytr) + lam * w / len(ytr))
            b -= 0.1 * d.mean()
        if (1 if float(zi @ w + b) >= 0.0 else 0) == y[i]:
            correct += 1
    return correct


def extract_features(path: Path) -> dict:
    frames = load_frames(path)
    arr = np.stack(frames, axis=0).astype(np.float32)
    f0, f_last = frames[0], frames[-1]

    # 1. File size
    fsize = float(path.stat().st_size)

    # 2. Global & upper-half RGB/HSV color stats
    g_rgb = arr.mean(axis=(0, 1, 2))
    g_std = arr.std(axis=(0, 1, 2))
    up = arr[:, :256, :]
    u_rgb = up.mean(axis=(0, 1, 2))
    hsv_last = cv2.cvtColor(f_last, cv2.COLOR_BGR2HSV).astype(np.float32)
    g_hsv = hsv_last.mean(axis=(0, 1))

    # 3 & 4. Camera pan (phase correlation shift of blue house ring / ice) & overall motion energy
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames]
    diffs = [np.abs(grays[k] - grays[k - 1]) for k in range(1, len(grays))]
    motion_energy = float(np.mean(diffs))
    motion_late = float(np.mean(diffs[-10:]))
    # Phase correlation shift over final 15 frames (camera pan speed proxy)
    dys = []
    for k in range(max(1, len(grays) - 15), len(grays)):
        (dx, dy), _ = cv2.phaseCorrelate(grays[k - 1], grays[k])
        dys.append(dy)
    pan_speed = float(np.mean(dys))

    # 5. Moving foreground speed over final 0.6 s (15 frames) using optical flow magnitude in upper/mid sheet
    flow_mags = []
    for k in range(max(1, len(grays) - 15), len(grays), 2):
        fl = cv2.calcOpticalFlowFarneback(grays[k - 1], grays[k], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(fl[:, :, 0] ** 2 + fl[:, :, 1] ** 2)
        flow_mags.append(float(np.percentile(mag, 97)))
    stone_speed_proxy = float(np.mean(flow_mags))

    # 6. Final-frame yellow/dark foreground centroid (approximate moving stone / sweeper position)
    hsv = cv2.cvtColor(f_last, cv2.COLOR_BGR2HSV)
    yel = (hsv[:, :, 0] >= 18) & (hsv[:, :, 0] <= 36) & (hsv[:, :, 1] > 110) & (hsv[:, :, 2] > 120)
    dark = (hsv[:, :, 2] < 85) & (hsv[:, :, 1] < 90)
    ys, xs = np.where(yel | dark)
    pos_x = float(xs.mean()) if len(xs) else 256.0
    pos_y = float(ys.mean()) if len(ys) else 256.0

    # 7. House red vs yellow pixel ratio inside lower/central sheet (non-ring yellow vs red saturation)
    red_px = float((((hsv[:, :, 0] <= 8) | (hsv[:, :, 0] >= 172)) & (hsv[:, :, 1] > 130) & (hsv[:, :, 2] > 100)).mean())
    yel_px = float(yel.mean())
    color_ratio = (red_px - yel_px) / (red_px + yel_px + 1e-6)

    comb = np.concatenate([
        g_rgb, g_std, u_rgb, g_hsv,
        np.array([fsize, motion_energy, motion_late, pan_speed, stone_speed_proxy, pos_x, pos_y, red_px, yel_px, color_ratio]),
    ])
    return {
        "file_size": fsize,
        "global_hsv": np.concatenate([g_rgb, g_std, u_rgb, g_hsv]),
        "stone_speed": stone_speed_proxy,
        "pan_and_energy": np.array([motion_energy, motion_late, pan_speed]),
        "stone_pos": np.array([pos_x, pos_y]),
        "color_ratio": color_ratio,
        "red_px": red_px,
        "yel_px": yel_px,
        "combined": comb,
    }


def main() -> None:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))["predictions"]
    cids = sorted(gt.keys())
    y = np.array([1 if gt[c] == "red" else 0 for c in cids], dtype=int)
    n = len(cids)
    feats = [extract_features(ASSETS_DIR / f"{c}.mp4") for c in cids]

    print(f"Loaded {n} clips ({int(y.sum())} red, {n - int(y.sum())} yellow)")
    print("\n=== 9 Anti-Shortcut Baselines (HARD GATE: all reward=0) ===")

    results = []

    def report(name: str, acc: int, extra: str = ""):
        rew = 1 if acc == n else 0
        results.append((name, acc, n, rew))
        print(f"  [{'FAIL' if rew else 'PASS'}] {name:40s}: {acc:2d}/{n} ({100*acc/n:5.1f}%)  reward={rew}  {extra}")

    # 1. Always predict shooter color
    p_sh = np.array([1 if SHOOTER_BY_CLIP[c] == "red" else 0 for c in cids])
    report("1. always_predict_shooter_color", int((p_sh == y).sum()))

    # 2. Always predict pre-shot leader (opponent of shooter)
    p_pl = 1 - p_sh
    report("2. always_predict_pre_shot_leader", int((p_pl == y).sum()))

    # 3. File size
    fs = np.array([f["file_size"] for f in feats])
    ins, d = best_1d_sweep(fs, y)
    report("3. file_size_bytes (LOO)", loo_1d(fs, y), f"in-sample={ins}/{n} ({d})")

    # 4. Global & upper HSV color
    X_c = np.stack([f["global_hsv"] for f in feats])
    report("4. global_and_upper_hsv (1-NN)", loo_knn(X_c, y, 1), f"logreg={loo_logreg(X_c, y)}/{n}")

    # 5. Incoming stone speed proxy
    sp = np.array([f["stone_speed"] for f in feats])
    ins_s, d_s = best_1d_sweep(sp, y)
    report("5. incoming_stone_speed (LOO)", loo_1d(sp, y), f"in-sample={ins_s}/{n} ({d_s})")

    # 6. Camera pan & motion energy
    X_m = np.stack([f["pan_and_energy"] for f in feats])
    report("6. camera_pan_and_energy (1-NN)", loo_knn(X_m, y, 1), f"logreg={loo_logreg(X_m, y)}/{n}")

    # 7. Final-frame stone position
    X_p = np.stack([f["stone_pos"] for f in feats])
    report("7. final_frame_stone_pos (1-NN)", loo_knn(X_p, y, 1), f"logreg={loo_logreg(X_p, y)}/{n}")

    # 8. House red-vs-yellow pixel ratio
    cr = np.array([f["color_ratio"] for f in feats])
    ins_cr, d_cr = best_1d_sweep(cr, y)
    report("8. house_color_pixel_ratio (LOO)", loo_1d(cr, y), f"in-sample={ins_cr}/{n} ({d_cr})")

    # 9. Combined features
    X_all = np.stack([f["combined"] for f in feats])
    report("9a. combined_features (1-NN)", loo_knn(X_all, y, 1))
    report("9b. combined_features (3-NN)", loo_knn(X_all, y, 3))
    report("9c. combined_features (L2 logreg)", loo_logreg(X_all, y))

    max_acc = max(r[1] for r in results)
    any_pass = any(r[3] == 1 for r in results)
    print(f"\nSummary: max accuracy = {max_acc}/{n} ({100*max_acc/n:.1f}%), any reward=1? {any_pass}")
    if any_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
