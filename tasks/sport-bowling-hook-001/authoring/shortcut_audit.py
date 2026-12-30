#!/usr/bin/env python3
"""Anti-shortcut audit for sport-bowling-hook-001.

Runs 8 non-semantic baselines strictly on environment/assets/shot_01..10.mp4
against tests/gt.json using leave-one-out CV and optimal threshold sweeps.
Every baseline must score reward = 0 (strictly < 10/10).
"""
from __future__ import annotations

import json
from pathlib import Path
import cv2
import numpy as np

TASK_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = TASK_ROOT / "environment" / "assets"
GT_PATH = TASK_ROOT / "tests" / "gt.json"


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


def best_1d_threshold_acc(vals: np.ndarray, y: np.ndarray) -> tuple[int, str]:
    n = len(y)
    # In-sample sweep (strict upper bound on any 1D threshold rule)
    order = np.argsort(vals)
    best = 0
    best_dir = ""
    for k in range(n + 1):
        pred_pos = np.zeros(n, dtype=int)
        pred_pos[order[k:]] = 1
        acc_pos = int((pred_pos == y).sum())
        acc_neg = n - acc_pos
        if acc_pos > best:
            best = acc_pos
            best_dir = ">="
        if acc_neg > best:
            best = acc_neg
            best_dir = "<"
    return best, best_dir


def loo_1d_threshold_acc(vals: np.ndarray, y: np.ndarray) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        tr = np.delete(vals, i)
        ty = np.delete(y, i)
        # Find best threshold on training fold
        best_acc = -1
        best_thr = 0.0
        best_sign = 1
        mids = sorted(set(tr.tolist()))
        cands = [mids[0] - 1.0] + [(mids[j] + mids[j + 1]) / 2.0 for j in range(len(mids) - 1)] + [mids[-1] + 1.0]
        for thr in cands:
            for sign in (1, -1):
                p = ((tr >= thr).astype(int) if sign == 1 else (tr < thr).astype(int))
                a = int((p == ty).sum())
                if a > best_acc:
                    best_acc = a
                    best_thr = thr
                    best_sign = sign
        pi = int(vals[i] >= best_thr) if best_sign == 1 else int(vals[i] < best_thr)
        if pi == y[i]:
            correct += 1
    return correct


def zscore(X: np.ndarray) -> np.ndarray:
    mu = X.mean(axis=0, keepdims=True)
    sd = X.std(axis=0, keepdims=True)
    sd[sd < 1e-8] = 1.0
    return (X - mu) / sd


def loo_knn(X: np.ndarray, y: np.ndarray, k: int = 1) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        mask = np.ones(n, dtype=bool)
        mask[i] = False
        Xtr, ytr = X[mask], y[mask]
        mu = Xtr.mean(axis=0, keepdims=True)
        sd = Xtr.std(axis=0, keepdims=True)
        sd[sd < 1e-8] = 1.0
        Ztr = (Xtr - mu) / sd
        zi = (X[i : i + 1] - mu) / sd
        dists = np.linalg.norm(Ztr - zi, axis=1)
        nn = np.argsort(dists)[:k]
        pred = 1 if ytr[nn].sum() > k / 2 else 0
        if pred == y[i]:
            correct += 1
    return correct


def loo_logreg(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> int:
    n = len(y)
    correct = 0
    for i in range(n):
        mask = np.ones(n, dtype=bool)
        mask[i] = False
        Xtr, ytr = X[mask], y[mask].astype(float)
        mu = Xtr.mean(axis=0, keepdims=True)
        sd = Xtr.std(axis=0, keepdims=True)
        sd[sd < 1e-8] = 1.0
        Ztr = (Xtr - mu) / sd
        zi = (X[i] - mu[0]) / sd[0]
        w = np.zeros(Ztr.shape[1])
        b = 0.0
        for _ in range(300):
            logits = np.clip(Ztr @ w + b, -30, 30)
            p = 1.0 / (1.0 + np.exp(-logits))
            diff = p - ytr
            w -= 0.1 * ((Ztr.T @ diff) / len(ytr) + lam * w / len(ytr))
            b -= 0.1 * diff.mean()
        pi = 1 if (float(zi @ w + b) >= 0.0) else 0
        if pi == y[i]:
            correct += 1
    return correct


def track_ball_points(frames: list[np.ndarray]) -> list[tuple[float, float, float]]:
    """Median-background round dark-ball tracker restricted strictly to the tan lane surface."""
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames]
    med = np.median(np.stack(grays, axis=0), axis=0)
    pts = []
    # Restrict strictly to lane wood region: x in [150, 390], y in [120, 420] (excludes bowler body on left)
    for t_idx in range(6, len(grays)):
        diff = med - grays[t_idx]  # dark ball against bright tan wood
        roi = diff[120:420, 150:390]
        mask = (roi > 35.0).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        num, labels, stats, centroids = cv2.connectedComponentsWithStats(mask)
        best = None
        for cid in range(1, num):
            area = int(stats[cid, cv2.CC_STAT_AREA])
            bw = int(stats[cid, cv2.CC_STAT_WIDTH])
            bh = int(stats[cid, cv2.CC_STAT_HEIGHT])
            if bh == 0:
                continue
            aspect = bw / bh
            if 35 <= area <= 1200 and 0.45 <= aspect <= 2.2:
                cx, cy = centroids[cid]
                cx += 150
                cy += 120
                if cx >= 160:
                    fill_ratio = area / float(bw * bh)
                    if fill_ratio >= 0.40:
                        if best is None or area > best[0]:
                            best = (area, t_idx / 30.0, float(cx), float(cy))
        if best is not None:
            pts.append((best[1], best[2], best[3]))
    return pts


def extract_features(clip_path: Path) -> dict:
    frames = load_frames(clip_path)
    H, W = frames[0].shape[:2]
    arr = np.stack(frames, axis=0).astype(np.float32)
    f0, fm, f1 = arr[0], arr[len(arr) // 2], arr[-1]

    # 1. File size
    fsize = float(clip_path.stat().st_size)

    # 2. Lower-third bowler region RGB + HSV mean/std (frames 0..10)
    low = arr[:10, int(H * 0.62) :, : int(W * 0.65)]
    low_rgb_mean = low.mean(axis=(0, 1, 2))
    low_rgb_std = low.std(axis=(0, 1, 2))
    low_hsv = cv2.cvtColor(frames[4][int(H * 0.62) :, : int(W * 0.65)], cv2.COLOR_BGR2HSV).astype(np.float32)
    low_hsv_mean = low_hsv.mean(axis=(0, 1))
    low_hsv_std = low_hsv.std(axis=(0, 1))

    # 3. Upper & side background RGB/gray mean+std (pin deck & lane surround)
    top = arr[:, : int(H * 0.22), :]
    top_rgb_mean = top.mean(axis=(0, 1, 2))
    top_rgb_std = top.std(axis=(0, 1, 2))
    side = arr[:, :, int(W * 0.78) :]
    side_mean = side.mean(axis=(0, 1, 2))

    # 4 & 5. Ball tracking -> final X centroid, linear extrapolation to pin deck y=90, speed dy/dt
    pts = track_ball_points(frames)
    if len(pts) >= 4:
        ts = np.array([p[0] for p in pts])
        xs = np.array([p[1] for p in pts])
        ys = np.array([p[2] for p in pts])
        final_x = float(xs[-3:].mean())
        # Linear fit x(y) = m*y + c -> extrapolate to pin-deck y=90
        m, c = np.polyfit(ys, xs, 1)
        extrap_x = float(m * 90.0 + c)
        # Vertical speed dy/dt
        dy_dt = float(np.polyfit(ts, ys, 1)[0])
        dx_dt = float(np.polyfit(ts, xs, 1)[0])
    else:
        final_x = float(W / 2.0)
        extrap_x = float(W / 2.0)
        dy_dt = 0.0
        dx_dt = 0.0

    # 6. Total motion energy (mean abs frame diff)
    diffs = np.abs(arr[1:] - arr[:-1])
    motion_energy = float(diffs.mean())
    motion_late = float(diffs[-10:].mean())

    # 7. Camera zoom rate proxy: change in upper pin-deck edge density / horizontal span & vertical flow
    def deck_stats(fr: np.ndarray) -> tuple[float, float, float]:
        g = cv2.cvtColor(fr[:140, :], cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(g, 80, 180)
        edge_dens = float((edges > 0).mean())
        # White pin mask width (x spread of bright pixels in y=10..110)
        hsv = cv2.cvtColor(fr[10:115, :], cv2.COLOR_BGR2HSV)
        wm = (hsv[:, :, 1] < 55) & (hsv[:, :, 2] > 195)
        col_sum = wm.sum(axis=0)
        xs_w = np.where(col_sum > 4)[0]
        span = float(xs_w[-1] - xs_w[0]) if len(xs_w) > 1 else 0.0
        cy = float(np.where(wm)[0].mean()) if wm.any() else 0.0
        return edge_dens, span, cy

    e0, sp0, cy0 = deck_stats(frames[0])
    e1, sp1, cy1 = deck_stats(frames[-1])
    zoom_edge_delta = e1 - e0
    zoom_span_delta = sp1 - sp0
    zoom_cy_delta = cy1 - cy0

    # Combined multi-region feature vector
    comb = np.concatenate([
        low_rgb_mean, low_rgb_std, low_hsv_mean, low_hsv_std,
        top_rgb_mean, top_rgb_std, side_mean,
        np.array([final_x, extrap_x, dy_dt, dx_dt, motion_energy, motion_late,
                  zoom_edge_delta, zoom_span_delta, zoom_cy_delta]),
    ])

    return {
        "file_size": fsize,
        "low_color": np.concatenate([low_rgb_mean, low_rgb_std, low_hsv_mean, low_hsv_std]),
        "bg_color": np.concatenate([top_rgb_mean, top_rgb_std, side_mean]),
        "final_x": final_x,
        "extrap_x": extrap_x,
        "extrap_dist_center": abs(extrap_x - 210.0),
        "dy_dt": dy_dt,
        "dx_dt": dx_dt,
        "motion_energy": motion_energy,
        "zoom_proxy": np.array([zoom_edge_delta, zoom_span_delta, zoom_cy_delta]),
        "combined": comb,
        "n_pts": len(pts),
    }


def main() -> None:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))["predictions"]
    cids = sorted(gt.keys())
    y = np.array([1 if gt[c] == "strike" else 0 for c in cids], dtype=int)
    feats = [extract_features(ASSETS_DIR / f"{c}.mp4") for c in cids]

    print("Tracked ball points per clip:", {c: f["n_pts"] for c, f in zip(cids, feats)})
    print("\n--- Per-clip physics scalars ---")
    for c, f, yi in zip(cids, feats, y):
        lbl = "strike    " if yi == 1 else "non_strike"
        print(f"  {c} ({lbl}): size={int(f['file_size']):6d}B  final_x={f['final_x']:5.1f}  extrap_x={f['extrap_x']:6.1f}  dy/dt={f['dy_dt']:6.1f}  zoom_dy={f['zoom_proxy'][2]:+5.1f}")

    results = []

    def report(name: str, acc: int, extra: str = ""):
        reward = 1 if acc == len(y) else 0
        results.append((name, acc, len(y), reward))
        print(f"  [{('FAIL' if reward else 'PASS')}] {name:38s}: {acc:2d}/{len(y)} ({100*acc/len(y):5.1f}%)  reward={reward}  {extra}")

    print("\n=== 8 Anti-Shortcut Baselines (HARD GATE: all reward=0) ===")

    # 1. File size
    fs = np.array([f["file_size"] for f in feats])
    ins, d = best_1d_threshold_acc(fs, y)
    loo = loo_1d_threshold_acc(fs, y)
    report("1. file_size_bytes (LOO)", loo, f"in-sample={ins}/10 ({d})")

    # 2. Lower-frame bowler color
    X_low = np.stack([f["low_color"] for f in feats])
    report("2. lower_frame_bowler_color (1-NN)", loo_knn(X_low, y, 1), f"logreg={loo_logreg(X_low, y)}/10")

    # 3. Upper & side background color
    X_bg = np.stack([f["bg_color"] for f in feats])
    report("3. upper_and_bg_color (1-NN)", loo_knn(X_bg, y, 1), f"logreg={loo_logreg(X_bg, y)}/10")

    # 4. Ball final X centroid
    fx = np.array([f["final_x"] for f in feats])
    ins_fx, d_fx = best_1d_threshold_acc(fx, y)
    report("4. ball_final_x_centroid (LOO)", loo_1d_threshold_acc(fx, y), f"in-sample={ins_fx}/10 ({d_fx})")

    # 5. Linear trajectory extrapolation to pin deck
    ex = np.array([f["extrap_x"] for f in feats])
    ed = np.array([f["extrap_dist_center"] for f in feats])
    ins_ex, d_ex = best_1d_threshold_acc(ex, y)
    ins_ed, d_ed = best_1d_threshold_acc(ed, y)
    report("5a. linear_extrap_x (LOO)", loo_1d_threshold_acc(ex, y), f"in-sample={ins_ex}/10 ({d_ex})")
    report("5b. linear_extrap_dist_center (LOO)", loo_1d_threshold_acc(ed, y), f"in-sample={ins_ed}/10 ({d_ed})")

    # 6. Ball speed & motion energy
    dy = np.array([f["dy_dt"] for f in feats])
    me = np.array([f["motion_energy"] for f in feats])
    ins_dy, d_dy = best_1d_threshold_acc(dy, y)
    ins_me, d_me = best_1d_threshold_acc(me, y)
    report("6a. ball_speed_dy_dt (LOO)", loo_1d_threshold_acc(dy, y), f"in-sample={ins_dy}/10 ({d_dy})")
    report("6b. motion_energy (LOO)", loo_1d_threshold_acc(me, y), f"in-sample={ins_me}/10 ({d_me})")

    # 7. Camera zoom rate proxy
    X_z = np.stack([f["zoom_proxy"] for f in feats])
    report("7. camera_zoom_rate_proxy (1-NN)", loo_knn(X_z, y, 1), f"logreg={loo_logreg(X_z, y)}/10")

    # 8. Multi-region combined HSV+edge+motion
    X_all = np.stack([f["combined"] for f in feats])
    report("8a. combined_features (1-NN)", loo_knn(X_all, y, 1))
    report("8b. combined_features (3-NN)", loo_knn(X_all, y, 3))
    report("8c. combined_features (L2 logreg)", loo_logreg(X_all, y))

    max_acc = max(r[1] for r in results)
    any_pass = any(r[3] == 1 for r in results)
    print(f"\nSummary: max LOO accuracy = {max_acc}/{len(y)} ({100*max_acc/len(y):.1f}%), any reward=1? {any_pass}")
    if any_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
