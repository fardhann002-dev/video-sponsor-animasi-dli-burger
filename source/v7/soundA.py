"""Sound of "Siang atau Malam": the day side and the night side each have their own air, and they cross over with the line. usage: soundA.py out.wav"""
import sys; from snd import *; import wipe
T = wipe.END; N = int(T * SR); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); tg = np.arange(0, T, 1 / 240); p = np.array([wipe.line(t) for t in tg]); tq = np.arange(N) / SR; P = np.clip(np.interp(tq, tg, p), 0, 1)
side = lambda x, a, c: np.stack([x[:, 0] * np.sqrt(a * (1 - c)), x[:, 1] * np.sqrt(a * (1 + c))], 1) * 1.1
day = bed('4177', .2, 9.2, -25, 220, N) + .8 * bed('6676', 32, 11, -28, 250, N); night = bed('6688', .2, 10.6, -25, 200, N) + .7 * bed('6687', 3.5, 6.5, -28, 250, N)
def crickets(n):
    """night insects: short trills far away"""
    O = np.zeros((n, 2)); t = np.arange(n) / SR
    for f, r, d, pan, ph in ((4150, 31, .62, -.5, .0), (4520, 27, .9, .45, .3), (3880, 35, 1.27, .1, .7)): e = np.clip(np.sin(2 * np.pi * r * t), 0, 1) ** 2 * (((t / d + ph) % 1) < .42); e = gaussian_filter1d(e, 60); x = np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * 5 * t)) * e; O += np.stack([x * (1 - pan) / 2, x * (1 + pan) / 2], 1)
    return O
night = night + .010 * crickets(N); M[:N] += side(day, P, (P - 1) * .6) + side(night, 1 - P, P * .6)
v = gaussian_filter1d(np.abs(np.gradient(p, tg)), 4); E = np.interp(tq, tg, np.clip(np.log2(np.maximum(v, 1e-3) / .12) / 4.4, 0, 1)); FX[:N] += air(N, E, np.clip(P * 2 - 1, -.8, .8)) * .42
for a, b, to in wipe.LINE: add(FX, drop(.42, 112, 43), b - .42, .13); add(FX, tick(784 if to > .5 else 523 if to < .5 else 659, .3), b - .30, .05, .5 if to > .5 else -.5 if to < .5 else 0)
# real splashes at the moment you see them
add(M, clip('6673', 1.15, 2.0, -21, 160, .25, .5), 12.9); add(M, clip('6689', 3.3, 2.5, -18, 150, .25, .6), 15.9)
for t0, n, st, f in ((0, 5, .07, 392), (.1, 5, .07, 330), (23.3, 5, .07, 392), (23.5, 5, .07, 330), (23.9, 12, .045, 440), (24.9, 12, .035, 523)):
    for i in range(n): add(FX, tick(f * 2 ** (SC[i] / 12)), t0 + i * st, .07)
add(FX, shimmer(), 25.1, .04); room(FX); save(sys.argv[1], M + FX, T)
