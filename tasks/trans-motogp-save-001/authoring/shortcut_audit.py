#!/usr/bin/env python3
"""Anti-shortcut LOO audit for trans-motogp-save-001."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np

TASK_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = TASK_DIR / "environment" / "assets"
GT_PATH = TASK_DIR / "tests" / "gt.json"


def load_frames(path: Path) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(path))
    frs = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frs.append(fr)
    cap.release()
    return frs


def extract_features(shot_id: str) -> dict[str, np.ndarray]:
    p = ASSETS_DIR / f"{shot_id}.mp4"
    fsize = float(p.stat().st_size)
    frs = load_frames(p)
    assert len(frs) > 4, f"Too few frames in {p}"

    idx = np.linspace(0, len(frs) - 1, 10, dtype=int)
    s_frs = [frs[i] for i in idx]

    hsvs = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32) for f in s_frs]
    hsv_means = np.mean([np.mean(h, axis=(0, 1)) for h in hsvs], axis=0)
    hsv_stds = np.mean([np.std(h, axis=(0, 1)) for h in hsvs], axis=0)
    global_hsv = np.concatenate([hsv_means, hsv_stds])

    bh, bw = int(frs[0].shape[0] * 0.10), int(frs[0].shape[1] * 0.10)
    border_vals = []
    for h in hsvs:
        mask = np.zeros(h.shape[:2], dtype=bool)
        mask[:bh, :] = True
        mask[-bh:, :] = True
        mask[:, :bw] = True
        mask[:, -bw:] = True
        border_vals.append(np.concatenate([np.mean(h[mask], axis=0), np.std(h[mask], axis=0)]))
    border_hsv = np.mean(border_vals, axis=0)

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in s_frs]
    laps = np.array([cv2.Laplacian(g, cv2.CV_64F).var() for g in grays], dtype=np.float64)
    sharp = np.array([np.mean(laps), np.std(laps)])

    mags = []
    for a, b in zip(grays[:-1], grays[1:]):
        flow = cv2.calcOpticalFlowFarneback(
            cv2.resize(a, (160, 90)), cv2.resize(b, (160, 90)),
            None, 0.5, 3, 15, 3, 5, 1.2, 0
        )
        m = np.hypot(flow[..., 0], flow[..., 1])
        mags.append([float(np.mean(m)), float(np.percentile(m, 90)), float(np.std(m))])
    mags = np.array(mags)
    flow_mag = np.array([np.mean(mags[:, 0]), np.mean(mags[:, 1]), np.mean(mags[:, 2])])

    mid = len(mags) // 2
    r_mean = (np.mean(mags[mid:, 0]) + 1e-6) / (np.mean(mags[:mid, 0]) + 1e-6)
    r_p90 = (np.mean(mags[mid:, 1]) + 1e-6) / (np.mean(mags[:mid, 1]) + 1e-6)
    temp_flow = np.array([r_mean, r_p90])

    lf = frs[-1]
    lhsv = cv2.cvtColor(lf, cv2.COLOR_BGR2HSV).astype(np.float32)
    gravel = (
        (lhsv[..., 0] >= 10) & (lhsv[..., 0] <= 32) &
        (lhsv[..., 1] >= 25) & (lhsv[..., 1] <= 140) &
        (lhsv[..., 2] >= 90) & (lhsv[..., 2] <= 230)
    )
    last_hsv_gravel = np.concatenate([
        np.mean(lhsv, axis=(0, 1)),
        np.std(lhsv, axis=(0, 1)),
        [float(np.mean(gravel))],
    ])

    lg = cv2.cvtColor(lf, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(lg, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(lg, cv2.CV_32F, 0, 1, ksize=3)
    mag_g = np.hypot(gx, gy)
    ang = (np.arctan2(gy, gx) + np.pi) % np.pi
    hist, _ = np.histogram(ang, bins=8, range=(0.0, np.pi), weights=mag_g)
    hist = hist / (np.sum(hist) + 1e-6)

    combined = np.concatenate([
        [fsize], global_hsv, border_hsv, sharp, flow_mag, temp_flow, last_hsv_gravel, hist
    ])

    return {
        "file_size": np.array([fsize]),
        "global_hsv_stats": global_hsv,
        "border_hsv_stats": border_hsv,
        "laplacian_sharpness": sharp,
        "optical_flow_mag": flow_mag,
        "temporal_flow_ratio": temp_flow,
        "last_frame_hsv_gravel": last_hsv_gravel,
        "last_frame_grad_orient": hist,
        "combined": combined,
    }


def standardize(X_tr: np.ndarray, X_te: np.ndarray):
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd = np.where(sd < 1e-9, 1.0, sd)
    return (X_tr - mu) / sd, (X_te - mu) / sd


def fit_predict_lr(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, l2: float = 1.0) -> int:
    Xtr, Xte = standardize(X_tr, X_te)
    n, d = Xtr.shape
    w = np.zeros(d, dtype=np.float64)
    b = 0.0
    lr = 0.2
    for _ in range(300):
        z = np.clip(Xtr @ w + b, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        err = p - y_tr
        gw = (Xtr.T @ err) / n + (l2 / n) * w
        gb = float(np.mean(err))
        w -= lr * gw
        b -= lr * gb
    prob = 1.0 / (1.0 + np.exp(-float(np.clip((Xte @ w + b)[0], -30, 30))))
    return 1 if prob >= 0.5 else 0


def fit_predict_knn(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, k: int = 1) -> int:
    Xtr, Xte = standardize(X_tr, X_te)
    dists = np.linalg.norm(Xtr - Xte[0], axis=1)
    nn = np.argsort(dists)[:k]
    return 1 if float(np.mean(y_tr[nn])) >= 0.5 else 0


def main() -> None:
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))["predictions"]
    ids = sorted(gt.keys())
    y = np.array([1 if gt[i] == "crash" else 0 for i in ids], dtype=np.float64)
    feats = [extract_features(i) for i in ids]
    n = len(ids)

    print("=== PER-CLIP FLOW & SHARPNESS DIAGNOSTICS ===")
    for i, f in zip(ids, feats):
        print(
            f"  {i} ({gt[i]:5s}): size={f['file_size'][0]/1024:6.1f}KB  "
            f"sharp={f['laplacian_sharpness'][0]:7.1f}  "
            f"flow_mean={f['optical_flow_mag'][0]:5.2f}  "
            f"flow_p90={f['optical_flow_mag'][1]:5.2f}  "
            f"ratio={f['temporal_flow_ratio'][0]:.2f}  "
            f"gravel={f['last_frame_hsv_gravel'][-1]:.3f}"
        )

    def eval_loo(name: str, fn):
        ok = 0
        for i in range(n):
            tr = [j for j in range(n) if j != i]
            if fn(tr, i) == int(y[i]):
                ok += 1
        reward = 1 if ok == n else 0
        status = "PASS" if (reward == 0 and ok <= 7) else "FAIL"
        print(f"  [{status}] {name:26s}: {ok:2d}/{n} ({100.0*ok/n:5.1f}%)  reward={reward}")
        return ok <= 7 and reward == 0

    print("\n=== LOO SHORTCUT AUDIT (12 baselines, gate: reward=0 & <= 7/10) ===")
    all_ok = True
    all_ok &= eval_loo("majority_class", lambda tr, i: 1 if np.mean(y[tr]) >= 0.5 else 0)

    def make_lr(key):
        X = np.vstack([f[key] for f in feats])
        return lambda tr, i: fit_predict_lr(X[tr], y[tr], X[[i]])

    def make_knn(key, k):
        X = np.vstack([f[key] for f in feats])
        return lambda tr, i: fit_predict_knn(X[tr], y[tr], X[[i]], k=k)

    all_ok &= eval_loo("file_size_1nn", make_knn("file_size", 1))
    all_ok &= eval_loo("file_size_lr", make_lr("file_size"))
    all_ok &= eval_loo("global_hsv_stats", make_lr("global_hsv_stats"))
    all_ok &= eval_loo("border_hsv_stats", make_lr("border_hsv_stats"))
    all_ok &= eval_loo("laplacian_sharpness", make_lr("laplacian_sharpness"))
    all_ok &= eval_loo("optical_flow_mag", make_lr("optical_flow_mag"))
    all_ok &= eval_loo("temporal_flow_ratio", make_lr("temporal_flow_ratio"))
    all_ok &= eval_loo("last_frame_hsv_gravel", make_lr("last_frame_hsv_gravel"))
    all_ok &= eval_loo("last_frame_grad_orient", make_lr("last_frame_grad_orient"))
    all_ok &= eval_loo("combined_standard_lr", make_lr("combined"))
    all_ok &= eval_loo("combined_knn3", make_knn("combined", 3))

    if not all_ok:
        print("\nAUDIT FAILED: at least one baseline exceeded 7/10 or achieved reward=1.")
        sys.exit(1)
    print("\nAUDIT PASSED: all 12 baselines <= 7/10 and reward=0.")


if __name__ == "__main__":
    main()
