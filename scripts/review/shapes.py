"""docs/L_REVIEW.md section 6: each sound's pose and area function (current mouth, trial_fixN), and how far the fitted
bends move it from what its articulators make. Run from the repo root: BUNSIZE=0.8 python scripts/review/shapes.py"""
import os, sys, json
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
from scipy.fft import idct
import mouth_inverse as M
z = np.array(json.load(open("models/trial_fixN_mouth.json"))["z"], float)
M.body(z)
print("layout: NSH", M.NSH, "NF", M.NF, "NS", M.NS, "PO", {k: (v.start, v.stop) for k, v in M.PO.items()})
print("EX", {k: (v.start, v.stop) for k, v in getattr(M, "EX", {}).items()} if hasattr(M, "EX") else None)
print("SC", {k: (v.start, v.stop) for k, v in getattr(M, "SC", {}).items()} if hasattr(M, "SC") else None)
dev = idct(np.r_[z[M.SH["shape"]], np.zeros(M.NS - M.NF)], norm="ortho")
print("global shape map exp(dev) per section (x the anatomy's area):", " ".join(f"{v:.2f}" for v in np.exp(dev)))
names = ["jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx"]
for s in M.SOUNDS:
    p = M.pose_full(z, s)
    a0, L, frac, port = M.tube(p[:9], z[0], z[M.SH["lar"]])
    a, L, frac, port = M.area_of(z, p)
    ex = np.exp(sum(v * w for v, w in zip(p[9:12], M.EXW))) if len(p) > 9 else 1
    own = np.exp(idct(np.r_[p[12:], np.zeros(M.NS - len(p[12:]))], norm="ortho")) if len(p) > 12 and np.any(p[12:]) else np.ones(M.NS)
    tot = a / np.maximum(a0, 1e-9)
    print(f"\n{s}: pose " + " ".join(f"{n}={v:+.2f}" for n, v in zip(names, p[:9])) + f"   port {port:.3f} cm2, tract {L.sum():.2f} cm")
    print(f"   area (cm2) from glottis: " + " ".join(f"{v:.3f}" for v in a))
    print(f"   x its articulatory area (all bends): min {tot.min():.2f} max {tot.max():.2f}; own bends alone: min {np.min(own * ex):.2f} max {np.max(own * ex):.2f}")
