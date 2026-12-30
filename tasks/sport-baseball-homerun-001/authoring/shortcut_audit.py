#!/usr/bin/env python3
"""Anti-shortcut LOO audit (visual + audio + metadata) for sport-baseball-homerun-001."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np

TASK_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = TASK_DIR / "environment" / "assets"
GT_PATH = TASK_DIR / "tests" / "gt.json"


def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError("ffmpeg not found on PATH or via imageio_ffmpeg") from exc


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


def load_audio(ffmpeg: str, path: Path, sr: int = 16000) -> np.ndarray | None:
    info = subprocess.run([ffmpeg, "-i", str(path)], capture_output=True, text=True).stderr
    if "Audio:" not in info:
        return None
    raw = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "pipe:1"],
        capture_output=True, check=True
    ).stdout
    if not raw:
        return None
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def extract_features(ffmpeg: str, shot_id: str) -> tuple[dict[str, np.ndarray], bool]:
    p = ASSETS_DIR / f"{shot_id}.mp4"
    fsize = float(p.stat().st_size)
    frs = load_frames(p)
    assert len(frs) > 10, f"Too few frames in {p}"

    idx = np.linspace(0, len(frs) - 1, 10, dtype=int)
    s_frs = [frs[i] for i in idx]
    hsvs = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32) for f in s_frs]
    global_hsv = np.concatenate([
        np.mean([np.mean(h, axis=(0, 1)) for h in hsvs], axis=0),
        np.mean([np.std(h, axis=(0, 1)) for h in hsvs], axis=0),
    ])

    bh, bw = int(frs[0].shape[0] * 0.10), int(frs[0].shape[1] * 0.10)
    bvals = []
    for h in hsvs:
        mask = np.zeros(h.shape[:2], dtype=bool)
        mask[:bh, :] = True
        mask[-bh:, :] = True
        mask[:, :bw] = True
        mask[:, -bw:] = True
        bvals.append(np.concatenate([np.mean(h[mask], axis=0), np.std(h[mask], axis=0)]))
    border_hsv = np.mean(bvals, axis=0)

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in s_frs]
    laps = np.array([cv2.Laplacian(g, cv2.CV_64F).var() for g in grays], dtype=np.float64)
    sharp = np.array([np.mean(laps), np.std(laps)])

    mags = []
    for a, b in zip(grays[:-1], grays[1:]):
        fl = cv2.calcOpticalFlowFarneback(
            cv2.resize(a, (160, 144)), cv2.resize(b, (160, 144)),
            None, 0.5, 3, 15, 3, 5, 1.2, 0
        )
        m = np.hypot(fl[..., 0], fl[..., 1])
        mags.append([float(np.mean(m)), float(np.percentile(m, 90)), float(np.std(m))])
    flow_mag = np.mean(np.array(mags), axis=0)

    # Last 5 frames camera pan / tilt flow
    lg_seq = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (160, 144)) for f in frs[-6:]]
    pans = []
    for a, b in zip(lg_seq[:-1], lg_seq[1:]):
        fl = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        pans.append([float(np.mean(fl[..., 0])), float(np.mean(fl[..., 1])), float(np.std(fl[..., 0])), float(np.std(fl[..., 1]))])
    last5_pan = np.mean(np.array(pans), axis=0)

    lf = frs[-1]
    lhsv = cv2.cvtColor(lf, cv2.COLOR_BGR2HSV).astype(np.float32)
    last_hsv = np.concatenate([np.mean(lhsv, axis=(0, 1)), np.std(lhsv, axis=(0, 1))])

    lg = cv2.cvtColor(lf, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gx = cv2.Sobel(lg, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(lg, cv2.CV_32F, 0, 1, ksize=3)
    mag_g = np.hypot(gx, gy)
    ang = (np.arctan2(gy, gx) + np.pi) % np.pi
    hist, _ = np.histogram(ang, bins=8, range=(0.0, np.pi), weights=mag_g)
    hist = hist / (np.sum(hist) + 1e-6)

    feats = {
        "file_size": np.array([fsize]),
        "global_hsv_stats": global_hsv,
        "border_hsv_stats": border_hsv,
        "laplacian_sharpness": sharp,
        "optical_flow_mag": flow_mag,
        "last_5_frames_flow_pan": last5_pan,
        "last_frame_hsv_stats": last_hsv,
        "last_frame_grad_orient": hist,
    }
    comb_parts = [
        [fsize], global_hsv, border_hsv, sharp, flow_mag, last5_pan, last_hsv, hist
    ]

    aud = load_audio(ffmpeg, p, sr=16000)
    has_audio = aud is not None
    if has_audio:
        split = int(16000 * 0.95)  # pre-contact [0, 0.95s], post-contact [1.02s, end]
        pre = aud[:split]
        post = aud[int(16000 * 1.02):] if len(aud) > int(16000 * 1.05) else aud[split:]
        pre_rms = float(np.sqrt(np.mean(pre ** 2) + 1e-12))
        post_rms = float(np.sqrt(np.mean(post ** 2) + 1e-12))
        delta_db = float(20.0 * np.log10((post_rms + 1e-9) / (pre_rms + 1e-9)))

        # Spectral centroid & bandwidth (whole clip)
        spec = np.abs(np.fft.rfft(aud * np.hanning(len(aud))))
        freqs = np.fft.rfftfreq(len(aud), 1.0 / 16000.0)
        psum = float(np.sum(spec) + 1e-12)
        cent = float(np.sum(freqs * spec) / psum)
        bw_val = float(np.sqrt(np.sum(((freqs - cent) ** 2) * spec) / psum))

        # 12 log-mel-like coarse spectral band energies (announcer voice / crowd roar check)
        edges = np.geomspace(80.0, 7800.0, 13)
        bands = []
        for f0, f1 in zip(edges[:-1], edges[1:]):
            m = (freqs >= f0) & (freqs < f1)
            bands.append(float(np.log10(np.mean(spec[m] ** 2) + 1e-12)) if np.any(m) else 0.0)
        bands = np.array(bands, dtype=np.float64)

        feats["audio_pre_contact_rms"] = np.array([pre_rms])
        feats["audio_post_contact_rms"] = np.array([post_rms])
        feats["audio_post_minus_pre_db"] = np.array([delta_db])
        feats["audio_spectral_cent_bw"] = np.array([cent, bw_val])
        feats["audio_log_bands"] = bands
        comb_parts += [[pre_rms, post_rms, delta_db, cent, bw_val], bands]

    feats["combined"] = np.concatenate(comb_parts)
    return feats, has_audio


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
    for _ in range(300):
        z = np.clip(Xtr @ w + b, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        err = p - y_tr
        w -= 0.2 * ((Xtr.T @ err) / n + (l2 / n) * w)
        b -= 0.2 * float(np.mean(err))
    prob = 1.0 / (1.0 + np.exp(-float(np.clip((Xte @ w + b)[0], -30, 30))))
    return 1 if prob >= 0.5 else 0


def fit_predict_knn(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, k: int = 1) -> int:
    Xtr, Xte = standardize(X_tr, X_te)
    dists = np.linalg.norm(Xtr - Xte[0], axis=1)
    nn = np.argsort(dists)[:k]
    return 1 if float(np.mean(y_tr[nn])) >= 0.5 else 0


def main() -> None:
    ffmpeg = find_ffmpeg()
    if GT_PATH.is_file():
        gt = json.loads(GT_PATH.read_text(encoding="utf-8"))["predictions"]
    else:
        raise FileNotFoundError(f"Missing {GT_PATH}")

    ids = sorted(gt.keys())
    y = np.array([1 if gt[i] == "home_run" else 0 for i in ids], dtype=np.float64)
    loaded = [extract_features(ffmpeg, i) for i in ids]
    feats = [x[0] for x in loaded]
    has_audio = all(x[1] for x in loaded)
    n = len(ids)

    print(f"=== PER-CLIP DIAGNOSTICS (has_audio={has_audio}) ===")
    for i, f in zip(ids, feats):
        astr = ""
        if has_audio:
            astr = f"  pre={f['audio_pre_contact_rms'][0]:.3f}  post={f['audio_post_contact_rms'][0]:.3f}  dB={f['audio_post_minus_pre_db'][0]:+5.1f}"
        print(f"  {i} ({gt[i]:8s}): size={f['file_size'][0]/1024:6.1f}KB  sharp={f['laplacian_sharpness'][0]:6.1f}  flow={f['optical_flow_mag'][0]:4.2f}  pan=({f['last_5_frames_flow_pan'][0]:+4.2f},{f['last_5_frames_flow_pan'][1]:+4.2f}){astr}")

    def eval_loo(name: str, fn):
        ok = sum(1 for i in range(n) if fn([j for j in range(n) if j != i], i) == int(y[i]))
        reward = 1 if ok == n else 0
        status = "PASS" if (reward == 0 and ok <= 7) else "FAIL"
        print(f"  [{status}] {name:28s}: {ok:2d}/{n} ({100.0*ok/n:5.1f}%)  reward={reward}")
        return ok <= 7 and reward == 0

    def make_lr(key):
        X = np.vstack([f[key] for f in feats])
        return lambda tr, i: fit_predict_lr(X[tr], y[tr], X[[i]])

    def make_knn(key, k):
        X = np.vstack([f[key] for f in feats])
        return lambda tr, i: fit_predict_knn(X[tr], y[tr], X[[i]], k=k)

    print("\n=== LOO SHORTCUT AUDIT (gate: reward=0 & <= 7/10) ===")
    all_ok = True
    all_ok &= eval_loo("majority_class", lambda tr, i: 1 if np.mean(y[tr]) >= 0.5 else 0)
    all_ok &= eval_loo("file_size_1nn", make_knn("file_size", 1))
    all_ok &= eval_loo("file_size_lr", make_lr("file_size"))
    all_ok &= eval_loo("global_hsv_stats", make_lr("global_hsv_stats"))
    all_ok &= eval_loo("border_hsv_stats", make_lr("border_hsv_stats"))
    all_ok &= eval_loo("laplacian_sharpness", make_lr("laplacian_sharpness"))
    all_ok &= eval_loo("optical_flow_mag", make_lr("optical_flow_mag"))
    all_ok &= eval_loo("last_5_frames_flow_pan", make_lr("last_5_frames_flow_pan"))
    all_ok &= eval_loo("last_frame_hsv_stats", make_lr("last_frame_hsv_stats"))
    all_ok &= eval_loo("last_frame_grad_orient", make_lr("last_frame_grad_orient"))
    if has_audio:
        all_ok &= eval_loo("audio_pre_contact_rms", make_lr("audio_pre_contact_rms"))
        all_ok &= eval_loo("audio_post_contact_rms", make_lr("audio_post_contact_rms"))
        all_ok &= eval_loo("audio_post_minus_pre_db", make_lr("audio_post_minus_pre_db"))
        all_ok &= eval_loo("audio_spectral_cent_bw", make_lr("audio_spectral_cent_bw"))
        all_ok &= eval_loo("audio_log_bands", make_lr("audio_log_bands"))
    all_ok &= eval_loo("combined_standard_lr", make_lr("combined"))
    all_ok &= eval_loo("combined_knn3", make_knn("combined", 3))

    if not all_ok:
        print("\nAUDIT FAILED: at least one baseline exceeded 7/10 or achieved reward=1.")
        sys.exit(1)
    print("\nAUDIT PASSED: all baselines <= 7/10 and reward=0.")


if __name__ == "__main__":
    main()
