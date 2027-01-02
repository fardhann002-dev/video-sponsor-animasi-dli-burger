"""Sound of the beat edits: a short whoosh on every cut, a low thump on the drop, real water and voices, and the song if given. usage: EDIT=cutsA|cutsB soundjj.py out.wav [song.wav]"""
import sys; from snd import *; import jj
E, T = jj.E, jj.END; N = int(T * SR); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); tq = np.arange(N) / SR; e, pn = np.zeros(N), np.zeros(N)
# how loud / how long the air is for each kind of cut: a clean cut is only a breath, a slide or a card flip really swishes
LOUD = dict(cut=.16, blink=.30, iris=.5, diag=.5, down=.5, blinds=.45); LONG = dict(sweep=1.4, pushL=1.2, flip=1.5, peekL=1.3, peekR=1.3, strips=1.3, vstrips=1.3, iris=1.4, blink=1.5)
side = dict(L=-.5, R=.5, pushL=-.5, pushR=.5, peekL=-.5, peekR=.5)
def swish(t0, g, w=1., p=0.): global e, pn; q = g * np.exp(-((tq - t0 + .025) / (np.where(tq < t0 - .025, .075, .05) * w)) ** 2); e = np.maximum(e, q); pn += q * p
for s in jj.SH[1:]:
    swish(s['t0'], LOUD.get(s['tr'], .62), LONG.get(s['tr'], 1.), side.get(s['tr'], 0))
    for i, q in enumerate(s.get('subs', [])): swish(q['t0'], .5, 1., -.5 if i % 2 == 0 else .5)
for s in jj.SH:
    for q in s.get('flips', [])[1:]: swish(jj.T(q[0]), .5 if len(q) < 3 else .42, 1. if len(q) < 3 else 1.2, 0 if len(q) > 2 else .25 if q[1] == 'day' else -.25)
FX[:N] += air(N, e, np.clip(pn, -.6, .6)) * .55; [add(FX, drop(.55, 105, 36), jj.T(b) - .01, .20 * a) for b, a in E.ACCENT.items()]
for s in jj.SH:                                                     # real sound of the footage itself under every shot
    if s.get('clip') in E.REAL: d = s['t1'] - s['t0']; add(M, clip(s['clip'], s['s'], d + .1, -24, 170, .03, .08), s['t0'])
add(M, bed('6688', .2, 10.6, -31, 220, N), 0)
VO = [(t, f, a, d, g, hp) for t, f, a, d, g, hp in E.VO]
for t, f, a, d, g, hp in VO: add(M, clip(f, a, d, g, hp, .06, .2), t)
room(FX, .10); A = M + duck(FX, [(v[0], v[3]) for v in VO], .3)
if len(sys.argv) > 2: A = A * 10 ** (-4 / 20); A += song(sys.argv[2], T, len(A), [(v[0], v[3]) for v in VO], by=.42, fade=.8)
save(sys.argv[1], A, T)
