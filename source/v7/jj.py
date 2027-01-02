"""Beat edit ("jedag-jedug"): the camera punches on every bass hit, the footage speeds up on the hit and floats in between, cuts are fast whips that land exactly on the beat.
usage: EDIT=cutsA|cutsB jj.py need | flow part parts | words | frames outDir scale a:b ... | info"""
import os, sys, json, importlib, subprocess, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R + '/v7', R + '/v8']; from look import grade, tint, badge; import wipe
cv2.setNumThreads(1); E = importlib.import_module(os.environ.get('EDIT', 'cutsB')); FPS, A7, A8 = 60, R + '/vid/a7', R + '/vid/a8'; P = 60 / E.BPM; T = lambda b: E.B0 + b * P; END = T(E.END); N = round(END * FPS); WIDE = {'4222': 180, '4220': 180}
H = {k: [(t - getattr(E, 'OFF', 0), a) for t, a in v] for k, v in json.load(open(f'{A8}/{E.SONG}.json')).items()}; D0 = T(E.DROP) - .03
# hits: (second, strength). Bass after the drop; before it, and while the bass rests, the clearest stabs, softer
LOW = [(t, 1.) for t, s in H['low'] if t >= D0]; MID = [(t, .42 * min(s, 1.2)) for t, s in H['mid'] if s >= .7 and (t < D0 - .15 or any(T(a) < t < T(b) for a, b in E.REST))]
HITS = sorted([(t, a * E.ACCENT.get(round((t - E.B0) / P * 2) / 2, 1.)) for t, a in LOW + MID]); HT, HA = np.array([h[0] for h in HITS]), np.array([h[1] for h in HITS]); SG = np.array([1 if i % 2 else -1 for i in range(len(HITS))])
RISE, LEAD = .058, .026
def env(t, dec):
    """how strongly the last hits still sound at time t: swells over three to four frames around the beat, then fades"""
    u = t - HT + LEAD; q = np.clip(u / RISE, 0, 1); return q * q * (3 - 2 * q) * np.exp(-dec * np.maximum(u - RISE, 0)) * HA
SH = E.SHOTS
def prep(s, t0, t1):
    s['t0'], s['t1'] = t0, t1
    for k, v in dict(v=.5, k=2.2, z=1.1, c=(.5, .5), tr='zin', g='day', h='zoom').items(): s.setdefault(k, v)
    g = np.arange(t0 - .5, t1 + 1.3, 1 / 960); v = np.full(len(g), float(s['v']))
    for h, a in HITS:
        if t0 - .05 < h < t1 + .05: u = np.maximum(g - h, 0); v += s['k'] * min(a, 1.1) * (1 - np.exp(-60 * u)) * np.exp(-9 * u)
    c = np.cumsum(v) / 960; s['gt'], s['gs'] = g, c - np.interp(t0, g, c)
for i, s in enumerate(SH):
    s['i'] = i; prep(s, T(s['b']) if i else 0., T(SH[i + 1]['b']) if i + 1 < len(SH) else END)
    for q in s.get('subs', []): q['i'] = i; q['sub'] = 1; prep(q, T(q['b']), s['t1'])
# ---------- moves
def rest(s, t):
    """log zoom, tilt, shift x / y, lean of a shot without the cut. h = how it takes the bass: zoom (punch in), sway (leans left and right), bounce (drops and springs back), step (jumps to another crop, see steps), none"""
    if s['h'] in ('none', 'step'): return np.log(s['z']) + s.get('gr', .012) * (t - s['t0']), s.get('r', 0), 0., 0., 0.
    q = s.get('p', 1.); u = t - HT + LEAD; lz = np.log(s['z']) + s.get('gr', .045 if s['h'] == 'zoom' else .015) * (t - s['t0'])
    if s['h'] == 'sway': w = env(t, 4.6) * np.cos(2 * np.pi * 1.25 * np.maximum(u - RISE, 0)) * SG; a = q * np.clip(w.sum(), -1.3, 1.3); return lz + .13 * abs(a) + .05 * env(t, 7.).sum(), 2.6 * a, 46 * a, 0., -.085 * a
    if s['h'] == 'bounce': w = env(t, 6.) * np.cos(2 * np.pi * 2.6 * np.maximum(u - RISE, 0)); a = q * np.clip(w.sum(), -1.2, 1.2); return lz + .085 * abs(a), .5 * q * (env(t, 7.) * SG).sum(), 0., 78 * a, 0.
    e = env(t, 7.5); f = env(t, 10.); w = np.sin(2 * np.pi * 6.5 * np.maximum(u, 0)); return lz + .165 * q * e.sum(), 1.5 * q * (e * SG).sum() + s.get('r', 0), 9 * q * (f * w * SG).sum(), 15 * q * (f * w).sum(), 0.
OUT, W0, H0 = .125, 1080., 1920.
MOVE = dict(zin=((.90, 0, 0, 0), (-.34, 0, 0, 0)), zout=((-.45, 0, 0, 0), (.85, 0, 0, 0)), L=((.25, -.95, 0, 0), (.42, .80, 0, 0)), R=((.25, .95, 0, 0), (.42, -.80, 0, 0)), U=((.25, 0, -.85, 0), (.42, 0, .65, 0)), D=((.25, 0, .85, 0), (.42, 0, -.65, 0)), spin=((.50, 0, 0, 34), (.50, 0, 0, -34)), spinb=((.50, 0, 0, -34), (.50, 0, 0, 34)), cut=((0, 0, 0, 0), (0, 0, 0, 0)))
def cutmove(s, t):
    m = np.zeros(4)
    if s.get('sub'): return m
    if s['i'] + 1 < len(SH) and SH[s['i'] + 1]['tr'] in MOVE: u = (t - (s['t1'] - OUT)) / OUT; m += np.array(MOVE[SH[s['i'] + 1]['tr']][0]) * np.clip(u, 0, 1.3) ** 2.6
    if s['i'] and s['tr'] in MOVE: u = max(t - s['t0'], -.02); m += np.array(MOVE[s['tr']][1]) * np.exp(-17 * u) * np.cos(8.5 * u)
    return m
def pose(s, t):
    """3x3: picture of 1080x1920 -> screen"""
    z, r, dx, dy, le = rest(s, t); m = cutmove(s, t); k0, c0 = np.exp(np.log(s['z']) + s.get('gr', .045 if s['h'] == 'zoom' else .012) * (t - s['t0'])), s['c']
    if s['h'] == 'step':                                                # hard jump to the next crop, decided per frame
        for b, k_, x_, y_ in s['steps']:
            if np.floor(t * FPS) / FPS + .5 / FPS >= T(b): k0, c0 = k_, (x_, y_); z = np.log(k_)
    wd = WIDE.get(s.get('clip'), 0); k0 = max(k0, 1.02)
    cx = float(np.clip(c0[0] * W0, W0 / 2 / k0 - wd, W0 + wd - W0 / 2 / k0)); cy = float(np.clip(c0[1] * H0, H0 / 2 / k0, H0 - H0 / 2 / k0)); k = np.exp(max(z, np.log(k0)) + m[0]); a = np.deg2rad(r + m[3]); k *= 1 + abs(np.sin(np.deg2rad(r))) * .8; c_, s_ = k * np.cos(a), k * np.sin(a)
    Q = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]) @ np.array([[1, le, 0], [0, 1, 0], [0, 0, 1.]]); return np.array([[1, 0, W0 / 2 + dx + m[1] * W0], [0, 1, H0 / 2 + dy + m[2] * H0], [0, 0, 1]]) @ Q @ np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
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
    if (n, i) not in _f:
        if len(_f) > 3: _f.clear()
        q = np.load(f'{A8}/flow/{n}_{i:05d}.npy').astype(np.float32); w, h = pic(n, i).shape[1], 1920; up = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR); _f[n, i] = np.stack([up(q[0]), up(q[1])]), np.stack([up(q[2]), up(q[3])]), up(q[4])[..., None]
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
def moments(s, t, side=None):
    """source frames seen during one exposure; more than one when the footage races, so it blurs like a real camera"""
    sh = .80 / FPS; n, x, M = where(s, t, side)
    if side: return n, [x], M
    a, b = where(s, t - sh / 2)[1], where(s, t + sh / 2)[1]; K = int(np.clip(np.ceil((b - a) / .24), 1, 7)); return n, [x] if K < 3 else [a + (b - a) * (j + .5) / K for j in range(K)], M
def plates(im, s, side, M):
    B = wipe.PLATE.get((s.get('pair'), side))
    if not B: return im
    V = np.linalg.inv(M); m = np.zeros(im.shape[:2], np.float32)
    for x0, y0, x1, y1 in B: q = (V @ np.array([[x0, x1], [y0, y1], [1, 1]]))[:2]; cv2.rectangle(m, (int(q[0].min()), int(q[1].min())), (int(q[0].max()), int(q[1].max())), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]; return (im * (1 - m) + cv2.GaussianBlur(im, (0, 0), 11) * m).astype(np.uint8)
LIN = ((np.arange(256) / 255.) ** 2.2).astype(np.float32); CR = np.array([[0, 1080, 0, 1080, 540], [0, 0, 1920, 1920, 960], [1] * 5], np.float64)
def view(s, t, S_, fine, side=None):
    """one shot at one moment with real motion blur"""
    n, X_, M = moments(s, t, side); X_ = X_ if fine else X_[len(X_) // 2:][:1]; im = plates(mid(n, X_[0], fine), s, side, M); wd = (im.shape[1] - 1080) / 2
    if side: z, cx, cy = E.PAIRCAM[s['pair']]; M = np.array([[z, 0, 540 - z * cx], [0, z, 960 - z * cy], [0, 0, 1]]) @ M
    sh = .72 / FPS; A, B = pose(s, t - sh / 2), pose(s, t + sh / 2); dp = np.hypot(*((A - B) @ CR)[:2]).max() * S_; K = int(np.clip(dp / 9, 1, 26)); q = S_ * (.5 if dp > 90 * S_ and S_ > .6 else 1); W, H_ = round(1080 * S_), round(1920 * S_); w, h = round(1080 * q), round(1920 * q); L = cv2.LUT(im, LIN) if len(X_) == 1 else sum(cv2.LUT(mid(n, x, fine), LIN) for x in X_) / np.float32(len(X_)); acc = np.zeros((h, w, 3), np.float32)
    for j in range(K): V = np.diag([q, q, 1]) @ pose(s, t + sh * ((j + .5) / K - .5)) @ M @ np.array([[1, 0, -wd], [0, 1, 0], [0, 0, 1.]]); acc += cv2.warpAffine(L, V[:2], (w, h), flags=cv2.INTER_CUBIC if K == 1 else cv2.INTER_LINEAR if q > .4 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    y = np.power(np.clip(acc / K, 0, 1), 1 / 2.2); return cv2.resize(y, (W, H_), interpolation=cv2.INTER_CUBIC) if q != S_ else y
def colour(x, kind, f, ev):
    x = tint(grade(x * ev, kind, f), kind); l = x.mean(2, keepdims=True); return l + (x - l) * (1.20 if kind == 'day' else 1.16) * 1.0 + .035 * np.clip(x, 0, 1) * (1 - np.clip(x, 0, 1)) * 4
G = dict(day=1.09, night=-.09, split=.5)
def line(s, t):
    """sun/moon line of a locked pair: 1 = all day, 0 = all night. A flip is (beat, day | night | split | number, shape)"""
    g = lambda w: G.get(w, w); p = g(s['flips'][0][1])
    for b, w, *_ in s['flips'][1:]: u = max(t - T(b) + .13, 0); p += (g(w) - p) * (1 - np.exp(-(u / .15) ** 2.6) if w in ('day', 'night') else 1 - np.exp(-13 * u) * np.cos(9 * u))
    return p + (.045 * (env(t, 8.) * SG).sum() if .3 < p < .7 else 0)        # resting in the middle it is knocked about by the bass
XY = {}
def grid(W, H_):
    if W not in XY: y, x = np.mgrid[0:H_, 0:W].astype(np.float32); XY[W] = (x + .5) / W, (y + .5) / H_
    return XY[W]
def edge(d, v): return np.clip(d / max(v, 1.5e-3) + .5, 0, 1)
def reveal(kind, pr, dv, W, H_, at=(.5, .5)):
    """0..1 picture of how much of the new scene shows; pr = progress, dv = progress made during this frame. second result: distance to the moving edge (None = no glowing edge)"""
    x, y = grid(W, H_); a = H_ / W
    if kind == 'down': d = pr * 1.02 - .01 - y; return edge(d, dv), d * a
    if kind == 'up': d = pr * 1.02 - .01 - (1 - y); return edge(d, dv), d * a
    if kind == 'diag': d = pr * 1.5 - (x + .28 * y * a) ; return edge(d, 1.5 * dv), d
    if kind == 'iris': R_ = np.hypot(max(at[0], 1 - at[0]), max(at[1], 1 - at[1]) * a) + .02; d = pr * R_ - np.hypot(x - at[0], (y - at[1]) * a); return edge(d, R_ * dv), d
    if kind == 'blinds': n = 6; yy = (y * n) % 1; d = pr * 1.04 - .02 - yy; return edge(d, dv), None
    raise KeyError(kind)
def rim(x, d, S_, k):
    """thin warm light on a moving edge"""
    if d is None or k <= 0: return x
    r = np.exp(-(d * 1080 / 7.) ** 2)[..., None] + .22 * np.exp(-np.abs(d) * 1080 / 42.)[..., None]; return x + (np.array([.80, .93, 1.], np.float32) - x) * np.clip(r * k, 0, 1)
def flipstate(s, t):
    """(what was there, what comes, shape, progress) of the last flip"""
    F, j = s['flips'], 0
    for i, q in enumerate(F):
        if i and t >= T(q[0]) - .085: j = i
    if not j: return F[0][1], F[0][1], 'line', 1.
    sh = F[j][2] if len(F[j]) > 2 else 'line'; u = t - T(F[j][0]) + .085; return F[j - 1][1], F[j][1], sh, 1 - np.exp(-(u / .095) ** 2.4)
def sides(s, t):
    a, b, sh, pr = flipstate(s, t)
    if sh != 'line': return [b] if pr > .995 else [a, b]
    p = line(s, t); return [k for k, o in (('day', p > 0), ('night', p < 1)) if o]
def shot(s, t, S_, fine, f):
    ev = s.get('ev', 1.); W, H_ = round(1080 * S_), round(1920 * S_)
    if 'subs' in s: return stack(s, t, S_, fine, f)
    if 'pair' not in s: return colour(view(s, t, S_, fine), s['g'], f, ev)
    sd = sides(s, t); pic_ = {k: colour(view(s, t, S_, fine, k), k, f, ev if k == 'day' else 1.08) for k in sd}; a, b, sh, pr = flipstate(s, t)
    if sh != 'line':
        if len(sd) == 1: return pic_[b]
        q = flipstate(s, t + .012)[3] - flipstate(s, t)[3] if t + .012 < s['t1'] else 0; m, d = reveal(sh, pr, abs(q), W, H_, s.get('at', (.5, .5))); return rim(pic_[a] * (1 - m[..., None]) + pic_[b] * m[..., None], d, S_, 4 * pr * (1 - pr))
    p = line(s, t)
    if len(sd) == 1: x = pic_[sd[0]]
    else: v = abs(line(s, t + .008) - line(s, t - .008)) * W; m = np.clip((p * W - np.arange(W)) / max(v, 1) + .5, 0, 1).astype(np.float32)[None, :, None]; x = pic_['day'] * m + pic_['night'] * (1 - m)
    return wipe.handle(x, p, S_) if -.07 < p < 1.07 else x
# ---------- transitions that show both pictures
TWO = dict(sweep=(.15, .19), pushL=(.13, .17), pushR=(.10, .13), pushU=(.10, .13), pushD=(.10, .13), peekL=(.50, .10), peekR=(.50, .10), strips=(.10, .17), vstrips=(.10, .17), iris=(.08, .20), diag=(.09, .15), down=(.09, .15), blinds=(.09, .15), flip=(.14, .17), blink=(.20, .24))
def sig(x, n=2.6): x = np.clip(x, 0, 1); return x ** n / (x ** n + (1 - x) ** n)
def slide(P, off, v, ax):
    """P: pictures side by side along axis ax; cut out one screen at offset off (in px) with v px of motion blur"""
    X = np.concatenate(P, ax); n = P[0].shape[ax]; v = int(round(abs(v)))
    if v > 1: X = cv2.blur(X, (v, 1) if ax else (1, v))
    h, w = P[0].shape[:2]; return cv2.warpAffine(X, np.float32([[1, 0, -off if ax else 0], [0, 1, 0 if ax else -off]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def seam(x, pos, S_, ax):
    """soft shadow on both sides of the joint so the panels read as two sheets"""
    n = x.shape[ax]
    if not -40 * S_ < pos < n + 40 * S_: return x
    k = 1 - .45 * np.exp(-np.abs(np.arange(n) + .5 - pos) / (16 * S_)); return x * (k[None, :, None] if ax else k[:, None, None]).astype(np.float32)
def peekq(u): return float(np.interp(u, [-.50, -.33, -.27, -.13], [0, 1, 1, 0])), sig((u + .15) / .25)
def two(kind, A, B, u, S_, s):
    h, w = A.shape[:2]; sh = .72 / FPS; a_, b_ = TWO[kind]; x = (u + a_) / (a_ + b_); dx = sh / (a_ + b_)
    if kind == 'sweep':                                                 # the sun/moon line: day always left of it, night always right
        f = lambda x: 1.09 - 1.18 * sig(x, 2.2) if s['g'] == 'night' else -.09 + 1.18 * sig(x, 2.2); p, v = f(x), abs(f(x + dx / 2) - f(x - dx / 2)) * w; D, M_ = (A, B) if s['g'] == 'night' else (B, A)
        m = np.clip((p * w - np.arange(w)) / max(v, 1) + .5, 0, 1).astype(np.float32)[None, :, None]; return wipe.handle(D * m + M_ * (1 - m), p, S_)
    if kind[:4] == 'push':
        ax = int(kind[4] in 'LR'); n = w if ax else h; p, v = sig(x), (sig(x + dx / 2) - sig(x - dx / 2)) * n
        if kind[4] in 'LU': return seam(slide([A, B], p * n, v, ax), (1 - p) * n, S_, ax)
        return seam(slide([B, A], (1 - p) * n, v, ax), p * n, S_, ax)
    if kind[:4] == 'peek':                                              # leans one way so the next scene peeks out, comes back, then leaves the other way
        f = lambda u: (lambda c, g: .17 * c * c * (3 - 2 * c) - g)(*peekq(u)); q, v = f(u) * w, (f(u + sh / 2) - f(u - sh / 2)) * w; L = kind[4] == 'L'; q = q if L else -q; y = slide([B, A, B], w - q, v, 1); return seam(y, q if q > 0 else w + q, S_, 1)
    if kind in ('strips', 'vstrips'):
        ax = int(kind == 'strips'); N_ = 5 if ax else 4; n = w if ax else h; m = h if ax else w; y = np.empty_like(A)
        for i in range(N_):
            c = slice(round(i * m / N_), round((i + 1) * m / N_)); c = (c, slice(None)) if ax else (slice(None), c); j = [0, 2, 4, 1, 3][i] if ax else [0, 2, 1, 3][i]; z = x * 1.32 - j * .32 / (N_ - 1); p, v = sig(z), (sig(z + dx * .66) - sig(z - dx * .66)) * n
            y[c] = slide([A[c], B[c]], p * n, v, ax) if i % 2 == 0 else slide([B[c], A[c]], (1 - p) * n, v, ax)
        return y
    if kind in ('iris', 'diag', 'down', 'blinds'): p = sig(x, 1.9); m, d = reveal(kind, p, abs(sig(x + dx / 2, 1.9) - sig(x - dx / 2, 1.9)), w, h, s.get('at', (.5, .5))); return rim(A * (1 - m[..., None]) + B * m[..., None], d, S_, min(4 * p * (1 - p) * 1.6, 1))
    if kind == 'flip':                                                  # the picture turns over like a card
        bg = cv2.resize(cv2.GaussianBlur(cv2.resize(B if u > 0 else A, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 7), (w, h)) * .30; K = 9; acc = np.zeros((h, w, 4), np.float32); F_ = 2.1 * h
        for j in range(K):
            uj = u + sh * ((j + .5) / K - .5); g = np.pi / 2 * (np.clip((uj + a_) / a_, 0, 1) ** 1.9) if u < 0 else -np.pi / 2 * np.exp(-max(uj, 0) * 17) * np.cos(max(uj, 0) * 11); z = 1 - .10 * np.sin(abs(g)) ; c, n_ = np.cos(g), np.sin(g)
            P = np.array([[F_ * c * z, 0, 0], [0, F_ * z, 0], [n_, 0, F_]]); M = np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1]]) @ P @ np.array([[1, 0, -w / 2], [0, 1, -h / 2], [0, 0, 1]]); I = np.dstack([A if u < 0 else B, np.ones((h, w), np.float32)]); acc += cv2.warpPerspective(I, M, (w, h), flags=cv2.INTER_LINEAR)
        acc /= K; return bg * (1 - acc[..., 3:]) + acc[..., :3] * (.55 + .45 * abs(np.cos(np.pi / 2 * (np.clip((u + a_) / a_, 0, 1) ** 1.9 if u < 0 else np.exp(-u * 17)))))
    if kind == 'blink':                                                 # eyelids
        c = sig((u + a_) / (a_ - .03), 2.) if u < 0 else 1 - sig((u - .02) / (b_ - .02), 2.); X, Y = grid(w, h); k = (1 - c) * .80 * (1 - .55 * (2 * X - 1) ** 2 * min(c * 1.6, 1)); d = k - np.abs(Y - .5); return (A if u < 0 else B) * np.clip(d / .05 + .5, 0, 1)[..., None]
    raise KeyError(kind)
def stack(s, t, S_, fine, f):
    """two or three pictures on top of each other; each one shoots in on its own beat, the scene before stays behind them"""
    Q = s['subs']; n = len(Q); H_, W = round(1920 * S_), round(1080 * S_); sh = .72 / FPS; done = [t - q['t0'] > .2 for q in Q]; y = np.zeros((H_, W, 3), np.float32) if all(done) else shot(SH[s['i'] - 1], t, S_, fine, f).copy()
    for i, q in enumerate(Q):
        g = lambda t: sig((t - q['t0'] + .09) / .25)
        if g(t) <= 0: continue
        X = colour(view(q, t, S_, fine), q['g'], f, q.get('ev', 1.)); a, b = round(i * H_ / n), round((i + 1) * H_ / n); o = (H_ - (b - a)) // 2; new = X[o:o + b - a]; p, v = g(t), (g(t + sh / 2) - g(t - sh / 2)) * W; old = y[a:b].copy(); y[a:b] = slide([old, new], p * W, v, 1) if i % 2 == 0 else slide([new, old], (1 - p) * W, v, 1)
    for i in range(1, n):
        if done[i] and done[i - 1] or t > Q[i]['t0'] + .1: c = round(i * H_ / n); e = max(round(4 * S_), 1); y[c - e:c + e] = .96
    return y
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
    if 'path' in w: q = np.array(w['path'], float); v = np.array([np.interp(t, [T(b) for b in q[:, 0]], q[:, k]) for k in (1, 2)] + [v[2]])        # follows something in the picture
    if 'bob' in w: v = v - np.array([0, w['bob'] * abs(np.sin(np.pi * (t - E.B0) / P)), 0])                                                        # hops once per beat
    return v, t - a0
def words(x, t, S_):
    Hh, W = x.shape[:2]; lay = np.zeros((Hh, W, 4), np.float32); on = False
    for w in E.WORDS:
        if not T(w['keys'][0][0]) <= t < T(w['out']) + .12: continue
        on = True; out = np.clip((t - T(w['out'])) / .12, 0, 1); A, B = (wstate(w, t + q * .7 / FPS)[0] for q in (-.4, .6)); K = int(np.clip((np.hypot(*(A - B)[:2]) + abs(A - B)[2] * 540) * S_ / 2, 5, 64)); acc = np.zeros((Hh, W, 4), np.float32); im = word(w['id'])
        for j in range(K):
            tj = t + (j / K - .4) * .7 / FPS; (X, Y, s), a = wstate(w, tj); a = max(a, 0); e = env(tj, 8.); slam = 0 if w.get('still') else np.exp(-17 * a); k = s * (1 + w.get('pop', 1.5) * slam) * (1 + .11 * e.sum()) * (1 + .9 * np.clip((tj - T(w['out'])) / .12, 0, 1) ** 2); r = np.deg2rad(2.2 * (e * SG).sum() * w.get('d', 1) + w.get('r', 0) + 7 * slam); c_, s_ = k * S_ * np.cos(r), k * S_ * np.sin(r); acc += cv2.warpAffine(im, np.float32([[c_, -s_, X * S_ - c_ * 540 + s_ * 960], [s_, c_, Y * S_ - s_ * 540 - c_ * 960]]), (W, Hh), flags=cv2.INTER_LINEAR if k * S_ > .6 else cv2.INTER_AREA)
        acc *= (1 - out) * (1 if w.get('still') else min(a / .05, 1)) / K; lay = lay * (1 - acc[..., 3:]) + acc
    if not on: return x
    al = lay[..., 3]; sd = cv2.warpAffine(al, np.float32([[1, 0, 10 * S_], [0, 1, 24 * S_]]), (W, Hh)); sm = cv2.resize(sd, (W // 4, Hh // 4), interpolation=cv2.INTER_AREA); sd = .38 * cv2.resize(cv2.GaussianBlur(sm, (0, 0), 7 * S_ + .2), (W, Hh)) + .32 * cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2 * S_ + .2), (W, Hh)); return x * (1 - sd[..., None]) * (1 - lay[..., 3:]) + lay[..., :3]
def window(s, t):
    """inside a two-picture transition: (kind, scene before, scene after)"""
    i = s['i']
    if i + 1 < len(SH) and SH[i + 1]['tr'] in TWO and t >= s['t1'] - TWO[SH[i + 1]['tr']][0]: return SH[i + 1]['tr'], s, SH[i + 1]
    if i and s['tr'] in TWO and t < s['t0'] + TWO[s['tr']][1]: return s['tr'], SH[i - 1], s
def frame(f, S_, fine):
    t = (f + .5) / FPS; s = next(q for q in SH if t < q['t1'] or q is SH[-1]); w = window(s, t); x = (two(w[0], shot(w[1], t, S_, fine, f).astype(np.float32), shot(w[2], t, S_, fine, f).astype(np.float32), t - w[2]['t0'], S_, w[2]) if w else shot(s, t, S_, fine, f)).astype(np.float32); m = np.abs(cutmove(s, t)); e = env(t, 13.).sum(); a = (5.5 * e + 9 * min(m[0] + m[1] + m[2] + m[3] / 34, 1)) * S_
    if a > .5: h, w = x.shape[:2]; x[..., 2] = cv2.warpAffine(x[..., 2], np.float32([[1, 0, a], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE); x[..., 0] = cv2.warpAffine(x[..., 0], np.float32([[1, 0, -a], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    x = np.clip(x, 0, 1); x = x * (1 + .06 * e); x = words(x, t, S_)
    if E.BADGE and t > T(E.BADGE[0]): b = T(E.BADGE[0]); k = 1 + .10 * env(t, 8.).sum(); x = badge(np.clip(x, 0, 1).astype(np.float32), (t - b) * 2.2, S_, E.BADGE[1], E.BADGE[2] * k, E.BADGE[3])
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
def used():
    L = {}
    def add(s, t):
        if 'subs' in s:
            if not all(t - q['t0'] > .2 for q in s['subs']): add(SH[s['i'] - 1], t)
            [add(q, t) for q in s['subs'] if t > q['t0'] - .09]; return
        for side in (sides(s, t) if 'pair' in s else (None,)):
            n, X_, _ = moments(s, t, side)
            for x in X_:
                if .04 <= x - int(x) <= .96: L[n, int(x)] = 1
    for f in range(N): t = (f + .5) / FPS; s = next(q for q in SH if t < q['t1'] or q is SH[-1]); w = window(s, t); [add(q, t) for q in (w[1:] if w else (s,))]
    return sorted(L)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'info':
        print('frames', N, 'seconds %.2f' % END, 'pairs of source frames', len(used()))
        for s in [q for s in SH for q in s.get('subs', [s])]: a, b = (float(np.interp(t, s['gt'], s['gs'])) for t in (s['t0'], s['t1'])); print('%5.1f %-7s %.2f s long, footage %.2f-%.2f' % (s['b'], s.get('clip', s.get('pair')), s['t1'] - s['t0'], s.get('s', 0) + a, s.get('s', 0) + b), '' if 'pair' in s or (have(s['clip'])[0] <= s['s'] * 30 and (s['s'] + b) * 30 < have(s['clip'])[-1]) else 'RUNS OUT %d-%d' % (have(s['clip'])[0], have(s['clip'])[-1]))
    elif m == 'flow':
        import ai; os.makedirs(A8 + '/flow', exist_ok=True)
        for n, i in used()[int(sys.argv[2])::int(sys.argv[3])]:
            p = f'{A8}/flow/{n}_{i:05d}.npy'
            if os.path.exists(p): continue
            (a, x), (b, y) = ai.pic(n, i), ai.pic(n, i + 1); W, h, G, D, _ = ai.const(a.shape[1], 1920); f0, f1, k = ai.s.run(ai.X, {'img0': x, 'img1': y, 'timestep': np.full((1, 1, 1, 1), .5, np.float32), 'tenFlow_div': D, 'backwarp_tenGrid': G}); c = a.shape[1] / 2; q = np.stack([f0[0, 0] * c, f0[0, 1] * 960, f1[0, 0] * c, f1[0, 1] * 960, k[0, 0]]); np.save(p + '.tmp.npy', np.stack([cv2.resize(v.astype(np.float32), (W // 2, h // 2), interpolation=cv2.INTER_AREA) for v in q]).astype(np.float16)); os.replace(p + '.tmp.npy', p)
    elif m == 'words':
        os.makedirs(A8 + '/word', exist_ok=True); json.dump({i: [dict(id=i, t=2.6, q=9, x=540, y=960, s=1.)] for i in {w['id'] for w in E.WORDS}}, open(A8 + '/word_' + os.environ.get('EDIT', 'cutsB') + '.json', 'w')); subprocess.run(['node', '../v5/type_shoot.js', A8 + '/word_' + os.environ.get('EDIT', 'cutsB') + '.json', A8 + '/word'], check=True)
    else:
        out, S_ = sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True)
        for r in sys.argv[4:]:
            a, b, *st = map(int, r.split(':'))
            for f in range(a, min(b, N), *(st or [1])):
                if S_ > .6 and os.path.exists(f'{out}/{f:05d}.jpg'): continue
                cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f, S_, S_ > .6), [1, 95])
