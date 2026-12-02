"""Render his phrase exactly as checkpoint 8 does (scripts/listen/perc.py render(), without the listening models),
with his buzz going through either checkpoint 8's fixed mouth response (VTL_MOUTH=0) or VocalTractLab's moving
tube (VTL_MOUTH=1, vtl_mouth.py). Same state (models/perc_state.json = checkpoint 8), same buzz, same movements,
same breath contour, same loudness matching.

    VTL_MOUTH=0|1 LAYER=0|1 python scripts/build/vtl_mouth_compare.py out.npy
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "scripts", ROOT / "scripts/build", ROOT / "scripts/listen", ROOT / "analysis/physics"):
    sys.path.insert(0, str(p))
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
_ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402
import parselmouth as pm  # noqa: E402
import soundfile as sf  # noqa: E402
from scipy.ndimage import uniform_filter1d as uf  # noqa: E402

import consonants as CN  # noqa: E402
import render_his as R  # noqa: E402

M = R.M; SR = 48000
X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
_P = pm.Sound(X, SR).to_pitch_ac(time_step=0.005, pitch_floor=150, pitch_ceiling=700)
TT, FF0 = _P.xs(), _P.selected_array["frequency"]
CONS_ON = os.environ.get("LAYER", "1") == "1"   # the consonant noise layer (CONS is the renderer's own closure switch)


def load_state(st):   # = perc.load_state
    import transitions as _T
    CN.CP.update(st["cp"]); z = np.array(st["z"]); _T.Z[:] = z
    if "rest" in st:
        M.REST[: len(st["rest"])] = st["rest"]
    size = float(st.get("size", 0.75))
    if M.BUNSIZE[0] != size:
        M.BUNSIZE[0] = size; M._cache.clear(); R._ir.clear()
    return z


def render(z, tp, cons=True):   # = perc.render (EFFORT=copy)
    R.Z[:] = z; R._ir.clear(); M.body(R.Z)
    tr = json.loads((ROOT / os.environ["TRANS"]).read_text())
    for k_, p_ in tp.items():
        tr[k_]["par"] = p_
    R._TR_OVERRIDE = tr
    y = np.zeros(len(X))
    for ph in R.PHRASES:
        y1, s0, e0, vs = R.render_phrase(ph, X, TT, FF0, R.bank())
        bt = np.arange(vs[0]["s"], vs[-1]["e"] + 0.005, 0.005)
        ins = np.array([any(v["s"] <= q <= v["e"] for v in vs) for q in bt])
        bd = R.envelope_db(X, 0.0, bt) - R.envelope_db(y1, s0, bt)
        bd = uf(bd[ins], 5); bd -= bd.max(); bt = bt[ins]
        yy, s0, e0, vs = R.render_phrase(ph, X, TT, FF0, R.bank(), (bt, bd))
        if cons:
            CN.POSES = R.render_phrase.poses; CN.ONSETS = R.render_phrase.onsets
            yy = yy + CN.layer(ph, s0, len(yy), X, M, R.Z, yy)
        rx = np.sqrt(np.mean(np.concatenate([X[int(v["s"] * SR): int(v["e"] * SR)] for v in vs]) ** 2))
        ry = np.sqrt(np.mean(np.concatenate([yy[int((v["s"] - s0) * SR): int((v["e"] - s0) * SR)] for v in vs]) ** 2))
        i0 = int(s0 * SR); y[i0: i0 + len(yy)] += yy[: len(y) - i0] * rx / ry
    return y


if __name__ == "__main__":
    st = json.loads((ROOT / "models/perc_state.json").read_text())
    z = load_state(st)
    OUT = _ARGS[0]
    y = render(z, st["tp"], cons=CONS_ON)
    np.save(OUT, y)
    print(f"wrote {OUT} (VTL_MOUTH={os.environ.get("VTL_MOUTH", "0")}, LAYER={int(CONS_ON)}), peak {np.abs(y).max():.3f}, finite {np.isfinite(y).all()}")
