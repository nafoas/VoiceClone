"""Does the Consonant Hardness Scale agree with Da Boss's ear? Every verdict in reference/archive/ear_verdicts.json
(which piece he heard as more "L" / less distinct) is checked against the scale (version 2: hardness.Hardness.ear).
The pieces are cut out of the archived listening files (phrase 1, "Nannarmunis": every listening file plays, per
phrase, his clip then each piece, 0.6 s apart) and put back at his clip's times.

    python scripts/listen/hardness_ear_check.py        -> table, agreement per verdict, the range of W_EAR that agrees
    python scripts/listen/hardness_ear_check.py --grid -> also where (W_EAR, V_MOVE) agrees (version 3 candidate)
A verdict on a short cut lists the consonants he heard ("only") and what he heard of the phrase ("span", seconds,
inside the cut's fades); a piece numbered 0 is a whole render kept in the archive.
Exit status 1 if the scale disagrees with any verdict: then the scale is fixed before it judges anything again.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts/listen"))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402

from build_catalogue import PHRASES  # noqa: E402
from diction import Diction  # noqa: E402
from hardness import V_MOVE, W_EAR, Hardness, labelled  # noqa: E402

SR, GAP = 48000, 0.6


def cut(file, piece, X):
    """Piece number `piece` (1 = his clip) of phrase 1 in an archived listening file, at his clip's times.
    piece 0: the file is itself a whole render on his clip's timeline (kept for a verdict on a short cut of it)."""
    y, sr = sf.read(ROOT / "reference/archive" / file); y = y.mean(1) if y.ndim > 1 else y; assert sr == SR
    if piece == 0:
        return np.r_[y, np.zeros(max(0, len(X) - len(y)))][: len(X)]
    a, b = PHRASES[0][0][1] - 0.02, PHRASES[0][-1][2] + 0.03; i0, L = int(a * SR), int(b * SR) - int(a * SR)
    step = L + int(GAP * SR)
    if np.corrcoef(y[:L], X[i0: i0 + L])[0, 1] < 0.999:
        raise ValueError(f"{file}: its first piece is not his clip (layout differs)")
    out = np.zeros(len(X)); out[i0: i0 + L] = y[(piece - 1) * step: (piece - 1) * step + L]; return out


def main():
    X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
    led = json.load(open(ROOT / "reference/archive/ear_verdicts.json"))
    H = Hardness(X, SR, labelled()); D = Diction(PHRASES)
    js, br, mv, ys = {}, {}, {}, {}
    for name, (file, piece) in led["pieces"].items():
        y = ys[name] = cut(file, piece, X); P = D.probs(y)
        js[name] = {f"{H.lab[k][0]}@{H.lab[k][1]:.2f}": D.js(P, H.lab[k][1], H.lab[k][2]) for k in H.cons}
        br[name] = H.bright(y); mv[name, None] = H.move(y)
    for v in led["verdicts"]:   # a verdict on a short cut: the vowel's movement only where he heard it
        if "span" in v:
            for n in (v["worse"], v["better"]):
                mv[n, v["span"][1]] = H.move(ys[n], until=v["span"][1])
    def tot(n, w, v=V_MOVE, q=None):   # a verdict on a short cut ("only", "span") counts only what he heard
        only, until = (q or {}).get("only"), (q or {}).get("span", [None, None])[1]
        e = H.ear(js[n], br[n], w, mv[n, until], v); return sum(x for k, x in e.items() if only is None or k in only)
    agree = lambda v_, w, vm: tot(v_["worse"], w, vm, v_) > tot(v_["better"], w, vm, v_)
    print(f"{'piece':22}{'scale':>8}{'heard':>8}{'bright':>8}{'move':>8}   (lower = more like his; W_EAR {W_EAR}, V_MOVE {V_MOVE})")
    for n in led["pieces"]:
        print(f"{n:22}{tot(n, W_EAR):8.3f}{sum(js[n].values()):8.3f}{sum(br[n].values()):8.1f}{sum(mv[n, None].values()):8.2f}")
    bad = 0
    for v in led["verdicts"]:
        ok = agree(v, W_EAR, V_MOVE); bad += not ok
        o = v.get("only"); e1 = tot(v["worse"], W_EAR, V_MOVE, v); e2 = tot(v["better"], W_EAR, V_MOVE, v)
        print(f"  {'agrees' if ok else 'DISAGREES':9} {v['worse']} worse than {v['better']} ({e1:.3f} vs {e2:.3f}"
              + (f", only {', '.join(o)}" if o else "") + f"; {v['date']}: {v['said'][:50]})")
    ws = [w for w in np.geomspace(1e-4, 10, 400) if all(agree(v, w, V_MOVE) for v in led["verdicts"])]
    print(f"W_EAR agreeing with every verdict (V_MOVE {V_MOVE}): " + (f"{min(ws):.4f} - {max(ws):.4f} (middle {np.sqrt(min(ws) * max(ws)):.4f})" if ws else "none"))
    if "--grid" in sys.argv:   # where in (W_EAR, V_MOVE) the scale agrees with every verdict (and with all but one)
        wg, vg = np.geomspace(1e-3, 0.2, 80), np.r_[0, np.geomspace(1e-3, 2, 120)]
        for skip in [None] + list(range(len(led["verdicts"]))):
            vv = [v for i, v in enumerate(led["verdicts"]) if i != skip]
            G = [(w, vm) for w in wg for vm in vg if all(agree(v, w, vm) for v in vv)]
            if skip is not None and not G:
                continue
            lbl = "every verdict" if skip is None else f"all but {led['verdicts'][skip]['worse']} > {led['verdicts'][skip]['better']}"
            msg = f"{len(G)} grid points" + (f"; W_EAR {min(g[0] for g in G):.4f}-{max(g[0] for g in G):.4f}, V_MOVE {min(g[1] for g in G):.4f}-{max(g[1] for g in G):.4f}" if G else "")
            near = [g[1] for g in G if abs(np.log(g[0] / W_EAR)) < 0.06]
            print(f"(W_EAR, V_MOVE) agreeing with {lbl}: {msg}" + (f"; at W_EAR {W_EAR}: V_MOVE {min(near):.4f}-{max(near):.4f}" if near else ""))
        for n in led["pieces"]:
            print(f"   move per consonant, {n}: " + "  ".join(f"{k} {x:.2f}" for k, x in mv[n, None].items() if x))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
