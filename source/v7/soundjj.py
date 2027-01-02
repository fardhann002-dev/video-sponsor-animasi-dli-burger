"""Sound of the beat edits: a short whoosh on every cut, a low thump on the drop, real water and voices, and the song if given. usage: EDIT=cutsA|cutsB soundjj.py out.wav [song.wav]"""
import sys; from snd import *; import jj
E, T = jj.E, jj.END; N = int(T * SR); M = np.zeros((N + SR * 3, 2)); FX = M.copy(); tq = np.arange(N) / SR; e, pn = np.zeros(N), np.zeros(N); side = dict(L=-.5, R=.5)
for s in jj.SH[1:]: g = .62 * np.exp(-((tq - s['t0'] + .025) / np.where(tq < s['t0'] - .025, .075, .05)) ** 2); e = np.maximum(e, g); pn += g * side.get(s['tr'], 0)
for s in jj.SH:
    for b, w in s.get('flips', [])[1:]: e = np.maximum(e, .5 * np.exp(-((tq - jj.T(b) + .03) / .05) ** 2)); pn += (.5 if w == 'day' else -.5) * .5 * np.exp(-((tq - jj.T(b) + .03) / .05) ** 2)
FX[:N] += air(N, e, np.clip(pn, -.6, .6)) * .55; [add(FX, drop(.55, 105, 36), jj.T(b) - .01, .20 * a) for b, a in E.ACCENT.items()]
for s in jj.SH:                                                     # real sound of the footage itself under every shot
    if 'clip' in s and s['clip'] not in E.QUIET: d = s['t1'] - s['t0']; add(M, clip(s['clip'], s['s'], d + .1, -24, 170, .03, .08), s['t0'])
add(M, bed('6688', .2, 10.6, -31, 220, N), 0)
VO = [(t, f, a, d, g, hp) for t, f, a, d, g, hp in E.VO]
for t, f, a, d, g, hp in VO: add(M, clip(f, a, d, g, hp, .06, .2), t)
room(FX, .10); A = M + duck(FX, [(v[0], v[3]) for v in VO], .3)
if len(sys.argv) > 2: A = A * 10 ** (-4 / 20); A += song(sys.argv[2], T, len(A), [(v[0], v[3]) for v in VO], by=.42, fade=.8)
save(sys.argv[1], A, T)
