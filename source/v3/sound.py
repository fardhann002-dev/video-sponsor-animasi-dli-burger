"""Sound for video 3: real footage audio (voices, water) + synthesised effects. No music. usage: sound.py out.wav"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
sys.path.insert(0, ROOT + '/v3'); import ramp
SR = 48000; T = 27.1; N = int(T * SR); rng = np.random.default_rng(5); M = np.zeros((N + SR * 3, 2)); FX = M.copy()
CUT = dict(s1=0, s2=3.4, s3=8.5, s4=10.7, s6=16.5, s7=20.3)
tt = lambda d: np.arange(int(d * SR)) / SR
def flt(x, kind, fc, o=2): return sosfilt(butter(o, np.array(fc) / (SR / 2), kind, output='sos'), x, axis=0)
def add(x, t, g=1, pan=0, bus=None):
    b = FX if bus is None else bus; i = int(t * SR); x = x[max(0, -i):]; i = max(i, 0); x = x[:len(b) - i] * g
    if x.ndim == 1: x = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414
    b[i:i + len(x)] += x
nz = lambda n: rng.standard_normal(n)
def whoosh(d, peak=.55, lo=350, hi=5200):
    t = tt(d); x = t / d; n = nz(len(t)); e = np.where(x < peak, (x / peak) ** 2.2, ((1 - x) / (1 - peak)) ** 1.4); c = np.where(x < peak, x / peak, (1 - x) / (1 - peak)); y = 0
    for k, (a, b) in enumerate(((lo, lo * 3), (lo * 3, hi * .5), (hi * .5, hi * 1.6))): y = y + flt(n, 'band', [a, min(b, 20000)]) * np.exp(-((c - k / 2) * 1.7) ** 2)
    return y * e
def hit(d=.9): t = tt(d); return .55 * np.sin(2 * np.pi * (44 * t + 70 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 5.5) + .5 * flt(nz(len(t)) * np.exp(-t * 26), 'low', 1400)
def ting(f=3100, d=.9): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k) for a, r, k, p in ((1, 1, 6, 0), (.6, 1.506, 9, 1), (.4, 2.29, 13, 2), (.25, 3.33, 20, 3))) * np.minimum(t * 1500, 1)
def click(): t = tt(.05); return flt(nz(len(t)) * np.exp(-t * 150), 'band', [900, 6500])
def pop(): t = tt(.09); return np.sin(2 * np.pi * (380 * t + 3000 * t * t)) * np.exp(-t * 42)
def splash(d=1.6):
    t = tt(d); n = nz(len(t)); x = flt(n, 'band', [600, 6500]) * np.exp(-t * 4.5) * np.minimum(t * 60, 1) + flt(n, 'low', 450) * np.exp(-t * 8) * 1.4
    for _ in range(24): s = rng.uniform(.1, d * .7); k = int(s * SR); q = tt(.07); b = np.sin(2 * np.pi * (rng.uniform(450, 1200) * q + 3200 * q * q)) * np.exp(-q * 50) * rng.uniform(.05, .2); x[k:k + len(b)] += b[:len(x) - k]
    return x
def glass():
    t = tt(1.5); x = flt(nz(len(t)) * np.exp(-t * 22), 'high', 2200) * 1.3
    for _ in range(70): s = rng.exponential(.16); k = int(min(s, 1.1) * SR); q = tt(.22); b = np.sin(2 * np.pi * rng.uniform(2600, 9500) * q) * np.exp(-q * rng.uniform(22, 70)) * rng.uniform(.04, .22) * np.exp(-s * 1.8); x[k:k + len(b)] += b[:len(x) - k]
    return x
def clip(f, a, d, db, hp=120, fi=.05, fo=.15, lp=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', ROOT + '/vid/' + f, '-vn', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.int16).reshape(-1, 2) / 32768.; x = flt(x, 'high', hp); x = flt(x, 'low', lp) if lp else x
    x = x * 10 ** (db / 20) / (np.sqrt((x ** 2).mean()) + 1e-6); n = len(x); i, o = int(fi * SR), int(fo * SR); e = np.ones(n); e[:i] = np.sin(np.linspace(0, np.pi / 2, i)); e[n - o:] = np.cos(np.linspace(0, np.pi / 2, o)); return x * e[:, None]
A = lambda t, *a, **k: add(clip(*a, **k), t, bus=M)
# --- footage: water, crowd, the real voices
A(0, 'dl2/IMG_4247.MOV', 18.9, .95, -25)
A(1.15, 'dl2/IMG_4247.MOV', 30.2, 2.75, -20, fi=.25, fo=.5)
A(3.55, 'dl2/IMG_6676.MOV', 31, 6.9, -29, hp=200, fi=.4, fo=.4)
A(10.55, 'dl2/IMG_4203.MOV', 17.95, 2.05, -22, fi=.1, fo=.12)                  # "wow ..."
A(12.84, 'dl2/IMG_4203.MOV', 20.92, 1.6, -13, hp=170, fi=.05, fo=.2)                # "lima puluh ribu bonus!"
A(14.2, 'dl2/IMG_6676.MOV', 36, 2.6, -31, hp=200, fi=.4, fo=.5)
A(16.3, 'dl2/IMG_6704.MOV', 22.2, 4.2, -29, hp=200, fi=.4, fo=.4)
A(20.32, 'dl2/IMG_6705.MOV', 3.35, 2.45, -17.5, hp=150, fi=.06, fo=.12)        # "ikan albino guys, jackpot lima puluh ribu"
for k in range(3): A(22.5 + k * 1.75, 'clips/g.mov', 3.1, 1.87, -27, hp=250, fi=.3, fo=.3)
# --- air rush that follows every speed ramp
for n, c in CUT.items():
    s = ramp.SH[n]; tm = np.arange(0, s['dur'], 1 / 60); v = np.array([ramp.speed(s['keys'], t) for t in tm]); a = np.clip(np.log2(v / 2.2) / 3.2, 0, 1); q = tt(s['dur']); e = np.interp(q, tm, a); w = nz(len(q))
    y = flt(w, 'band', [250, 900]) * e * (1 - .5 * e) + flt(w, 'band', [900, 3600]) * e ** 2 + flt(w, 'band', [3600, 9000]) * e ** 3 * .6; add(y * (1 + .25 * np.sin(2 * np.pi * 11 * q)), c, .26)
# --- landings in slow motion
for t, g in ((1.42, .55), (4.65, .3), (7.25, .35), (8.82, .8), (12.72, .9), (17.6, .35), (19.3, .4), (14.56, .55), (16.42, .5), (23.16, .6), (3.22, .45)): add(hit(), t, g * .75)
# --- transitions
add(whoosh(.85, .75), 2.5, .30, -.3); add(ting(2750, 1.3), 3.2, .10); add(whoosh(.75, .8, 250), 3.42, .42)                 # logo portal
add(whoosh(1.0, .45, 220), 8.0, .42, .2); add(ting(3000, .8), 8.46, .05)                                                     # cube
add(whoosh(.9, .4, 300), 10.2, .26)
for k in range(45): d = (k + rng.random()) / 45; add(click(), 10.3 + .72 * d, .15 + .16 * np.sin(np.pi * d), rng.uniform(-.7, .7))  # tiles
for k in range(22): add(ting(rng.uniform(2500, 4300), .5), 12.72 + rng.exponential(.20), rng.uniform(.02, .055), rng.uniform(-.7, .7))   # jackpot coins
add(whoosh(.85, .6, 250), 13.55, .34, -.2); add(ting(2750, 1.2), 14.3, .07); add(whoosh(.8, .85, 200), 15.72, .50)                       # wall, dive
add(whoosh(.62, .92, 300), 19.46, .42, .4); add(glass(), 20.07, .42); add(hit(), 20.07, .95)                                             # glass
add(whoosh(.85, .5, 250), 22.15, .40); add(ting(2750, 1.6), 22.95, .11); add(whoosh(.9, .5, 400), 24.45, .10); add(ting(2750, 1.5), 25.35, .05)
add(splash(), 9.86, .34); add(splash(1.3), 1.45, .16)
for t in (4.70, 4.98, 7.2, 11.14, 14.36, 17.05, 19.04, 20.9, 23.68, 23.82, 24.08): add(pop(), t, .16)
add(hit(.5), 17.42, .3); add(hit(.5), 21.16, .4); add(ting(3100, .7), 21.18, .05); add(ting(3500, .8), 21.26, .05); add(hit(.5), 7.42, .35)
# --- small room, effects step back while people talk
q = tt(.8); ir = flt(nz(len(q)) * np.exp(-q * 8), 'band', [300, 6000]); ir /= np.sqrt((ir ** 2).sum())
for c in (0, 1): FX[:, c] += .10 * fftconvolve(FX[:, c], ir)[:len(FX)]
env = np.ones(len(FX)); tx = np.arange(len(FX)) / SR
for a, b, k in ((12.92, 14.05, .55), (20.55, 22.5, .68)): env -= k * np.clip((tx - a + .08) / .08, 0, 1) * np.clip((b - tx) / .15, 0, 1)
sn = lambda a, b: [20 * np.log10(np.sqrt((flt(x[int(a * SR):int(b * SR)], 'band', [300, 3500]) ** 2).mean())) for x in (M, FX * env[:, None])]; print('voice / effects dB', *(np.round(sn(a, b), 1) for a, b in ((12.95, 13.9), (20.6, 22.4))))
O = (M + FX * env[:, None])[:N]; f = int(.45 * SR); O[-f:] *= np.linspace(1, 0, f)[:, None]; O = np.tanh(O * 1.05); O *= min(1, .85 / np.abs(O).max())
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O * 32767).astype(np.int16).tobytes()); w.close()
r = [20 * np.log10(np.sqrt((O[int(t * SR):int((t + .5) * SR)] ** 2).mean()) + 1e-6) for t in np.arange(0, T - .4, .5)]; print('peak %.2f nan %s' % (np.abs(O).max(), np.isnan(O).any())); print(' '.join('%.0f' % x for x in r))
