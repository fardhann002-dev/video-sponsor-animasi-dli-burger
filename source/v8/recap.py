"""Recap edit: clean cuts with a few graphic ideas on the beat: white cut-out of the next person, small windows with the next picture (also as a negative), strips, a plain colour card with a small picture, a soft smear.
usage: EDIT=cuts7|cuts8 recap.py info | flow part parts | mask part parts | frames outDir scale a:b[:step] ..."""
import os, sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R + '/v8', R + '/v7']; import jj
from look import badge
E, T, P, FPS, N, SH = jj.E, jj.T, jj.P, jj.FPS, jj.N, jj.SH; A7, A8 = jj.A7, jj.A8; REC = None
for i, s in enumerate(SH):                                              # the little pictures on a colour card, one after another
    Q = s.get('cells', [])
    for j, q in enumerate(Q): q['i'] = i; q['sub'] = 1; jj.prep(q, T(q['b']), T(Q[j + 1]['b']) if j + 1 < len(Q) else s['t1'])
OV = E.OVER
for o in OV: o['sub'] = 1; o['i'] = 0; jj.prep(o, T(o['b']), T(o['e']))
# ---------- colour: the footage keeps its own colours (BLUE: how much water and shadows lean to blue, 1 = all the way); the Obara blue is for cards, end cards and covers
BLUE = float(os.environ.get('BLUE', .18))
def guided(m, l, rad, eps):
    """smooths a map but keeps the edges of the picture"""
    B = lambda q: cv2.blur(q, (rad, rad)); ml, mm = B(l), B(m); k = (B(l * m) - ml * mm) / (B(l * l) - ml * ml + eps); return B(k) * l + B(mm - k * ml)
def water(b, g, r, l, sea, leaf):
    """where the picture may turn sea blue: measured on this footage, pond water has green at least as strong as red, concrete and skin have more red; leaves (much more green than red) only partly. sea: a shot's own correction"""
    h, w = l.shape; q = 4 if w > 500 else 2; d = lambda v: cv2.resize(v, (w // q, h // q), interpolation=cv2.INTER_AREA); b, g, r, l = d(b), d(g), d(r), np.maximum(d(l), .04); rad = max(w // q // 40, 3) | 1
    e = lambda v: cv2.GaussianBlur(v / l, (0, 0), w / q / 200); gr, gb = e(g - r), e(g - b); u = gr + .055 + sea + (.55 - l) * .12; m = np.clip((u + .015) / .05, 0, 1) * np.clip((.80 - l) / .24, 0, 1) * (.35 + .65 * np.clip(gb * 8, 0, 1)) * (1 - leaf * np.clip((gr - .09) / .10, 0, 1)); return cv2.resize(np.clip(guided(m, l, rad, 6e-4), 0, 1), (w, h), interpolation=cv2.INTER_LINEAR)
def film(x, kind, ev=1., sea=0., leaf=.55):
    x = x * ev * (1.05 if kind == 'day' else 1.10); Y = (x * np.array([.114, .587, .299], np.float32)).sum(2, keepdims=True); Q = np.clip(Y, 0, 1); Q = Q * Q * (3 - 2 * Q); k = .62 if kind == 'day' else .50; Z = Y + k * (Q - Y); Z = np.minimum(Z, .80 + .18 * np.tanh((Z - .80) / .18)); x = x * (Z / np.maximum(Y, 1e-3))
    b, g, r = x[..., 0], x[..., 1], x[..., 2]; warm = np.clip((r - g - .035) * 9, 0, 1); l = .114 * b + .587 * g + .299 * r
    yel = np.clip((np.minimum(r, g) - b * 1.9 - .18) * 6, 0, 1); free = (1 - warm) * (1 - yel) * BLUE                                    # free = may turn blue: everything that is not skin, red or a strong yellow
    gr = water(b, g, r, l, sea, leaf) * (1 - yel) * BLUE; b = b + gr * (.90 * np.maximum(g - b, 0) + .11 * np.clip(l * 4, 0, 1)); g = g - gr * .13 * g; r = r - gr * .46 * r
    t = free * np.clip(1.25 - l * .95, .18, 1); b = b + t * (.055 + .13 * l); g = g + t * .012; r = r - t * (.010 + .13 * l)                                                                # grey, black and shadows lean to navy
    x = np.stack([b, g, r], 2); l = (x * np.array([.114, .587, .299], np.float32)).sum(2, keepdims=True); x = l + (x - l) * (1.16 if kind == 'day' else 1.10); hi = np.clip((l - .55) / .45, 0, 1); return x + hi * np.array([.016, .004, -.020], np.float32)
_g = {}
def finish(x, f):
    """soft glow, corners a little darker, fine grain"""
    h, w = x.shape[:2]
    if (h, w) not in _g: y, q = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((q / w - .5) * .9, (y / h - .5) * 1.0); _g[h, w] = ((1 - .34 * np.clip((r - .30) / .45, 0, 1) ** 1.5)[..., None].astype(np.float32), np.random.default_rng(1).normal(0, 1, (h + 64, w + 64, 1)).astype(np.float32))
    v, n = _g[h, w]; s = cv2.resize(x, (w // 8, h // 8), interpolation=cv2.INTER_AREA); x = x + cv2.resize(cv2.GaussianBlur(np.clip(s - .74, 0, 1), (0, 0), w / 90), (w, h)) * np.array([.34, .30, .40], np.float32); q = np.random.default_rng(f).integers(0, 64, 2); return np.clip(x * v + n[q[0]:q[0] + h, q[1]:q[1] + w] * .006, 0, 1)
# ---------- pictures
def view(s, t, S_, fine):
    if REC is not None:
        n, X_, _ = jj.moments(s, t)
        for x in X_:
            if .04 <= x - int(x) <= .96: REC[n, int(x)] = 1
        return np.zeros((round(1920 * S_), round(1080 * S_), 3), np.float32)
    return jj.view(s, t, S_, fine)
def pict(s, t, S_, fine): return film(view(s, t, S_, fine), s['g'], s.get('ev', 1.), s.get('sea', 0.), s.get('leaf', .55))
def window(s, t, w, h, S_, fine):
    """the clip cut to w x h pixels (of a 1080 x 1920 screen)"""
    q = max(w / 1080, h / 1920); x = pict(s, t, S_ * q, fine); W, H = max(round(w * S_), 2), max(round(h * S_), 2); X, Y = max((x.shape[1] - W) // 2, 0), max((x.shape[0] - H) // 2, 0); x = x[Y:Y + H, X:X + W]; return x if x.shape[:2] == (H, W) else cv2.resize(x, (W, H))
_s = []
def cutout(n, i):
    """soft mask of whoever is in front"""
    p = f'{A8}/mask/{n}_{i:05d}.png'
    if not os.path.exists(p):
        import onnxruntime as ort
        if not _s: o = ort.SessionOptions(); o.intra_op_num_threads = 1; _s.append(ort.InferenceSession(R + '/models/isnet.onnx', o, providers=['CPUExecutionProvider']))
        im = jj.pic(n, i); x = cv2.cvtColor(cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32); x = (x / max(x.max(), 1) - .5).transpose(2, 0, 1)[None]; y = _s[0].run(None, {_s[0].get_inputs()[0].name: x})[0][0, 0]; y = (y - y.min()) / (y.max() - y.min() + 1e-6); os.makedirs(A8 + '/mask', exist_ok=True); cv2.imwrite(p, (cv2.resize(y, (im.shape[1] // 2, 960)) * 255).astype(np.uint8))
    m = cv2.imread(p, 0); return np.clip((cv2.resize(m, (m.shape[1] * 2, 1920)).astype(np.float32) / 255 - .42) / .22, 0, 1)
NEED = {}
def shape(s, t, S_):
    n, x, _ = jj.where(s, t); i = int(round(x)); NEED[n, i] = 1; W, H = round(1080 * S_), round(1920 * S_)
    if REC is not None: return np.zeros((H, W), np.float32)
    m = cutout(n, i); wd = (m.shape[1] - 1080) / 2; M = np.diag([S_, S_, 1]) @ jj.pose(s, t) @ np.array([[1, 0, -wd], [0, 1, 0], [0, 0, 1.]]); return cv2.warpAffine(m, M[:2], (W, H), flags=cv2.INTER_AREA if S_ < .5 else cv2.INTER_LINEAR)
def smear(x, k, ax, S_):
    k = int(k * S_) | 1
    if k < 3: return x
    return cv2.blur(cv2.blur(x, (k, 1) if ax == 'h' else (1, k)), (k // 2 | 1, 1) if ax == 'h' else (1, k // 2 | 1))
_p = {}
def paper(c, H, W):
    """plain colour card: light in the middle, darker towards the corners, like the posters"""
    if (c, H, W) not in _p:
        y, q = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot((q / W - .5) * 1.0, (y / H - .46) * 1.15) / .74, 0, 1)[..., None] ** 1.5; A, B = (np.array(v[::-1], np.float32) / 255 for v in c); _p[c, H, W] = A * (1 - d) + B * d + np.random.default_rng(2).normal(0, .004, (H, W, 1)).astype(np.float32)
    return _p[c, H, W].copy()
def base(s, t, S_, fine):
    if 'card' not in s: return pict(s, t, S_, fine)
    W, H = round(1080 * S_), round(1920 * S_); x = paper(s['card'], H, W); q = next(q for q in reversed(s['cells']) if t >= q['t0'] or q is s['cells'][0]); w, h, cy = s.get('size', (620, 760, 900)); e = 1 - np.exp(-16 * max(t - s['t0'], 0)); g = .93 + .07 * e + s.get('grow', .014) * (t - s['t0']); w, h = w * g, h * g
    p = window(q, t, w, h, S_, fine); X, Y = round(540 * S_ - p.shape[1] / 2), round(cy * S_ - p.shape[0] / 2); x[Y:Y + p.shape[0], X:X + p.shape[1]] = p; return x
# ---------- how a picture comes in: cut | sil (white cut-out first) | smear | soft (from out of focus) | zin (camera lands on the drop)
OUT = .075
def scene(s, t, S_, fine):
    x = base(s, t, S_, fine); i = s['i']; u = t - s['t0']; nx = SH[i + 1] if i + 1 < len(SH) else None; ax = s.get('ax', 'h')
    if i and s['tr'] == 'smear' and u < .16: x = smear(x, 260 * np.exp(-u * 26), ax, S_) * (1 + .22 * np.exp(-u * 30))
    if i and s['tr'] == 'soft' and u < .42:
        q = 34 * np.exp(-u * 9.5) * S_
        if q > .6: d = 4 if q > 8 else 1; x = cv2.resize(cv2.GaussianBlur(cv2.resize(x, (x.shape[1] // d, x.shape[0] // d), interpolation=cv2.INTER_AREA), (0, 0), q / d), (x.shape[1], x.shape[0]))
    if i and s['tr'] == 'sil' and u < .085: x = x + (.985 - x) * (shape(s, t, S_) * (1 if u < .05 else (.085 - u) / .035))[..., None]
    if nx:
        v = t - nx['t0']
        if nx['tr'] == 'smear' and v > -OUT: k = (v + OUT) / OUT; x = smear(x, 250 * k ** 2, nx.get('ax', 'h'), S_) * (1 + .22 * k)
        if nx['tr'] == 'sil' and v > -nx.get('pre', .10): x = x + (.985 - x) * shape(nx, nx['t0'], S_)[..., None]
    return x
def over(x, t, S_, fine):
    for o in OV:
        if not o['t0'] <= t < o['t1']: continue
        X, Y, w, h = o['box']; u = t - o['t0']; p = window(o, t, w, h, S_, fine)
        if o.get('neg') and (o['neg'] is True or u < o['neg']): p = np.clip(1 - p, 0, 1) * np.array([.90, 1., 1.], np.float32)
        X, Y = round(X * S_), round(Y * S_); H, W = x.shape[:2]; x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + p.shape[1], W), min(Y + p.shape[0], H); x[y0:y1, x0:x1] = p[y0 - Y:y1 - Y, x0 - X:x1 - X]
    return x
# ---------- small clean words
F = '/usr/share/fonts/opentype/inter/'; _t = {}
def line(txt, px, wt, sp):
    if (txt, px, wt, sp) not in _t:
        f = ImageFont.truetype(F + wt + '.otf', px); w = [f.getlength(c) for c in txt]; W = int(sum(w) + sp * px * len(txt)) + 40; im = Image.new('L', (W, int(px * 1.7))); d = ImageDraw.Draw(im); x = 20.
        for k, c in enumerate(txt): d.text((x, px * .18), c, 255, font=f); x += f.getlength(txt[k:k + 2]) - (f.getlength(txt[k + 1]) if k + 1 < len(txt) else 0) + sp * px
        _t[txt, px, wt, sp] = np.asarray(im, np.float32) / 255
    return _t[txt, px, wt, sp]
def titles(x, t, S_):
    H, W = x.shape[:2]
    for q in E.TITLES:
        a, b = T(q['b']), T(q['e'])
        if not a <= t < b: continue
        y = q['y']
        for k, (txt, px, *o) in enumerate(q['lines']):
            o = {**dict(wt='InterDisplay-Bold', sp=-.02, col=(255, 255, 255), gap=1.16), **(o[0] if o else {})}; m = line(txt, px, o['wt'], o['sp']); u = np.clip((t - a - k * .07) / .22, 0, 1); e = 1 - (1 - u) ** 3; out = np.clip((b - t) / .07, 0, 1); w = m.shape[1]; X = q['x'] - 20 if q.get('al', 'l') == 'l' else q['x'] - w / 2 if q['al'] == 'c' else q['x'] - w + 20
            A = np.float32([[S_, 0, X * S_], [0, S_, (y + (1 - e) * px * .55) * S_]]); k_ = cv2.warpAffine(m if S_ > .6 else cv2.GaussianBlur(m, (0, 0), .45 / S_), A, (W, H), flags=cv2.INTER_LINEAR); c0, c1 = int((y - px * .02) * S_), int((y + px * 1.5) * S_); cl = np.zeros_like(k_); cl[max(c0, 0):max(c1, 0)] = 1; k_ = k_ * cl * min(u * 3, 1) * out
            sd = q.get('shade', 1)
            if sd: g = cv2.resize(cv2.GaussianBlur(cv2.resize(k_, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max((3 + 4 * sd) * S_, .4)), (W, H)); x = x * (1 - min(.5 * sd, .8) * np.clip(g * 1.5, 0, 1)[..., None])
            x = x * (1 - k_[..., None]) + np.array(o['col'][::-1], np.float32) / 255 * k_[..., None]; y += px * o['gap']
    return x
def frame(f, S_, fine):
    t = (f + .5) / FPS; s = next(q for q in SH if t < q['t1'] or q is SH[-1]); x = scene(s, t, S_, fine).astype(np.float32); x = over(x.copy(), t, S_, fine)
    if 'card' not in s and REC is None: x = finish(x, f); m = np.abs(jj.cutmove(s, t)).sum(); e = jj.env(t, 13.).sum(); x = x * (1 + .035 * e)
    if REC is not None: return None
    x = titles(x, t, S_)
    if E.BADGE and t > T(E.BADGE[0]): x = badge(np.clip(x, 0, 1).astype(np.float32), (t - T(E.BADGE[0])) * 2.2, S_, *E.BADGE[1:])
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
def dry():
    global REC; REC = {}; fin = globals()['finish']
    for f in range(N): frame(f, .05, False)
    r = sorted(REC); REC = None; return r, sorted(NEED)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'info':
        r, q = dry(); print('frames', N, 'seconds %.2f' % jj.END, 'pairs', len(r), 'cut-outs', len(q), 'shots', len(SH))
        for s in [c for s in SH for c in s.get('cells', [s])] + OV:
            a, b = (float(np.interp(t, s['gt'], s['gs'])) for t in (s['t0'], s['t1'])); h = jj.have(s['clip']); g = set(range(int((s['s'] + a) * 30), int((s['s'] + b) * 30) + 2)) - set(h.tolist())
            if g or '-v' in sys.argv: print('%5.2f %s %.2f s  footage %.2f-%.2f' % (s['b'], s['clip'], s['t1'] - s['t0'], s['s'] + a, s['s'] + b), 'MISSING %d frames' % len(g) if g else '')
    elif m == 'mask': [cutout(*k) for k in dry()[1][int(sys.argv[2])::int(sys.argv[3])]]
    elif m == 'flow':
        import ai; os.makedirs(A8 + '/flow', exist_ok=True)
        for n, i in dry()[0][int(sys.argv[2])::int(sys.argv[3])]:
            p = f'{A8}/flow/{n}_{i:05d}.npy'
            if os.path.exists(p): continue
            (a, x), (b, y) = ai.pic(n, i), ai.pic(n, i + 1); W, h, G, D, _ = ai.const(a.shape[1], 1920); f0, f1, k = ai.s.run(ai.X, {'img0': x, 'img1': y, 'timestep': np.full((1, 1, 1, 1), .5, np.float32), 'tenFlow_div': D, 'backwarp_tenGrid': G}); c = a.shape[1] / 2; q = np.stack([f0[0, 0] * c, f0[0, 1] * 960, f1[0, 0] * c, f1[0, 1] * 960, k[0, 0]]); np.save(p + '.tmp.npy', np.stack([cv2.resize(v.astype(np.float32), (W // 2, h // 2), interpolation=cv2.INTER_AREA) for v in q]).astype(np.float16)); os.replace(p + '.tmp.npy', p)
    else:
        out, S_ = sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True)
        for r in sys.argv[4:]:
            a, b, *st = map(int, r.split(':'))
            for f in range(a, min(b, N), *(st or [1])):
                if S_ > .6 and '-f' not in sys.argv and os.path.exists(f'{out}/{f:05d}.jpg'): continue
                cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f, S_, S_ > .6), [1, 95])
