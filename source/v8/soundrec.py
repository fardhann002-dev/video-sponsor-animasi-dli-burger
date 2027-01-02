"""Sound of the recap edits: a breath of air on the cuts, small pops for cut-outs and boxes, real water and voices, and the song if given. usage: EDIT=cuts7|cuts8 soundrec.py out.wav [song.wav]"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/v7']; from snd import *; import recap as r; jj = r.jj
E, T = jj.E, jj.END; N = int(T * SR); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); tq = np.arange(N) / SR; e, pn = np.zeros(N), np.zeros(N)
LOUD = dict(cut=.15, sil=.26, smear=.50, soft=.44, zin=.55); LONG = dict(soft=2.2, zin=1.4)
def swish(t0, g, w=1., p=0.): global e, pn; q = g * np.exp(-((tq - t0 + .02) / (np.where(tq < t0 - .02, .075, .05) * w)) ** 2); e = np.maximum(e, q); pn += q * p
pop = lambda f, d=.11: np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-tt(d) * 60))) / SR) * np.exp(-tt(d) * 42) * np.minimum(tt(d) * 700, 1)
for i, s in enumerate(jj.SH[1:]):
    swish(s['t0'], LOUD[s['tr']], LONG.get(s['tr'], 1.), .3 if i % 2 else -.3)
    if s['tr'] == 'sil': add(FX, pop(430), s['t0'] - .10, .10, .2)
    for j, q in enumerate(s.get('cells', [])): add(FX, pop(520 + 60 * j), q['t0'] - .005, .07, .0)
for i, o in enumerate(r.OV): add(FX, pop(620 if i % 2 else 540), o['t0'] - .005, .09, .4 if o['box'][0] > 300 else -.4)
FX[:N] += air(N, e, np.clip(pn, -.6, .6)) * .5; [add(FX, drop(.55, 105, 36), jj.T(b) - .01, .18 * a) for b, a in E.ACCENT.items() if b > 20]
for s in [c for s in jj.SH for c in s.get('cells', [s])]:               # real sound of the footage itself under every shot that has a useful one
    if s['clip'] in E.REAL: d = s['t1'] - s['t0']; add(M, clip(s['clip'], s['s'], d + .1, -25, 170, .03, .08), s['t0'])
add(M, bed('6688', .2, 10.6, -31, 220, N), 0); VO = list(E.VO)
for t, f, a, d, g, hp in VO: add(M, clip(f, a, d, g, hp, .05, .15), t)
room(FX, .10); A = M + duck(FX, [(v[0], v[3]) for v in VO], .3)
if len(sys.argv) > 2: A = A * 10 ** (-4 / 20); A += song(sys.argv[2], T, len(A), [(v[0], v[3]) for v in VO], by=.62, fade=.8, off=E.OFF)
save(sys.argv[1], A, T)
