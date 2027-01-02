"""Sound tools shared by both videos: real sound from the pond, soft moving air and, if asked, the song (not in the repo: it belongs to its maker)."""
import os, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; rng = np.random.default_rng(4)
tt = lambda d: np.arange(int(d * SR)) / SR
nz = lambda n: rng.standard_normal(n)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
def flt(x, kind, fc, o=2): return sosfilt(butter(o, np.array(fc) / (SR / 2), kind, output='sos'), x, axis=0)
def add(b, x, t, g=1, pan=0.):
    i = int(t * SR); x = x[max(0, -i):]; i = max(i, 0); x = x[:len(b) - i] * g; b[i:i + len(x)] += x if x.ndim == 2 else np.stack([x * np.sqrt(1 - pan), x * np.sqrt(1 + pan)], 1)
def raw(f, a, d, hp):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(a, 0):.3f}', '-t', f'{d:.3f}', '-i', f'{ROOT}/vid/dl2/IMG_{f}.MOV', '-vn', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; return flt(np.frombuffer(r, np.int16).reshape(-1, 2) / 32768., 'high', hp)
def edge(x, fi, fo): n = len(x); i, o = int(fi * SR), int(fo * SR); e = np.ones(n); e[:i] = np.sin(np.linspace(0, np.pi / 2, i)); e[n - o:] = np.cos(np.linspace(0, np.pi / 2, o)); return x * e[:, None]
def lvl(x, d): return x * 10 ** (d / 20) / (np.sqrt((x ** 2).mean()) + 1e-6)
def clip(f, a, d, g, hp=130, fi=.05, fo=.12): return edge(lvl(raw(f, a, d, hp), g), fi, fo)
def bed(f, a, d, g, hp, n):
    """a quiet stretch of real sound, repeated with long soft overlaps until it is n samples long"""
    x = clip(f, a, d, g, hp, 1.2, 1.2); O = np.zeros((n + len(x), 2)); s = len(x) - int(1.2 * SR)
    for i in range(0, n, s): O[i:i + len(x)] += x
    return O[int(.6 * SR):][:n]
def drop(d, f0, f1): t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 13); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2 / d) * np.minimum(t * 220, 1)
SC = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31]
def tick(f, d=.22): t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 40)) * np.exp(-t * 26) * np.minimum(t * 900, 1)
def shimmer(d=1.1): t = tt(d); return sum(np.sin(2 * np.pi * f * t + k) * np.exp(-((t - .18 - k * .07) / .22) ** 2) for k, f in enumerate((2093, 2637, 3136, 3951))) / 4
def air(n, E, PN):
    """soft moving air: louder and brighter with speed E (0..1), placed left or right by PN (-1..1)"""
    w = nz(n); a = flt(w, 'band', [180, 620]) * E ** 1.6 * (1 - .45 * E) + flt(w, 'band', [620, 2400]) * E ** 2.6 + flt(w, 'band', [2400, 9500]) * E ** 4.2 * .8; return np.stack([a * np.sqrt((1 - PN) / 2), a * np.sqrt((1 + PN) / 2)], 1) * 1.414
def room(FX, g=.13):
    ir = flt(nz(int(.7 * SR)) * np.exp(-tt(.7)[:int(.7 * SR)] * 9), 'band', [250, 6000]); ir /= np.sqrt((ir ** 2).sum())
    for c in (0, 1): FX[:, c] += g * fftconvolve(FX[:, c], ir)[:len(FX)]
def duck(FX, V, by=.5):
    e = np.ones(len(FX)); t = np.arange(len(FX)) / SR
    for a, d in V: e -= by * np.clip((t - a + .1) / .12, 0, 1) * np.clip((a + d - t) / .2, 0, 1)
    return FX * e[:, None]
def song(path, T, N, V=(), g=-15.5, by=.45, fade=1.3, off=0.):
    """the song from second off (0 = its very start, so it also fits when the sound is picked inside TikTok), a little lower under the real voices V"""
    w = wave.open(path); w.setpos(int(off * SR)); x = np.frombuffer(w.readframes(int((T + 1) * SR)), np.int16).reshape(-1, 2) / 32768.; x = lvl(x, g); O = np.zeros((N, 2)); n = min(len(x), int(T * SR)); O[:n] = x[:n]; k = int(fade * SR); O[int(T * SR) - k:int(T * SR)] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; return duck(O, V, by)
def save(OUT, X, T):
    O = np.tanh(X[:int(T * SR)] * 1.05); O *= min(1, .85 / np.abs(O).max()); k = int(.45 * SR); O[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O * 32767).astype(np.int16).tobytes()); w.close()
    print('%.2f s peak %.2f nan %s | half-second levels %s' % (T, np.abs(O).max(), np.isnan(O).any(), ' '.join('%.0f' % db(O[int(t * SR):int((t + .5) * SR)]) for t in np.arange(0, T - .1, .5))))
