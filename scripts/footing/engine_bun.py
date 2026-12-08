"""Bun rebuild, step 2: fit each sound's 9 articulators IN THE ENGINE (not the frequency-domain model, whose fits did
not carry over: bun_anat's vowels missed by 2.93 semitones in the engine). No bends (out/footing/bun_anat_mouth.json),
checkpoint 8's tissue. Each sound held 0.3 s with his buzz pool at his pitch; matched to his tones re the 1st
(150 Hz-5 kHz) and his band levels (0.5-1, 1-2, 2-4, 4-8 kHz, weight 2). One pose per sound (his three n's jointly).
Optional NOSE (a fitted nose json) applies before fitting. Writes out/footing/bun_eng_mouth.json.
Run from the repo root: BUNSIZE=0.8 [NOSE=...] python scripts/footing/engine_bun.py [labels...]"""
import os, sys, json
LABS = sys.argv[1:] or ["ã", "ɐ˞", "ɹ", "ũ", "i", "n", "m"]
os.environ["START_FROM"] = "out/footing/bun_anat_mouth.json"
sys.argv = sys.argv[:1]
_src = open("scripts/footing/engine_nose2.py").read().split('if __name__ == "__main__":')[0]
_src = _src.replace('sys.path.insert(0, "scripts/footing")', 'sys.path.insert(0, "scripts/footing")')
exec(_src)   # engine_nose2's set-up: A, VM, M, BV, V, z (= the bun_anat mouth), flow_for, tones_of, bands_of, X, ...
from scipy.optimize import least_squares
ART = VM.ART
WIDE = float(os.environ.get("WIDE", 1.0))   # probe (rule 9): every cross-section of the bun anatomy x WIDE
if WIDE != 1.0:
    _tube0 = M.tube
    M.tube = lambda p9, neck, lar: (lambda r: (r[0] * WIDE,) + tuple(r[1:]))(_tube0(p9, neck, lar))
ISF = 1.0
if os.environ.get("NOSE"):
    NZ = json.load(open(os.environ["NOSE"])); xn = np.array(NZ["x"]); PROF[0] = xn[:4]
    nlen_f, nloss_f, nost_f = np.exp(xn[4:7]); z = np.array(z, float); z[6] = nlen_f
    ISF = float(NZ.get("isthmus") or 1.0)
    VM.PHYS.update(nose_loss=nloss_f, nostril=nost_f, sinuses=[tuple(q) for q in NZ["sinuses"]] if NZ.get("sinuses") else
                   [(s[0], s[1], s[2] * float(np.exp(xn[7]))) for s in SINUS0] or None)
else:
    PROF[0] = np.zeros(4)
VM._setup(z)
WINS = {}
for ph_ in __import__("build_catalogue").PHRASES[:1]:
    for lab, s, e, _ in ph_:
        WINS.setdefault(lab, []).append((s + 0.2 * (e - s), e - 0.2 * (e - s)))


def his_bands(t):
    a, b = (t["t"][0] + 0.2 * (t["t"][1] - t["t"][0]), t["t"][1] - 0.2 * (t["t"][1] - t["t"][0]))
    return bands_of(X, t["f0"], SRX, a, b)


def held_pose(p9, t):
    a, L, frac, port = M.area_of(z, np.r_[p9, np.zeros(3)])
    if p9[5] < 0.04:
        a = M.seal(a, "m")
    fr = isthmus(BV.frame(a, L, frac, ART, L - 0.48, port), ISF)
    u = flow_for(t["f0"]); nfr = len(u) // V.STEP + 2
    y = V.synth_flow([fr] * nfr, np.r_[u, np.zeros((nfr - 1) * V.STEP - len(u))], [VM.walls_of(fr["areas"])] * nfr, None)
    return tones_of(y, t["f0"]), bands_of(y, t["f0"], V.SR, 0.12, 0.28)


def resid_s(p9, ts):
    r = []
    for t in ts:
        lv, bd = held_pose(p9, t); r += [err(lv, t, 150, 5000)[0], 2.0 * (bd - his_bands(t))]
    return np.concatenate(r)


src = json.load(open("out/footing/bun_anat_mouth.json")); zz = np.array(src["z"], float); poses = dict(src["poses"])
for s in LABS:
    ts = [t for t in M.T if t["lab"] == s and t["t"][0] < 1.2]
    bd = np.array(M.BOUNDS[s]); x0 = np.clip(poses[s], bd[:, 0] + 1e-6, bd[:, 1] - 1e-6)
    e0 = resid_s(x0, ts)
    r = least_squares(resid_s, x0, args=(ts,), bounds=(bd[:, 0], bd[:, 1]), diff_step=0.03, max_nfev=60)
    print(f"{s}: rms {np.sqrt(np.mean(e0 ** 2)):5.1f} -> {np.sqrt(np.mean(r.fun ** 2)):5.1f} dB | pose {np.round(r.x, 2).tolist()}", flush=True)
    poses[s] = r.x.tolist(); zz[M.PO[s]] = r.x
    if s == "i":
        poses["iː"] = r.x.tolist(); zz[M.PO["iː"]] = r.x
src["z"] = zz.tolist(); src["poses"] = poses
src["_about"] = "Bun rebuild (night 12-08): no bends; poses fitted in the engine (scripts/footing/engine_bun.py). Candidate, not his baseline."
src["wide"] = WIDE
json.dump(src, open(os.environ.get("OUTJ", "out/footing/bun_eng_mouth.json"), "w"), indent=1)
print("wrote", os.environ.get("OUTJ", "out/footing/bun_eng_mouth.json"))
