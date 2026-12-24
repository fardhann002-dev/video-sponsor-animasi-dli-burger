"""Sound for video 4: real footage audio + air rushes and thumps on the beat. No music. usage: sound.py out.wav"""
import os, sys, subprocess, wave, numpy as np
OUT = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/v4')
from scipy.signal import butter, sosfilt, fftconvolve
import edit; from cells import C
SR = 48000; T = edit.N / 30; N = int(T * SR); rng = np.random.default_rng(9); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); H = [h / 30 for h in edit.hit]
tt = lambda d: np.arange(int(d * SR)) / SR
nz = lambda n: rng.standard_normal(n)
def flt(x, kind, fc, o=2): return sosfilt(butter(o, np.array(fc) / (SR / 2), kind, output='sos'), x, axis=0)
def add(x, t, g=1, pan=0, bus=None):
    b = FX if bus is None else bus; i = int(t * SR); x = x[max(0, -i):]; i = max(i, 0); x = x[:len(b) - i] * g
    if x.ndim == 1:
        p = np.linspace(*pan, len(x)) if isinstance(pan, tuple) else pan; x = np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * 1.414
    b[i:i + len(x)] += x
def whoosh(d, peak, lo, hi):
    t = tt(d); x = t / d; n = nz(len(t)); up = x < peak; c = np.where(up, x / peak, (1 - x) / (1 - peak)); e = np.where(up, c ** 2.4, c ** 1.6); y = 0
    for k, (a, b) in enumerate(((lo, lo * 3), (lo * 3, hi * .5), (hi * .5, hi * 1.6))): y = y + flt(n, 'band', [a, min(b, 20000)]) * np.exp(-((c - k / 2) * 1.7) ** 2)
    return y * e
def thump(f=46, d=.45): t = tt(d); return .6 * np.sin(2 * np.pi * (f * t + 60 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 9) + .30 * flt(nz(len(t)) * np.exp(-t * 60), 'low', 2200)
def splash(d=1.0): t = tt(d); n = nz(len(t)); return flt(n, 'band', [700, 7000]) * np.exp(-t * 6) * np.minimum(t * 70, 1) + flt(n, 'low', 420) * np.exp(-t * 10) * 1.2
def clip(f, a, d, db, hp=130, fi=.04, fo=.12):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(a, 0):.3f}', '-t', f'{d:.3f}', '-i', f'{ROOT}/vid/dl2/IMG_{f}.MOV', '-vn', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    x = flt(np.frombuffer(r, np.int16).reshape(-1, 2) / 32768., 'high', hp); x = x * 10 ** (db / 20) / (np.sqrt((x ** 2).mean()) + 1e-6); n = len(x); i, o = int(fi * SR), int(fo * SR); e = np.ones(n); e[:i] = np.sin(np.linspace(0, np.pi / 2, i)); e[n - o:] = np.cos(np.linspace(0, np.pi / 2, o)); return x * e[:, None]
A = lambda t, *a, **k: add(clip(*a, **k), t, bus=M)
# --- real footage audio under every hold (louder where water splashes)
LOUD = {1: -19, 2: -17, 3: -18, 4: -17, 17: -19, 23: -20, 28: -19}; VOICE = (19, 20, 21, 32, 33, 34)
for i, c in enumerate(C):
    if i in VOICE: continue
    A(H[i] - .12, c[0][-4:], max(c[1] - .12, 0), H[i + 1] - H[i] + .16, LOUD.get(i, -27), hp=130 if i in LOUD else 220)
A(H[19], '4203', 19.0, .72, -24, hp=170); A(H[20] - .02, '4203', 20.92, 1.95, -13.5, hp=170, fo=.25)          # "lima puluh ribu bonus!"
A(H[32] - .10, '6705', 3.0, 2.72, -15.5, hp=150, fi=.06, fo=.15); A(H[34] + .4, '6704', 30.4, T - H[34] - .4, -27, hp=220, fi=.4, fo=.5)   # "ikan albino guys, jackpot lima puluh ribu"
# --- air: one rush per move, loudest at the hidden cut / the middle of the ramp
for i in range(1, len(C)):
    mv = C[i][4]; pan = {'L': (.7, -.7), 'R': (-.7, .7), 'match': (-.5, .5)}.get(mv, (-.25, .25) if i % 2 else (.25, -.25))
    if mv == 'ramp': n = edit.rlen(i) / 30; d = n + .16; add(whoosh(d, .52, 260 + 40 * (i % 4), 4200 + 500 * (i % 3)), H[i] - n * .5 - d * .52, .30, pan)
    else: d = .46 if mv != 'spin' else .56; add(whoosh(d, .55, 220 + 50 * (i % 3), 5600 + 600 * (i % 4)), H[i] - edit.rin(i) / 30 - d * .55, .46 if mv == 'spin' else .40, pan)
    add(thump(44 + 3 * (i % 3)), H[i] - .01, .50 if mv != 'ramp' else .34)
for i in (20, 33): add(whoosh(.34, .5, 300, 5200), H[i] + .5 - .19, .26); add(thump(46), H[i] + .5 - .01, .34)     # subject-lock pulses
add(thump(40, .7), H[34], .35); add(whoosh(.4, .95, 260, 6000), T - .36, .34); add(whoosh(.3, .05, 260, 5200), 0, .25)      # last rush runs into the first frame
add(splash(.8), H[4] - .02, .12); add(splash(.9), H[17], .10)
q = tt(.6); ir = flt(nz(len(q)) * np.exp(-q * 11), 'band', [300, 6000]); ir /= np.sqrt((ir ** 2).sum())
for c in (0, 1): FX[:, c] += .10 * fftconvolve(FX[:, c], ir)[:len(FX)]
env = np.ones(len(FX)); tx = np.arange(len(FX)) / SR; V = ((H[20], H[20] + 1.85, .40), (H[32] - .05, H[32] + 2.55, .45))
for a, b, k in V: env -= k * np.clip((tx - a + .08) / .08, 0, 1) * np.clip((b - tx) / .15, 0, 1)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
for a, b, _ in V: print('voice %.1f  effects %.1f dB' % tuple(db(flt(x[int(a * SR):int(b * SR)], 'band', [300, 3500])) for x in (M, FX * env[:, None])))
O = np.tanh((M + FX * env[:, None])[:N] * 1.05); O *= min(1, .85 / np.abs(O).max()); O[-240:] *= np.linspace(1, 0, 240)[:, None]
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O * 32767).astype(np.int16).tobytes()); w.close()
print('%.2f s peak %.2f nan %s | %s' % (T, np.abs(O).max(), np.isnan(O).any(), ' '.join('%.0f' % db(O[int(t * SR):int((t + .5) * SR)]) for t in np.arange(0, T - .1, .5))))
