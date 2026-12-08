"""docs/L_REVIEW.md. Where does the model's n murmur leave, and what makes its 1-1.7 kHz peak? Fitting model (FD), current n shape.
Components: nostrils, lips, walls. Then variants: nose longer/shorter, nose damped x10, oral branch cut off, the
pharynx of the vowel instead of the n's bulb."""
import os, sys, json
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
import mouth_inverse as M
B = M.B
import prince_voice.mouth as PM
from prince_voice.mouth import _section_matrices, _chain, _radiation, RHO, C
from prince_voice.bunmouth import BunMouth
z = np.array(json.load(open("models/trial_fixN_mouth.json"))["z"], float); M.body(z)
f = np.arange(100, 4000, 10.0)
def comps(a, L, frac, port, nlen, damp, nose_scale=1.0, nose_len=1.0, nose_visc=1.0, walls=True):
    w = 2 * np.pi * f; n = len(a); br = int(np.clip(round(frac * n), 1, n - 1)); ls = np.full(n, L / n)
    A, Bm, Cm, D = _section_matrices(a, ls, w); Yw = B._wall_Y(a, w) * ls[:, None]
    P = _radiation(a[-1], w) * (1.0 + 0j); U = np.ones_like(w, dtype=complex); Ul = U.copy(); Uw = np.zeros_like(U)
    for s_ in range(n - 1, br - 1, -1):
        Pi = A[s_] * P + Bm[s_] * U; Ui = Cm[s_] * P + D[s_] * U; Uw += 0.5 * (P + Pi) * Yw[s_]; P, U = Pi, Ui
    m = BunMouth(M.BUNSIZE[0]); na, nl = m.nasal(); nl = nl * nlen * nose_len; na = na * nose_scale
    old = PM.TISSUE["visc"]; PM.TISSUE["visc"] = old * B.NOSE_SURF ** 2 * nose_visc
    try:
        Kn = _chain(np.r_[port, na], np.r_[0.3, nl], w)
    finally:
        PM.TISSUE["visc"] = old
    Zn = _radiation(na[-1], w) + RHO * C / na[-1] * damp
    Un = P / (Kn[0, 0] * Zn + Kn[0, 1]); U = U + P * (Kn[1, 0] * Zn + Kn[1, 1]) / (Kn[0, 0] * Zn + Kn[0, 1])
    for s_ in range(br - 1, -1, -1):
        Pi = A[s_] * P + Bm[s_] * U; Ui = Cm[s_] * P + D[s_] * U; Uw += 0.5 * (P + Pi) * Yw[s_]; P, U = Pi, Ui
    j = 1j * w
    return {"nostrils": j * Un / U, "lips": j * Ul / U, "walls": j * Uw / U if walls else 0 * U, "total": j * (Ul + Un + (Uw if walls else 0)) / U}
ctx = M.CTX.get(("n", 0.05)); p = M.pose_inst(z, "n", ctx); a, L, frac, port = M.area_of(z, p); a = M.seal(a, "n")
pa = M.pose_inst(z, "ã", None); aa = M.area_of(z, pa)[0]
def db(H): return 20 * np.log10(np.abs(H) + 1e-15)
bands = [(600, 900), (900, 1200), (1200, 1500), (1500, 1800), (1800, 2200), (2200, 2700), (2700, 3300)]
def show(lbl, H, ref):
    print(f"  {lbl:42}" + " ".join(f"{np.mean(db(H)[(f >= lo) & (f < hi)]) - ref:6.0f}" for lo, hi in bands) + f"   peak {f[np.argmax(db(H) * ((f > 700) & (f < 2000)) - 1e9 * ~((f > 700) & (f < 2000)))]:.0f} Hz")
base = comps(a, L, frac, port, z[6], z[7]); ref = np.mean(db(base["total"])[(f >= 200) & (f < 500)])
print(f"n shape: port {port:.3f} cm2, branch at frac {frac:.2f}, narrowest {a.min():.4f} cm2; nose len factor {z[6]:.2f}, nostril damp {z[7]:.2f}")
print(f"  {'dB re the total at 0.2-0.5 kHz':42}" + " ".join(f"{lo/1000:.1f}-{hi/1000:.1f}" for lo, hi in bands))
for k, H in base.items(): show(k, H, ref)
show("nose 0.7x long", comps(a, L, frac, port, z[6], z[7], nose_len=0.7)["total"], ref)
show("nose 1.4x long", comps(a, L, frac, port, z[6], z[7], nose_len=1.4)["total"], ref)
show("nose lining losses x10", comps(a, L, frac, port, z[6], z[7], nose_visc=10)["total"], ref)
show("no wall radiation", comps(a, L, frac, port, z[6], z[7], walls=False)["total"], ref)
ac = a.copy(); br = int(round(frac * len(a))); ac[br + 1] = 1e-5
show("oral branch cut off at the port", comps(ac, L, frac, port, z[6], z[7])["total"], ref)
ap = a.copy(); ap[:br] = aa[:br]
show("the vowel's throat instead of the n's bulb", comps(ap, L, frac, port, z[6], z[7])["total"], ref)
# his n1 murmur in the same bands, re 0.2-0.5 kHz (from the clip; includes his source, so compare shapes only)
import soundfile as sf
X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1); seg = X[int(0.07 * 48000): int(0.14 * 48000)] * np.hanning(int(0.07 * 48000))
S = np.abs(np.fft.rfft(seg, 2 ** 15)) ** 2; fq = np.fft.rfftfreq(2 ** 15, 1 / 48000); r = 10 * np.log10(S[(fq >= 200) & (fq < 500)].mean())
print(f"  {'his n1 (sound, incl. his buzz)':42}" + " ".join(f"{10 * np.log10(S[(fq >= lo) & (fq < hi)].mean()) - r:6.0f}" for lo, hi in bands))
print("\nlossier nose (a rabbit nose is a labyrinth of thin slits, not a round tube):")
for k in (30, 100, 300, 1000):
    show(f"nose lining losses x{k}", comps(a, L, frac, port, z[6], z[7], nose_visc=k)["total"], ref)
for k in (10, 40):
    show(f"nostril damping x{k}", comps(a, L, frac, port, z[6], z[7] * k)["total"], ref)
print(f"  (NOSE_SURF {B.NOSE_SURF}, base visc {PM.TISSUE['visc']})")
# what the same lossier noses do to the nasalised vowel a (velum 0.16) and the hummy u (velum 0.84): total re 0.2-0.5k
for s in ("ã", "ũ"):
    pv = M.pose_inst(z, s, None); av, Lv, fv, ptv = M.area_of(z, pv)
    b0 = comps(av, Lv, fv, ptv, z[6], z[7])["total"]; r0 = np.mean(db(b0)[(f >= 200) & (f < 500)])
    show(f"{s} as now", b0, r0)
    for k in (100, 1000):
        show(f"{s}, nose losses x{k}", comps(av, Lv, fv, ptv, z[6], z[7], nose_visc=k)["total"], r0)
