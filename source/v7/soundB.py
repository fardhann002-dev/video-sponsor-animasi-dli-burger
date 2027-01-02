"""Sound of "Narik Ikan": water slows down with the picture, real voices stay at normal speed. usage: soundB.py out.wav"""
import sys; from snd import *; import ramp; from ramp import CL, BEAT, END
T = END * BEAT; N = int(T * SR); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); tg = np.arange(0, T, 1 / 240); v = np.zeros(len(tg)); dx = v.copy()
for i, t in enumerate(tg): b = min(t / BEAT, END - .01); c = ramp.on(b); h = .002 / BEAT; b0, b1 = max(b - h, c.a), min(b + h, c.b); q = ((c.at(b1)[1] - c.at(b0)[1]) @ ramp.CR) / 1080 / ((b1 - b0) * BEAT); s = abs(c.at(b1)[0] - c.at(b0)[0]) / ((b1 - b0) * BEAT); v[i] = np.hypot(*q).mean() + .22 * max(s - 1, 0); dx[i] = q[0].mean()
v = gaussian_filter1d(v, 4); tq = np.arange(N) / SR; E = np.interp(tq, tg, np.clip(np.log2(np.maximum(v, 1e-3) / .30) / 4.6, 0, 1)); PN = np.interp(tq, tg, gaussian_filter1d(np.clip(dx / 9, -.6, .6), 8)); FX[:N] += air(N, E, PN) * .5
K = [k[0] for c in CL for k in c.k]; B = K[1:] + [END]
for b, e in zip(K, B): L = e - b; add(FX, drop(.34 + .16 * min(L, 2.5), 118, 41), b * BEAT - .10, .15 + .07 * min(L, 2) / 2)
for name, g, hp in (('burst', -19, 110), ('surface', -19, 110), ('lift', -22, 130), ('pull', -23, 170), ('laugh', -26, 200), ('up', -26, 200), ('end', -28, 220)):
    c = next(x for x in CL if x.id == name); a, z = max(c.a, 0) * BEAT, c.b * BEAT; t = np.arange(int((z - a + .44) * SR)) / SR + a - .22; s = np.interp(t / BEAT, c.t, c.src); r = np.clip(np.abs(np.gradient(s) * SR), .55, 2.2); r = gaussian_filter1d(r[::200], 6).repeat(200)[:len(t)]; r = np.pad(r, (0, len(t) - len(r)), 'edge'); m = int((c.k[0][0] * BEAT - t[0]) * SR); P = np.cumsum(r) / SR; P = P - P[min(m, len(P) - 1)] + c.k[0][1]; P -= min(P[0], 0); x = raw(c.name, P[0], P[-1] - P[0] + .3, hp); w = np.minimum((P - P[0]) * SR, len(x) - 2); y = np.stack([np.interp(w, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1)
    if c.name == '4222': y = flt(y, 'low', 1400)                # slowed voices stay an unreadable murmur under the real ones
    add(M, edge(lvl(y, g), .40, .40), t[0])
add(M, bed('6688', .2, 10.6, -29, 220, int((END - 31.5) * BEAT * SR)), 31.5 * BEAT)
# "wow, ada ikan..." / "angkat, angkat, angkat!" / "gede, gede, gede!"
VO = [(.30, '6648', 0, 4.1, -17, 170), (32.3 * BEAT, '4222', 5.0, 2.6, -15, 170), (39.8 * BEAT, '4222', 13.0, 2.9, -15, 170)]
for t, f, a, d, g, hp in VO: add(M, clip(f, a, d, g, hp, .08, .25), t)
WORDS = dict(tarik=[(10, 0, .06, 392), (5, .45, .06, 523)], naik=[(5, 0, .10, 440)], giliran=[(7, 0, .07, 392), (5, .4, .07, 523)], name=[(16, 0, .045, 440)])
for w in ramp.TEXT:
    for n, o, st, f in WORDS[w['id']]:
        for i in range(n): add(FX, tick(f * 2 ** (SC[i % 14] / 12)), w['a'] * BEAT + o + i * st + .30, .075)
    add(FX, shimmer(), w['a'] * BEAT + 1.55, .04)
room(FX); FX = duck(FX, [(t, d) for t, _, _, d, _, _ in VO]); [print(f, 'voice %.1f  effects %.1f dB' % tuple(db(flt(x[int(t * SR):int((t + d) * SR)], 'band', [300, 3500])) for x in (M, FX))) for t, f, a, d, g, hp in VO]; save(sys.argv[1], M + FX, T)
