"""Does the Consonant Hardness Scale agree with Da Boss's ear? Every verdict in reference/archive/ear_verdicts.json
(which piece he heard as more "L" / less distinct) is checked against the scale (version 2: hardness.Hardness.ear).
The pieces are cut out of the archived listening files (phrase 1, "Nannarmunis": every listening file plays, per
phrase, his clip then each piece, 0.6 s apart) and put back at his clip's times.

    python scripts/listen/hardness_ear_check.py        -> table, agreement per verdict, the range of W_EAR that agrees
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
from hardness import W_EAR, Hardness, labelled  # noqa: E402

SR, GAP = 48000, 0.6


def cut(file, piece, X):
    """Piece number `piece` (1 = his clip) of phrase 1 in an archived listening file, at his clip's times."""
    y, sr = sf.read(ROOT / "reference/archive" / file); y = y.mean(1) if y.ndim > 1 else y; assert sr == SR
    a, b = PHRASES[0][0][1] - 0.02, PHRASES[0][-1][2] + 0.03; i0, L = int(a * SR), int(b * SR) - int(a * SR)
    step = L + int(GAP * SR)
    if np.corrcoef(y[:L], X[i0: i0 + L])[0, 1] < 0.999:
        raise ValueError(f"{file}: its first piece is not his clip (layout differs)")
    out = np.zeros(len(X)); out[i0: i0 + L] = y[(piece - 1) * step: (piece - 1) * step + L]; return out


def main():
    X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
    led = json.load(open(ROOT / "reference/archive/ear_verdicts.json"))
    H = Hardness(X, SR, labelled()); D = Diction(PHRASES)
    js, br = {}, {}
    for name, (file, piece) in led["pieces"].items():
        y = cut(file, piece, X); P = D.probs(y)
        js[name] = {f"{H.lab[k][0]}@{H.lab[k][1]:.2f}": D.js(P, H.lab[k][1], H.lab[k][2]) for k in H.cons}
        br[name] = H.bright(y)
    tot = lambda n, w: sum(H.ear(js[n], br[n], w).values())
    print(f"{'piece':22}{'scale':>8}{'heard':>8}{'bright':>8}   (lower = more like his; W_EAR {W_EAR})")
    for n in led["pieces"]:
        print(f"{n:22}{tot(n, W_EAR):8.3f}{sum(js[n].values()):8.3f}{sum(br[n].values()):8.1f}")
    bad = 0
    for v in led["verdicts"]:
        ok = tot(v["worse"], W_EAR) > tot(v["better"], W_EAR); bad += not ok
        print(f"  {'agrees' if ok else 'DISAGREES':9} {v['worse']} worse than {v['better']} ({v['date']}: {v['said'][:60]})")
    ws = [w for w in np.geomspace(1e-4, 10, 1000) if all(tot(v["worse"], w) > tot(v["better"], w) for v in led["verdicts"])]
    print(f"W_EAR agreeing with every verdict: " + (f"{min(ws):.4f} - {max(ws):.4f} (middle {np.sqrt(min(ws) * max(ws)):.4f})" if ws else "none"))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
