"""Sound: the air follows the real camera speed curve, water slows down with the picture, real voices stay at normal speed. No music. usage: sound.py out.wav"""
import os, sys, subprocess, wave, numpy as np
OUT = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/v5')
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.ndimage import gaussian_filter1d
import edit; from edit import CL, BEAT, END
SR = 48000; T = END * BEAT; N = int(T * SR); rng = np.random.default_rng(4); M = np.zeros((N + SR * 3, 2)); FX = M.copy()
tt = lambda d: np.arange(int(d * SR)) / SR
nz = lambda n: rng.standard_normal(n)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
def flt(x, kind, fc, o=2): return sosfilt(butter(o, np.array(fc) / (SR / 2), kind, output='sos'), x, axis=0)
def add(x, t, g=1, bus=None):
    b = FX if bus is None else bus; i = int(t * SR); x = x[max(0, -i):]; i = max(i, 0); x = x[:len(b) - i] * g; b[i:i + len(x)] += x if x.ndim == 2 else np.stack([x, x], 1)
def raw(f, a, d, hp):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(a, 0):.3f}', '-t', f'{d:.3f}', '-i', f'{ROOT}/vid/dl2/IMG_{f}.MOV', '-vn', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; return flt(np.frombuffer(r, np.int16).reshape(-1, 2) / 32768., 'high', hp)
def edge(x, fi, fo): n = len(x); i, o = int(fi * SR), int(fo * SR); e = np.ones(n); e[:i] = np.sin(np.linspace(0, np.pi / 2, i)); e[n - o:] = np.cos(np.linspace(0, np.pi / 2, o)); return x * e[:, None]
def lvl(x, d): return x * 10 ** (d / 20) / (np.sqrt((x ** 2).mean()) + 1e-6)
def clip(f, a, d, g, hp=130, fi=.05, fo=.12): return edge(lvl(raw(f, a, d, hp), g), fi, fo)
# --- speed of everything on screen (screen widths per second), 240 times a second
tg = np.arange(0, T, 1 / 240); v = np.zeros(len(tg)); dirx = v.copy()
for i, t in enumerate(tg):
    b = min(t / BEAT, END - .01); c = edit.on(b); h = .002 / BEAT; b0, b1 = max(b - h, c.a), min(b + h, c.b); q = ((c.at(b1)[1] - c.at(b0)[1]) @ edit.CR) / 1080 / ((b1 - b0) * BEAT); s = abs(c.at(b1)[0] - c.at(b0)[0]) / ((b1 - b0) * BEAT); v[i] = np.hypot(*q).mean() + .22 * max(s - 1, 0); dirx[i] = q[0].mean()
v = gaussian_filter1d(v, 4); e = np.clip(np.log2(np.maximum(v, 1e-3) / .30) / 4.6, 0, 1); pan = gaussian_filter1d(np.clip(dirx / 9, -.6, .6), 8); q = np.arange(N) / SR; E = np.interp(q, tg, e); PN = np.interp(q, tg, pan); n = nz(N)
air = flt(n, 'band', [180, 620]) * E ** 1.6 * (1 - .45 * E) + flt(n, 'band', [620, 2400]) * E ** 2.6 + flt(n, 'band', [2400, 9500]) * E ** 4.2 * .8
FX[:N] += np.stack([air * np.sqrt((1 - PN) / 2), air * np.sqrt((1 + PN) / 2)], 1) * 1.414 * .5
# --- every landing: a soft low drop on the beat, deeper when the slow motion is longer
K = [(k[0], c) for c in CL for k in c.k]; B = [k[0] for k in K] + [END]
def drop(d, f0, f1): t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 13); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2 / d) * np.minimum(t * 220, 1)
for j, (b, c) in enumerate(K): L = B[j + 1] - b; add(drop(.34 + .16 * min(L, 2.5), 118, 41) + .16 * flt(nz(int(.34 * SR) + int(.16 * min(L, 2.5) * SR) + 2)[:len(drop(.34 + .16 * min(L, 2.5), 118, 41))], 'low', 900) * np.exp(-tt(.34 + .16 * min(L, 2.5)) * 40), b * BEAT - .10, .15 + .07 * min(L, 2) / 2)
# --- water and crowd, slowed with the picture (never below 0.55x so it stays recognisable)
for name, g, hp in (('4246', -17, 110), ('6648', -18, 110), ('6673', -20, 140), ('6689', -19, 140), ('6676', -27, 220), ('4194', -29, 220), ('6699', -29, 220)):
    c = next(x for x in CL if x.name == name); a, z = max(c.a, 0) * BEAT, c.b * BEAT; t = np.arange(int((z - a + .44) * SR)) / SR + a - .22; s = np.interp(t / BEAT, c.t, c.src); r = np.clip(np.abs(np.gradient(s) * SR), .55, 2.2); r = gaussian_filter1d(r[::200], 6).repeat(200)[:len(t)]; r = np.pad(r, (0, len(t) - len(r)), 'edge'); m = int((c.k[0][0] * BEAT - t[0]) * SR); p = np.cumsum(r) / SR; p = p - p[min(m, len(p) - 1)] + c.k[0][1]; p -= min(p[0], 0); x = raw(name, p[0], p[-1] - p[0] + .3, hp); w = (p - p[0]) * SR; w = np.minimum(w, len(x) - 2); y = np.stack([np.interp(w, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1); add(edge(lvl(y, g), .40, .40), t[0], bus=M)
VO = [(33.2 * BEAT, '4203', 20.92, 1.95, -13.5, 170), (53.0 * BEAT, '6705', 3.0, 2.72, -15, 150)]
for t, f, a, d, g, hp in VO: add(clip(f, a, d, g, hp, .06, .22), t, bus=M)                       # "lima puluh ribu bonus!" / "ikan albino guys, jackpot lima puluh ribu"
add(clip('6704', 28.4, 4.0, -26, 200, .6, 1.0), 58.8 * BEAT, bus=M)
# --- 3D words: a soft wooden tick per letter as it settles, a small shimmer when the light passes over
SC = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
def tick(f, d=.22): t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 40)) * np.exp(-t * 26) * np.minimum(t * 900, 1)
def shimmer(d=1.1): t = tt(d); return sum(np.sin(2 * np.pi * f * t + k) * np.exp(-((t - .18 - k * .07) / .22) ** 2) for k, f in enumerate((2093, 2637, 3136, 3951))) / 4
WORDS = dict(tebar=[(5, 0, .07, 392), (4, .28, .07, 523)], strike=[(7, .12, .06, 392)], jackpot=[(7, .15, .075, 440), (8, .6, .05, 660)], hari=[(5, 0, .08, 392)], end=[(11, 0, .045, 392), (5, .45, .10, 330)])
for w in edit.TEXT:
    t0 = w['a'] * BEAT
    for n_, o_, st, f0 in WORDS[w['id']]:
        for i in range(n_): add(tick(f0 * 2 ** (SC[i] / 12)) , t0 + o_ + i * st + .30, .085)
    if 'flip' in w:
        for i in range(5): add(tick(523 * 2 ** (-SC[4 - i] / 12)), (w['flip'] + .0) * BEAT + i * .11, .085)
    add(shimmer(), t0 + (2.2 if w['id'] == 'end' else 1.55), .045)
ir = flt(nz(int(.7 * SR)) * np.exp(-tt(.7)[:int(.7 * SR)] * 9), 'band', [250, 6000]); ir /= np.sqrt((ir ** 2).sum())
for c in (0, 1): FX[:, c] += .13 * fftconvolve(FX[:, c], ir)[:len(FX)]
env = np.ones(len(FX)); tx = np.arange(len(FX)) / SR
for t, f, a, d, g, hp in VO: env -= .5 * np.clip((tx - t + .1) / .12, 0, 1) * np.clip((t + d - tx) / .2, 0, 1); i, j = int(max(t, 0) * SR), int((t + d) * SR); print('voice %.1f  effects %.1f dB' % tuple(db(flt(x[i:j], 'band', [300, 3500])) for x in (M, FX * np.minimum(env, 1)[:, None])))
O = np.tanh((M + FX * env[:, None])[:N] * 1.05); O *= min(1, .85 / np.abs(O).max()); k = int(.35 * SR); O[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O * 32767).astype(np.int16).tobytes()); w.close()
np.save(os.path.dirname(OUT) + '/speed.npy', v); print('%.2f s peak %.2f nan %s | %s' % (T, np.abs(O).max(), np.isnan(O).any(), ' '.join('%.0f' % db(O[int(t * SR):int((t + .5) * SR)]) for t in np.arange(0, T - .1, .5))))
