"""Isolating A/B (BUILD_RULES §0 rule 5): which part of a second nose fit makes the difference? Starts from nose A (FROMA,
default the night's fit3) and swaps in one group of nose B's values at a time (profile, length, lining, nostril,
recesses, isthmus); prints every murmur's held error (engine_nose2.py's measure) for each swap.
Env: FROMA, FROMB (jsons from engine_nose2.py with ISTH=1 NEXT=1), TUBES. Run from the repo root:
BUNSIZE=0.8 ISTH=1 NEXT=1 FROMB=out/footing/nose_n1only.json python scripts/footing/nose_swap.py"""
import os, sys, json
os.environ["ISTH"] = "1"; os.environ["NEXT"] = "1"
exec(open("scripts/footing/engine_nose2.py").read().split('if __name__ == "__main__":')[0])
xa = np.array(json.load(open(os.environ.get("FROMA", "models/candidates/night_nose_fit3.json")))["x"])
xb = np.array(json.load(open(os.environ["FROMB"]))["x"])
G = {"profile": [0, 1, 2, 3], "length": [4], "lining": [5], "nostril": [6], "recesses": [7, 8, 9], "isthmus": [10]}
show(xa, "A")
for g, ix in G.items():
    x = xa.copy(); x[ix] = xb[ix]; show(x, f"A with B's {g}")
show(xb, "B")
