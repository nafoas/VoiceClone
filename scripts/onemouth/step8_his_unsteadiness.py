"""His own unsteadiness, measured the way step8_irregular reads the model: per sound, Step 1's frame unsteadiness
per harmonic (the cycle-to-cycle part of his error bars, by band), and detrended jitter (%) and shimmer (dB) from his
cycle marks (Step 1's Praat marks) and each cycle's peak-to-peak level.

    python scripts/onemouth/step8_his_unsteadiness.py -> analysis/onemouth/step8_his_unsteadiness.json
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import clip as C  # noqa: E402
OUT = ROOT / "analysis/onemouth"
BANDS = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8001)]


def main():
    z = np.load(OUT / "step1_clip.npz")
    x, sr, _ = C.load()
    res = {}
    for si, (lab, a, b) in enumerate(C.SEGMENTS):
        js = np.where(z["seg"] == si)[0]
        if len(js) < 9:
            continue
        Kmin = int(min(z["K"][js]))
        f0 = float(np.median(z["f"][js]))
        vals = []
        for ph in range(3):
            sub = js[ph::3]
            if len(sub) < 3:
                continue
            L = 20 * np.log10(np.maximum(z["amp"][sub][:, :Kmin], 1e-30))
            Fl = z["floor"][sub][:, :Kmin]
            d2 = L[:-2] - 2 * L[1:-1] + L[2:]
            d2[Fl[:-2] | Fl[1:-1] | Fl[2:]] = np.nan
            vals.append(d2)
        d2 = np.vstack(vals)
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                sirr = np.nanmedian(np.abs(d2 - np.nanmedian(d2, 0)), 0) * 1.4826 / np.sqrt(6)
        n_ok = np.sum(np.isfinite(d2), 0)
        sirr = np.where(n_ok >= 3, sirr, np.nan)
        fk = np.arange(1, Kmin + 1) * f0
        by_band = {f"{lo}-{hi}": (float(np.nanmedian(sirr[(fk >= lo) & (fk < hi)])) if np.any(np.isfinite(sirr[(fk >= lo) & (fk < hi)])) else None)
                   for lo, hi in BANDS}
        mk = z["marks_praat"]; mk = mk[(mk >= a) & (mk <= b)]
        per = np.diff(mk)
        ok = (per > 0.5 / f0) & (per < 1.5 / f0)
        jit = shim = None
        if ok.sum() >= 5:
            p = per[ok]
            dT = p[:-2] - 2 * p[1:-1] + p[2:]
            jit = float(np.mean(np.abs(dT)) / np.sqrt(6) * np.sqrt(2) / np.mean(p) * 100)
            i0 = (mk * sr).astype(int)
            p2p = np.array([np.ptp(x[i0[i]:i0[i + 1]]) for i in range(len(i0) - 1)])[ok]
            dA = 20 * np.log10(np.maximum(p2p, 1e-12)); dA2 = dA[:-2] - 2 * dA[1:-1] + dA[2:]
            shim = float(np.mean(np.abs(dA2)) / np.sqrt(6) * np.sqrt(2))
        res[f"{si}_{lab}"] = dict(frames=int(len(js)), f0=f0, cycles=int(len(mk)), jitter_pct=jit, shimmer_dB=shim,
                                  frame_unsteadiness_db_by_band=by_band,
                                  frame_unsteadiness_db=[None if not np.isfinite(v) else float(v) for v in sirr])
        print(si, lab, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[f"{si}_{lab}"].items() if k not in ("frame_unsteadiness_db",)})
    (OUT / "step8_his_unsteadiness.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
