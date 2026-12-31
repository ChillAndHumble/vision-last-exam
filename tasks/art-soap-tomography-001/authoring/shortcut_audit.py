#!/usr/bin/env python3
"""Exhaustive anti-shortcut audit for art-soap-tomography-001 (10 clips -> 18 bars).
Tests metadata, corner/border pixels, global stats, histograms, 2D FFT, Sobel orientation,
H/V projections, Hu moments, multi-scale NCC (normal/flipped), ORB matching, and
synthetic temporal kymographs mean_x(y, t) vs bar (y, z) using optimal 10x18 Hungarian assignment.
"""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from scipy.optimize import linear_sum_assignment

TASK_DIR = Path(__file__).resolve().parent.parent
ASSETS = TASK_DIR / "environment" / "assets"
GT = json.loads((TASK_DIR / "tests" / "gt.json").read_text(encoding="utf-8"))["matches"]

CLIPS = [f"clip_{i:02d}" for i in range(1, 11)]
BARS = [f"bar_{chr(ord('A') + i)}" for i in range(18)]


def hungarian_score(sim: np.ndarray) -> tuple[int, int]:
    row_ind, col_ind = linear_sum_assignment(-sim)
    correct = sum(1 for r, c in zip(row_ind, col_ind) if BARS[c] == GT[CLIPS[r]])
    return correct, 1 if correct == len(CLIPS) else 0


def sim_1d_zscore(cf: np.ndarray, bf: np.ndarray) -> np.ndarray:
    c = (cf - cf.mean(axis=0, keepdims=True)) / (cf.std(axis=0, keepdims=True) + 1e-8)
    b = (bf - bf.mean(axis=0, keepdims=True)) / (bf.std(axis=0, keepdims=True) + 1e-8)
    c = c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-8)
    b = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-8)
    return c @ b.T


def sim_l1(cf: np.ndarray, bf: np.ndarray) -> np.ndarray:
    return -np.abs(cf[:, None] - bf[None, :])


def hist16(img: np.ndarray) -> np.ndarray:
    h, _ = np.histogram(img, bins=16, range=(0, 256))
    h = h.astype(np.float64)
    return h / (h.sum() + 1e-8)


def fft_rad(img: np.ndarray) -> np.ndarray:
    g = cv2.resize(img, (128, 128)).astype(np.float64)
    g -= g.mean()
    mag = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(g))))
    yy, xx = np.indices(mag.shape)
    rr = np.hypot(yy - 64, xx - 64).astype(int)
    out = np.array([mag[rr == k].mean() for k in range(2, 62)])
    return out / (np.linalg.norm(out) + 1e-8)


def sobel_ori(img: np.ndarray) -> np.ndarray:
    g = cv2.resize(img, (128, 128)).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx)) + 180.0) % 180.0
    h, _ = np.histogram(ang, bins=12, range=(0, 180), weights=mag)
    return h / (h.sum() + 1e-8)


def hv_proj(img: np.ndarray) -> np.ndarray:
    g = cv2.resize(img, (64, 64)).astype(np.float64)
    g = (g - g.mean()) / (g.std() + 1e-8)
    return np.concatenate([g.mean(axis=1), g.mean(axis=0)])


def hu_vec(img: np.ndarray) -> np.ndarray:
    g = cv2.resize(img, (128, 128))
    _, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hu = cv2.HuMoments(cv2.moments(bw)).flatten()
    return -np.sign(hu) * np.log10(np.abs(hu) + 1e-12)


def main() -> None:
    bar_imgs = []
    bar_bytes = []
    for b in BARS:
        p = ASSETS / f"{b}.png"
        bar_bytes.append(p.stat().st_size)
        bar_imgs.append(np.asarray(Image.open(p).convert("L"), dtype=np.uint8))

    clip_last, clip_mid, clip_mean, clip_kymo, clip_bytes, clip_durs, clip_corner = [], [], [], [], [], [], []
    for c in CLIPS:
        p = ASSETS / f"{c}.mp4"
        clip_bytes.append(p.stat().st_size)
        cap = cv2.VideoCapture(str(p))
        fps = cap.get(cv2.CAP_PROP_FPS) or 10.0
        frames = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY))
        cap.release()
        clip_durs.append(len(frames) / fps)
        clip_last.append(frames[-1])
        clip_mid.append(frames[len(frames) // 2])
        clip_mean.append(np.mean(np.stack(frames[::3], axis=0), axis=0).astype(np.uint8))
        clip_corner.append(float(frames[0][:8, :32].mean()))
        # Synthetic kymograph: time t -> vertical axis (reversed so t=end is top), mean across horizontal mold x -> y
        # Crop central horizontal band [120:360] where mold sits
        rows = [f[:, 120:360].mean(axis=1) for f in frames]
        kymo = np.stack(rows[::-1], axis=0)  # (T, H)
        kymo = cv2.resize(kymo, (320, 320)).astype(np.float32)
        kymo = (kymo - kymo.mean()) / (kymo.std() + 1e-6) * 44.0 + 128.0
        clip_kymo.append(np.clip(kymo, 0, 255).astype(np.uint8))

    results = []
    def add(name, sim):
        hits, rew = hungarian_score(sim)
        results.append((name, hits, rew))
        print(f"{name:34s}: {hits:2d}/10  reward={rew}")

    # 1. Metadata shortcuts
    add("file_size_rank", sim_l1(np.argsort(np.argsort(clip_bytes)).astype(float), np.argsort(np.argsort(bar_bytes)).astype(float)))
    add("duration_vs_bar_size", sim_l1(np.array(clip_durs), np.array(bar_bytes, dtype=float)))
    add("clip_mean_lum_vs_bar_mean", sim_l1(np.array([x.mean() for x in clip_mean]), np.array([x.mean() for x in bar_imgs])))
    add("clip_std_vs_bar_std", sim_l1(np.array([x.std() for x in clip_mean]), np.array([x.std() for x in bar_imgs])))
    add("corner_patch_vs_bar_corner", sim_l1(np.array(clip_corner), np.array([float(b[:8, :32].mean()) for b in bar_imgs])))

    # 2. Appearance / frequency / texture baselines on mean frame, last frame, and kymograph
    for tag, src in [("last_frame", clip_last), ("mean_frame", clip_mean), ("kymograph", clip_kymo)]:
        add(f"{tag}_hist16", sim_1d_zscore(np.stack([hist16(x) for x in src]), np.stack([hist16(x) for x in bar_imgs])))
        add(f"{tag}_fft_radial", sim_1d_zscore(np.stack([fft_rad(x) for x in src]), np.stack([fft_rad(x) for x in bar_imgs])))
        add(f"{tag}_sobel_ori", sim_1d_zscore(np.stack([sobel_ori(x) for x in src]), np.stack([sobel_ori(x) for x in bar_imgs])))
        add(f"{tag}_hv_proj", sim_1d_zscore(np.stack([hv_proj(x) for x in src]), np.stack([hv_proj(x) for x in bar_imgs])))
        add(f"{tag}_hu_moments", sim_1d_zscore(np.stack([hu_vec(x) for x in src]), np.stack([hu_vec(x) for x in bar_imgs])))

        # Direct NCC (normal and flipped)
        sim_ncc = np.zeros((len(CLIPS), len(BARS)))
        sim_ncc_f = np.zeros((len(CLIPS), len(BARS)))
        for i, ci in enumerate(src):
            c64 = cv2.resize(ci, (64, 64)).astype(np.float32)
            c64 = (c64 - c64.mean()) / (c64.std() + 1e-6)
            for j, bj in enumerate(bar_imgs):
                b64 = cv2.resize(bj, (64, 64)).astype(np.float32)
                b64 = (b64 - b64.mean()) / (b64.std() + 1e-6)
                sim_ncc[i, j] = float(np.mean(c64 * b64))
                sim_ncc_f[i, j] = max(
                    float(np.mean(c64 * b64)),
                    float(np.mean(c64 * b64[::-1])),
                    float(np.mean(c64 * b64[:, ::-1])),
                )
        add(f"{tag}_ncc_64", sim_ncc)
        add(f"{tag}_ncc_64_flip", sim_ncc_f)

    # 3. ORB keypoint matching (kymograph & last frame)
    orb = cv2.ORB_create(nfeatures=500)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    bar_des = [orb.detectAndCompute(b, None)[1] for b in bar_imgs]
    for tag, src in [("last_frame", clip_last), ("kymograph", clip_kymo)]:
        sim_orb = np.zeros((len(CLIPS), len(BARS)))
        for i, ci in enumerate(src):
            _, des_c = orb.detectAndCompute(ci, None)
            if des_c is None:
                continue
            for j, des_b in enumerate(bar_des):
                if des_b is None:
                    continue
                ms = bf.match(des_c, des_b)
                sim_orb[i, j] = sum(1 for m in ms if m.distance < 48)
        add(f"{tag}_orb_matches", sim_orb)

    # 4. Bar-internal stats uniformity check
    b_means = [float(b.mean()) for b in bar_imgs]
    b_stds = [float(b.std()) for b in bar_imgs]
    print(f"\nBar luminance stats: mean range [{min(b_means):.2f}, {max(b_means):.2f}], std range [{min(b_stds):.2f}, {max(b_stds):.2f}]")
    max_hits = max(h for _, h, _ in results)
    max_rew = max(r for _, _, r in results)
    print(f"SUMMARY: {len(results)} baselines tested, max={max_hits}/10, max_reward={max_rew}")
    assert max_rew == 0, "A shortcut baseline achieved reward=1!"


if __name__ == "__main__":
    main()
