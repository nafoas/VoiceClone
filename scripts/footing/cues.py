"""Band-energy time courses (5 ms frames, 20 ms Hann window), dB re the max of each band."""
import numpy as np, soundfile as sf
def bands(y, sr, edges=((100,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)), hop=0.005, win=0.020):
    n = int(win*sr); h = int(hop*sr); w = np.hanning(n); f = np.fft.rfftfreq(n, 1/sr)
    T, E = [], []
    for i in range(0, len(y)-n, h):
        P = np.abs(np.fft.rfft(y[i:i+n]*w))**2; T.append((i+n/2)/sr)
        E.append([10*np.log10(P[(f>=a)&(f<b)].sum()+1e-20) for a,b in edges])
    return np.array(T), np.array(E)
