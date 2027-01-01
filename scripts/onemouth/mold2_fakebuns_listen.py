"""Round 1 (p2r1) fake buns as the gel hears them, after his ũ: reference/archive/mold2_fake_buns.wav (run from the repository root)."""
import os, sys, zlib
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
import numpy as np
sys.path.insert(0,"scripts/onemouth"); sys.path.insert(0,".")
import mold_box as B, mold_gel as G, mold_train as TR, mold_texture as T
from scipy.io import wavfile
tag="p2r1"; files=sorted((B.SCR/tag).glob("b*.npz"))
u=np.random.default_rng(zlib.crc32(tag.encode())).random(1500)
fk=[f for f in files if u[int(f.stem[1:])] < TR.FAKE]
print(len(files),"batches so far,",len(fk),"held back as fakes")
pick=[]
for f in fk:
    z=np.load(f); v=z["views"].astype(np.float32); good=np.flatnonzero(z["ok"] & np.all(np.isfinite(v),1))
    if len(good): pick.append((f, int(good[0])))
    if len(pick)==3: break
sr=48000; gap=np.zeros(int(0.5*sr)); out=[T.his_span()]; info=[]
for f,j in pick:
    z=np.load(f); i=int(f.stem[1:]); seeds=[21*1000003+i*97+q for q in range(len(z["ok"]))]
    th=z["theta"][j]; tb=B.Tube(np.asarray(th[B.I_TUBE],float),2)
    p,t_a,sw=B.render(tb,np.asarray(th,float),seed=int(seeds[j]))
    hs=[None]*len(z["ok"]); hs[j]=p
    y=G.chain(hs,t_a,seed=int(seeds[0])+99991)[j]
    out.append(y); v=dict(zip(B.NAMES,th))
    import mold_views as MV; vv=MV.views(y)
    info.append((f.name,j, round(1/(vv["levels"][-3]*4e-3)) if vv is not None else None, round(float(np.exp(v["ln_size"])),2)))
print(info)
ref=np.max(np.abs(out[0]))
seq=[]
for y in out:
    y=np.asarray(y,float); seq+= [y/ (np.max(np.abs(y))+1e-12)*0.5, gap]
os.makedirs("reference/archive",exist_ok=True)
wavfile.write("reference/archive/mold2_fake_buns.wav",sr,(np.concatenate(seq)*32767).astype(np.int16))
print("written")
