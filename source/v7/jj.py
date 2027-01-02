"""Beat edit ("jedag-jedug"): the camera punches on every bass hit, the footage speeds up on the hit and floats in between, cuts are fast whips that land exactly on the beat.
usage: EDIT=cutsA|cutsB jj.py need | flow part parts | words | frames outDir scale a:b ... | info"""
import os, sys, json, importlib, subprocess, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + '/v7'); from look import grade, tint, badge; import wipe
cv2.setNumThreads(1); E = importlib.import_module(os.environ.get('EDIT', 'cutsB')); FPS, A7, A8 = 60, R + '/vid/a7', R + '/vid/a8'; P = 60 / E.BPM; T = lambda b: E.B0 + b * P; END = T(E.END); N = round(END * FPS); WIDE = {'4222': 180, '4220': 180}
H = json.load(open(f'{A8}/{E.SONG}.json')); D0 = T(E.DROP) - .03
# hits: (second, strength). Bass after the drop; before it, and while the bass rests, the clearest stabs, softer
LOW = [(t, 1.) for t, s in H['low'] if t >= D0]; MID = [(t, .42 * min(s, 1.2)) for t, s in H['mid'] if s >= .7 and (t < D0 - .15 or any(T(a) < t < T(b) for a, b in E.REST))]
HITS = sorted([(t, a * E.ACCENT.get(round((t - E.B0) / P * 2) / 2, 1.)) for t, a in LOW + MID]); HT, HA = np.array([h[0] for h in HITS]), np.array([h[1] for h in HITS]); SG = np.array([1 if i % 2 else -1 for i in range(len(HITS))])
RISE, LEAD = .058, .026
def env(t, dec):
    """how strongly the last hits still sound at time t: swells over three to four frames around the beat, then fades"""
    u = t - HT + LEAD; q = np.clip(u / RISE, 0, 1); return q * q * (3 - 2 * q) * np.exp(-dec * np.maximum(u - RISE, 0)) * HA
SH = E.SHOTS
for i, s in enumerate(SH):
    s['i'] = i; s['t0'] = T(s['b']) if i else 0.; s['t1'] = T(SH[i + 1]['b']) if i + 1 < len(SH) else END; s.setdefault('v', .5); s.setdefault('k', 2.2); s.setdefault('z', 1.1); s.setdefault('c', (.5, .5)); s.setdefault('tr', 'zin'); s.setdefault('g', 'day')
    g = np.arange(s['t0'] - .3, s['t1'] + .3, 1 / 960); v = np.full(len(g), float(s['v']))
    for h, a in HITS:
        if s['t0'] - .05 < h < s['t1'] + .05: u = np.maximum(g - h, 0); v += s['k'] * min(a, 1.1) * (1 - np.exp(-60 * u)) * np.exp(-9 * u)
    c = np.cumsum(v) / 960; s['gt'], s['gs'] = g, c - np.interp(s['t0'], g, c)
# ---------- moves
def rest(s, t):
    """log zoom, tilt, shift of a shot without the cut: slow push in plus a punch on every hit"""
    e = env(t, 7.5); f = env(t, 10.); u = t - HT + LEAD; w = np.sin(2 * np.pi * 6.5 * np.maximum(u, 0)); q = s.get('p', 1.); return np.log(s['z']) + s.get('gr', .045) * (t - s['t0']) + .165 * q * e.sum(), 1.5 * q * (e * SG).sum() + s.get('r', 0), 9 * q * (f * w * SG).sum(), 15 * q * (f * w).sum()
OUT, W0, H0 = .125, 1080., 1920.
MOVE = dict(zin=((.90, 0, 0, 0), (-.34, 0, 0, 0)), zout=((-.45, 0, 0, 0), (.85, 0, 0, 0)), L=((.25, -.95, 0, 0), (.42, .80, 0, 0)), R=((.25, .95, 0, 0), (.42, -.80, 0, 0)), U=((.25, 0, -.85, 0), (.42, 0, .65, 0)), D=((.25, 0, .85, 0), (.42, 0, -.65, 0)), spin=((.50, 0, 0, 34), (.50, 0, 0, -34)), spinb=((.50, 0, 0, -34), (.50, 0, 0, 34)), cut=((0, 0, 0, 0), (0, 0, 0, 0)))
def cutmove(s, t):
    m = np.zeros(4)
    if s['i'] + 1 < len(SH): u = (t - (s['t1'] - OUT)) / OUT; m += np.array(MOVE[SH[s['i'] + 1]['tr']][0]) * np.clip(u, 0, 1.3) ** 2.6
    if s['i']: u = max(t - s['t0'], -.02); m += np.array(MOVE[s['tr']][1]) * np.exp(-17 * u) * np.cos(8.5 * u)
    return m
def pose(s, t):
    """3x3: picture of 1080x1920 -> screen"""
    z, r, dx, dy = rest(s, t); m = cutmove(s, t); k0 = np.exp(np.log(s['z']) + s.get('gr', .045) * (t - s['t0'])); wd = WIDE.get(s.get('clip'), 0); k0 = max(k0, 1.02)
    cx = float(np.clip(s['c'][0] * W0, W0 / 2 / k0 - wd, W0 + wd - W0 / 2 / k0)); cy = float(np.clip(s['c'][1] * H0, H0 / 2 / k0, H0 - H0 / 2 / k0)); k = np.exp(max(z, np.log(k0)) + m[0]); a = np.deg2rad(r + m[3]); k *= 1 + abs(np.sin(np.deg2rad(r))) * .8; c_, s_ = k * np.cos(a), k * np.sin(a)
    Q = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]); return np.array([[1, 0, W0 / 2 + dx + m[1] * W0], [0, 1, H0 / 2 + dy + m[2] * H0], [0, 0, 1]]) @ Q @ np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
# ---------- pictures
_c = {}
def pic(n, i):
    if (n, i) not in _c:
        if len(_c) > 10: _c.clear()
        im = cv2.imread(f'{A7}/src/{n}/{i:05d}.jpg'); assert im is not None, (n, i); _c[n, i] = im
    return _c[n, i]
LAST = {}
def have(n):
    if n not in LAST: LAST[n] = np.array(sorted(int(f[:5]) for f in os.listdir(f'{A7}/src/{n}') if f.endswith('.jpg')))
    return LAST[n]
_f, YX = {}, {}
def flow(n, i):
    if (n, i) not in _f: _f.clear(); q = np.load(f'{A8}/flow/{n}_{i:05d}.npy').astype(np.float32); w, h = pic(n, i).shape[1], 1920; up = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR); _f[n, i] = np.stack([up(q[0]), up(q[1])]), np.stack([up(q[2]), up(q[3])]), up(q[4])[..., None]
    return _f[n, i]
def mid(n, x, fine):
    i = int(np.floor(x)); f = x - i
    if f < .04 or not fine and f < .5: return pic(n, i)
    if f > .96 or not fine: return pic(n, i + 1)
    a, b = pic(n, i), pic(n, i + 1); f0, f1, m = flow(n, i); w = a.shape[1]
    if w not in YX: YX[w] = np.mgrid[0:1920, 0:w].astype(np.float32)
    g = YX[w]; q = lambda im, fl: cv2.remap(im, g[1] + fl[0], g[0] + fl[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = .5 + .5 * (m - .5); k = (1 - f) * m / ((1 - f) * m + f * (1 - m)); return np.clip(q(a, f0 * (2 * f)) * k + q(b, f1 * (2 - 2 * f)) * (1 - k) + .5, 0, 255).astype(np.uint8)
def where(s, t, side=None):
    """footage and (fractional) source frame at time t"""
    d = float(np.interp(t, s['gt'], s['gs'])) * 30
    if 'pair' not in s: n = s['clip']; h = have(n); return n, float(np.clip(s['s'] * 30 + d, h[0], h[-1] - .01)), np.eye(3)
    g = wipe.REG[s['pair']]; n = str(g[side + 'c']); o, L = int(g[side + '0']), len(g[side]) - 2; x = s.get('f', dict(day=4, night=4))[side] + d; x = x % (2 * L); x = 2 * L - x if x > L else x; i = int(x); f = x - i; M = g[side]; return n, o + min(x, L - .01), M[i] * (1 - f) + M[min(i + 1, L)] * f
def plates(im, s, side, M):
    B = wipe.PLATE.get((s.get('pair'), side))
    if not B: return im
    V = np.linalg.inv(M); m = np.zeros(im.shape[:2], np.float32)
    for x0, y0, x1, y1 in B: q = (V @ np.array([[x0, x1], [y0, y1], [1, 1]]))[:2]; cv2.rectangle(m, (int(q[0].min()), int(q[1].min())), (int(q[0].max()), int(q[1].max())), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]; return (im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 11) * m).astype(np.uint8)
LIN = ((np.arange(256) / 255.) ** 2.2).astype(np.float32); CR = np.array([[0, 1080, 0, 1080, 540], [0, 0, 1920, 1920, 960], [1] * 5], np.float64)
def view(s, t, S_, fine, side=None):
    """one shot at one moment with real motion blur"""
    n, x, M = where(s, t, side); im = plates(mid(n, x, fine), s, side, M); wd = (im.shape[1] - 1080) / 2
    if side: z, cx, cy = E.PAIRCAM[s['pair']]; M = np.array([[z, 0, 540 - z * cx], [0, z, 960 - z * cy], [0, 0, 1]]) @ M
    sh = .72 / FPS; A, B = pose(s, t - sh / 2), pose(s, t + sh / 2); dp = np.hypot(*((A - B) @ CR)[:2]).max() * S_; K = int(np.clip(dp / 9, 1, 26)); q = S_ * (.5 if dp > 90 * S_ and S_ > .6 else 1); W, H_ = round(1080 * S_), round(1920 * S_); w, h = round(1080 * q), round(1920 * q); L = cv2.LUT(im, LIN); acc = np.zeros((h, w, 3), np.float32)
    for j in range(K): V = np.diag([q, q, 1]) @ pose(s, t + sh * ((j + .5) / K - .5)) @ M @ np.array([[1, 0, -wd], [0, 1, 0], [0, 0, 1.]]); acc += cv2.warpAffine(L, V[:2], (w, h), flags=cv2.INTER_CUBIC if K == 1 else cv2.INTER_LINEAR if q > .4 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    y = np.power(np.clip(acc / K, 0, 1), 1 / 2.2); return cv2.resize(y, (W, H_), interpolation=cv2.INTER_CUBIC) if q != S_ else y
def colour(x, kind, f, ev):
    x = tint(grade(x * ev, kind, f), kind); l = x.mean(2, keepdims=True); return l + (x - l) * (1.20 if kind == 'day' else 1.16) * 1.0 + .035 * np.clip(x, 0, 1) * (1 - np.clip(x, 0, 1)) * 4
def line(s, t):
    """sun/moon line of a locked pair: 1 = all day, 0 = all night; every flip takes a fifth of a second"""
    G = dict(day=1.09, night=-.09, split=.5); p = G[s['flips'][0][1]]
    for b, w in s['flips'][1:]: u = t - T(b) + .085; u = max(u, 0); p += (G[w] - p) * (1 - np.exp(-(u / .085) ** 2.2) if w != 'split' else 1 - np.exp(-13 * u) * np.cos(9 * u))
    return p + (.045 * (env(t, 8.) * SG).sum() if .3 < p < .7 else 0)        # resting in the middle it is knocked about by the bass
def shot(s, t, S_, fine, f):
    ev = s.get('ev', 1.)
    if 'pair' not in s: return colour(view(s, t, S_, fine), s['g'], f, ev)
    p = line(s, t); W = round(1080 * S_); d = colour(view(s, t, S_, fine, 'day'), 'day', f, ev) if p > 0 else None; n = colour(view(s, t, S_, fine, 'night'), 'night', f, 1.08) if p < 1 else None
    if d is None or n is None: x = n if d is None else d
    else: v = abs(line(s, t + .008) - line(s, t - .008)) * W; m = np.clip((p * W - np.arange(W)) / max(v, 1) + .5, 0, 1).astype(np.float32)[None, :, None]; x = d * m + n * (1 - m)
    return wipe.handle(x, p, S_) if -.07 < p < 1.07 else x
# ---------- words: still 3D pictures that slam in and bounce with the bass
_w = {}
def word(i):
    if i not in _w: w = cv2.imread(f'{A8}/word/{i}.png', -1).astype(np.float32) / 255; w[..., :3] *= w[..., 3:]; _w[i] = w
    return _w[i]
def wstate(w, t):
    K = w['keys']; v = None
    for b, *q in K:
        q = np.array(q, float); u = t - T(b)
        if v is None: v = q; a0 = T(b); continue
        if u > 0: v = v + (q - v) * (1 - np.exp(-15 * u) * np.cos(10 * u))
    return v, t - a0
def words(x, t, S_):
    Hh, W = x.shape[:2]; lay = np.zeros((Hh, W, 4), np.float32); on = False
    for w in E.WORDS:
        if not T(w['keys'][0][0]) <= t < T(w['out']) + .12: continue
        on = True; out = np.clip((t - T(w['out'])) / .12, 0, 1); A, B = (wstate(w, t + q * .7 / FPS)[0] for q in (-.4, .6)); K = int(np.clip((np.hypot(*(A - B)[:2]) + abs(A - B)[2] * 540) * S_ / 2, 5, 64)); acc = np.zeros((Hh, W, 4), np.float32); im = word(w['id'])
        for j in range(K):
            tj = t + (j / K - .4) * .7 / FPS; (X, Y, s), a = wstate(w, tj); a = max(a, 0); e = env(tj, 8.); slam = 0 if w.get('still') else np.exp(-17 * a); k = s * (1 + 1.5 * slam) * (1 + .11 * e.sum()) * (1 + .9 * np.clip((tj - T(w['out'])) / .12, 0, 1) ** 2); r = np.deg2rad(2.2 * (e * SG).sum() * w.get('d', 1) + w.get('r', 0) + 7 * slam); c_, s_ = k * S_ * np.cos(r), k * S_ * np.sin(r); acc += cv2.warpAffine(im, np.float32([[c_, -s_, X * S_ - c_ * 540 + s_ * 960], [s_, c_, Y * S_ - s_ * 540 - c_ * 960]]), (W, Hh), flags=cv2.INTER_LINEAR if k * S_ > .6 else cv2.INTER_AREA)
        acc *= (1 - out) * (1 if w.get('still') else min(a / .05, 1)) / K; lay = lay * (1 - acc[..., 3:]) + acc
    if not on: return x
    al = lay[..., 3]; sd = cv2.warpAffine(al, np.float32([[1, 0, 10 * S_], [0, 1, 24 * S_]]), (W, Hh)); sm = cv2.resize(sd, (W // 4, Hh // 4), interpolation=cv2.INTER_AREA); sd = .38 * cv2.resize(cv2.GaussianBlur(sm, (0, 0), 7 * S_ + .2), (W, Hh)) + .32 * cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2 * S_ + .2), (W, Hh)); return x * (1 - sd[..., None]) * (1 - lay[..., 3:]) + lay[..., :3]
def frame(f, S_, fine):
    t = (f + .5) / FPS; s = next(q for q in SH if t < q['t1'] or q is SH[-1]); x = shot(s, t, S_, fine, f).astype(np.float32); m = np.abs(cutmove(s, t)); e = env(t, 13.).sum(); a = (5.5 * e + 9 * min(m[0] + m[1] + m[2] + m[3] / 34, 1)) * S_
    if a > .5: h, w = x.shape[:2]; x[..., 2] = cv2.warpAffine(x[..., 2], np.float32([[1, 0, a], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE); x[..., 0] = cv2.warpAffine(x[..., 0], np.float32([[1, 0, -a], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    x = np.clip(x, 0, 1); x = x * (1 + .06 * e); x = words(x, t, S_)
    if E.BADGE and t > T(E.BADGE[0]): b = T(E.BADGE[0]); k = 1 + .10 * env(t, 8.).sum(); x = badge(np.clip(x, 0, 1).astype(np.float32), (t - b) * 2.2, S_, E.BADGE[1], E.BADGE[2] * k, E.BADGE[3])
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
def used():
    L = {}
    for f in range(N):
        t = (f + .5) / FPS; s = next(q for q in SH if t < q['t1'] or q is SH[-1])
        for side in ((None,) if 'pair' not in s else [k for k, o in (('day', line(s, t) > 0), ('night', line(s, t) < 1)) if o]):
            n, x, _ = where(s, t, side); i = int(x)
            if .04 <= x - i <= .96: L[n, i] = 1
    return sorted(L)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'info':
        print('frames', N, 'seconds %.2f' % END, 'pairs of source frames', len(used()))
        for s in SH: a, b = (float(np.interp(t, s['gt'], s['gs'])) for t in (s['t0'], s['t1'])); print('%5.1f %-7s %.2f s long, footage %.2f-%.2f' % (s['b'], s.get('clip', s.get('pair')), s['t1'] - s['t0'], s.get('s', 0) + a, s.get('s', 0) + b), '' if 'pair' in s or (have(s['clip'])[0] <= s['s'] * 30 and (s['s'] + b) * 30 < have(s['clip'])[-1]) else 'RUNS OUT %d-%d' % (have(s['clip'])[0], have(s['clip'])[-1]))
    elif m == 'flow':
        import ai; os.makedirs(A8 + '/flow', exist_ok=True)
        for n, i in used()[int(sys.argv[2])::int(sys.argv[3])]:
            p = f'{A8}/flow/{n}_{i:05d}.npy'
            if os.path.exists(p): continue
            (a, x), (b, y) = ai.pic(n, i), ai.pic(n, i + 1); W, h, G, D, _ = ai.const(a.shape[1], 1920); f0, f1, k = ai.s.run(ai.X, {'img0': x, 'img1': y, 'timestep': np.full((1, 1, 1, 1), .5, np.float32), 'tenFlow_div': D, 'backwarp_tenGrid': G}); c = a.shape[1] / 2; q = np.stack([f0[0, 0] * c, f0[0, 1] * 960, f1[0, 0] * c, f1[0, 1] * 960, k[0, 0]]); np.save(p + '.tmp.npy', np.stack([cv2.resize(v.astype(np.float32), (W // 2, h // 2), interpolation=cv2.INTER_AREA) for v in q]).astype(np.float16)); os.replace(p + '.tmp.npy', p)
    elif m == 'words':
        os.makedirs(A8 + '/word', exist_ok=True); json.dump({i: [dict(id=i, t=2.6, q=9, x=540, y=960, s=1.)] for i in ('siang', 'malam', 'tim', 'vote', 'tarik', 'naik', 'giliran', 'name')}, open(A8 + '/word.json', 'w')); subprocess.run(['node', '../v5/type_shoot.js', A8 + '/word.json', A8 + '/word'], check=True)
    else:
        out, S_ = sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True)
        for r in sys.argv[4:]:
            a, b, *st = map(int, r.split(':'))
            for f in range(a, min(b, N), *(st or [1])):
                if S_ > .6 and os.path.exists(f'{out}/{f:05d}.jpg'): continue
                cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f, S_, S_ > .6), [1, 95])
