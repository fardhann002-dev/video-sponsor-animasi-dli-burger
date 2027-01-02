"""Finds every bass hit ("jedug") and every clap/vocal stab of a song. usage: hits.py song48k.wav bpm firstBeat seconds out.json"""
import sys, json, wave, numpy as np
from scipy.signal import butter, sosfiltfilt
f, bpm, b0, L, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; w = wave.open(f); sr = 48000; x = np.frombuffer(w.readframes(int(L * sr)), np.int16).reshape(-1, 2).mean(1) / 32768.
def on(band, gap, thr, H=240):
    y = sosfiltfilt(butter(3, np.array(band) / (sr / 2), 'band', output='sos'), x); e = np.sqrt(np.add.reduceat(y ** 2, np.arange(0, len(y), H)) / H); e = np.convolve(e, np.hanning(7) / 3, 'same'); d = np.maximum(e[4:] - e[:-4], 0); r = np.sort(d)[-len(d) // 60:].mean(); g = int(gap * sr / H); return [(i * H / sr + .010, float(min(d[i] / r, 1.5))) for i in range(g, len(d) - g) if d[i] == d[i - g:i + g + 1].max() and d[i] > thr * r]
J = dict(low=on((35, 130), .11, .30), mid=on((900, 7000), .11, .45)); json.dump(J, open(out, 'w'))
P = 60 / bpm
for k in J: print(k, len(J[k]), ' '.join('%.2f(%.1f)' % ((t - b0) / P, s) for t, s in J[k]))
