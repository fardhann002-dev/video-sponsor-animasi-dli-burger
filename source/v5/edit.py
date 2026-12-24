"""Calm speed ramps. Every move (camera, source time) follows the same soft bell-shaped speed curve, so nothing starts or stops abruptly; clips melt into each other in the middle of a move.
usage: edit.py outDir scale 'a:b' ...   renders frames a..b-1 | edit.py need  lists slow-motion in-betweens | edit.py src  extracts source frames | edit.py stab"""
import os, sys, json, subprocess, numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/v5'); from shots import *
cv2.setNumThreads(1); BEAT = 60 / BPM; N = round(END * BEAT * FPS); CA = ROOT + '/vid/v5'; HZ = 960; K_BELL = 1.55; DEF_D = 2.4; SHUT = 1.25; XF = .42
def S(u):
    """0..1 with a bell-shaped speed that starts and ends at exactly zero"""
    u = np.clip(u, 0, 1); k = K_BELL; t = np.tanh(k); q = 1 / np.cosh(k) ** 2; return ((np.tanh(k * (2 * u - 1)) + t) / (2 * k) - u * q) / (t / k - q)
def pose(z, rot, ax, ay, sx, sy, W=1080., H=1920., m=.024):
    """keeps a resting pose inside the picture: raises the zoom only as far as the tilt needs, then slides the lock point"""
    a = np.deg2rad(rot); c, d = abs(np.cos(a)), abs(np.sin(a)); z = max(z, (c * W + d * H) / (W * (1 - 2 * m)), (d * W + c * H) / (H * (1 - 2 * m))); hx, hy = (c * W + d * H) / 2 / z, (d * W + c * H) / 2 / z
    R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); A = np.array([ax * W, ay * H]); C = np.array([W / 2, H / 2]); q = A + R.T @ (C - [sx * W, sy * H]) / z; q = np.array([np.clip(q[0], m * W + hx, W - m * W - hx), np.clip(q[1], m * H + hy, H - m * H - hy)]); S0 = C - z * R @ (q - A); return z, S0[0] / W, S0[1] / H
class Clip:
    def __init__(s, i):
        s.i, s.d = i, SHOTS[i]; s.name = s.d['clip']; k = s.k = [list(q) + [DEF_D] * (10 - len(q)) for q in s.d['keys']]; nx = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
        s.cin = dict(dz=0, rot=0, dx=0, dy=0, so=0, si=0, D=DEF_D) | s.d['cut']; s.cout = dict(dz=0, rot=0, dx=0, dy=0, so=0, si=0, D=DEF_D) | nx['cut'] if nx else None
        s.ci = k[0][0] - s.cin['D'] / 2; s.co = nx['keys'][0][0] - s.cout['D'] / 2 if nx else END; s.a = max(s.ci, 0) if i else 0; s.b = s.co
        g = s.t = np.arange(min(s.a, s.ci) - 1.2, s.b + 1.2, 1 / HZ / BEAT); s.Si = S((g - (k[0][0] - s.cin['D'])) / s.cin['D']); s.So = S((g - (nx['keys'][0][0] - s.cout['D'])) / s.cout['D']) if nx else 0 * g
        mv = [S((g - (q[0] - q[9])) / q[9]) for q in k[1:]]; mix = lambda c: k[0][c] + 0 * g + sum((q[c] - p[c]) * m for p, q, m in zip(k, k[1:], mv))
        v = mix(2) * (1 if k[-1][1] >= k[0][1] else 1); base = np.cumsum(v) / HZ; at = lambda b: np.interp(b, g, base); s.src = k[0][1] + base - at(k[0][0]) + sum((q[1] - p[1] - at(q[0]) + at(p[0])) * m for p, q, m in zip(k, k[1:], mv))
        s.src = s.src - s.cin['si'] * (1 - s.Si) + s.cout['so'] * s.So if nx else s.src - s.cin['si'] * (1 - s.Si)
        for q in k: q[3], q[7], q[8] = pose(*q[3:9])
        z = lambda c: np.log2(np.array([q[c] for q in k])); L = z(3); s.z = L[0] + 0 * g + sum((L[j + 1] - L[j]) * m for j, m in enumerate(mv)) + .030 * (g - k[0][0]) * BEAT
        s.rot, s.ax, s.ay, s.sx, s.sy = (mix(c) for c in (4, 5, 6, 7, 8)); c = s.cin; o = s.cout or dict(dz=0, rot=0, dx=0, dy=0)
        s.D = {n: -c[n] * (1 - s.Si) + o[n] * s.So for n in ('dz', 'rot', 'dx', 'dy')}
        p = f'{CA}/stab/{s.name}.npz'; s.fps = 30.
        if os.path.exists(p):
            q = np.load(p); s.t0 = float(q['t0']); s.fps = float(q['fps']); s.n = int(q['n']); fr = np.arange(np.floor(g[0] * BEAT * FPS), g[-1] * BEAT * FPS); si = np.interp(fr / FPS / BEAT, g, s.src) * s.fps; P = np.stack([np.interp(si, q['idx'], q['path'][:, j]) for j in range(3)], 1); sg = s.d['stab']; r = int(sg * 3); w = np.exp(-.5 * (np.arange(-r, r + 1) / sg) ** 2); w /= w.sum()
            E = np.concatenate([2 * P[:1] - P[r:0:-1], P, 2 * P[-1:] - P[-2:-r - 2:-1]]) if len(P) > r + 2 else np.pad(P, ((r, r), (0, 0)), 'edge'); s.cor = np.stack([np.convolve(E[:, j], w, 'valid') for j in range(3)], 1) - P; s.cor = np.clip(s.cor, [-.06, -.06, -.03], [.06, .06, .03]); s.cfr = fr
        else: s.cor = None
    def at(s, beat, f=1.):
        """source second, 2x3 matrix (for a 1080x1920 picture) at a beat; f scales the cut move (1 background, lock factor for the subject)"""
        q = lambda a: float(np.interp(beat, s.t, a)); W, H = 1080., 1920.; z = q(s.z) + f * q(s.D['dz']); a = np.deg2rad(q(s.rot) + f * q(s.D['rot'])); k = 2 ** z; c, d = k * np.cos(a), k * np.sin(a); R = np.array([[c, -d], [d, c]]); A = np.array([q(s.ax) * W, q(s.ay) * H]); P = np.array([(q(s.sx) + f * q(s.D['dx'])) * W, (q(s.sy) + f * q(s.D['dy'])) * H]); M = np.concatenate([R, (P - R @ A)[:, None]], 1)
        if s.cor is not None:
            fr = beat * BEAT * FPS; x, y, r = (float(np.interp(fr, s.cfr, s.cor[:, j])) for j in range(3)); cr, sr = np.cos(r), np.sin(r); C = np.array([W / 2, H / 2]); Q = np.array([[cr, -sr], [sr, cr]]); T = np.array([x * W, y * W]) + C - Q @ C; M = np.concatenate([M[:, :2] @ Q, (M[:, :2] @ T + M[:, 2])[:, None]], 1)
        return q(s.src), M
CL = [Clip(i) for i in range(len(SHOTS))]
for p, q in zip(CL, CL[1:]):                         # the lock point glides from where it was to where it will be, straight through the cut
    for n, j in (('dx', 7), ('dy', 8), ('rot', 4)): e = q.k[0][j] - p.k[-1][j]; p.D[n] = p.D[n] + e * p.So; q.D[n] = q.D[n] - e * (1 - q.Si)
def on(beat): return next((c for c in CL if beat < c.b), CL[-1])
# ---------- source pictures
_c = {}
def pic(name, i):
    k = (name, i)
    if k not in _c:
        if len(_c) > 90: [_c.pop(q) for q in list(_c)[:30]]
        im = cv2.imread(f'{CA}/src/{name}/{i:05d}.jpg'); assert im is not None, k; _c[k] = im
    return _c[k]
_f = {}
def flow(name, i):
    k = (name, i)
    if k not in _f:
        if len(_f) > 24: _f.clear()
        a, b = pic(name, i), pic(name, i + 1); ga, gb = (cv2.cvtColor(cv2.resize(x, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); up = lambda fl: cv2.GaussianBlur(cv2.resize(fl, (a.shape[1], a.shape[0])), (0, 0), 3) * 2; _f[k] = up(d.calc(ga, gb, None)), up(d.calc(gb, ga, None))
    return _f[k]
YX = None
def mid(name, i, f):
    global YX
    if f < .02: return pic(name, i)
    if f > .98: return pic(name, i + 1)
    a, b = pic(name, i), pic(name, i + 1); ab, ba = flow(name, i); f = float(f)
    if YX is None: YX = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    w = lambda im, fl: cv2.remap(im, YX[1] + fl[..., 0], YX[0] + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w(a, -(1 - f) * f * ab + f * f * ba), 1 - f, w(b, (1 - f) ** 2 * ab - f * (1 - f) * ba), f, 0)
def slow(name, x, fine):
    """picture at fractional frame x; fine: AI in-between if it was prepared"""
    i = int(np.floor(x)); q = int(round((x - i) * 16)); i, q = (i + 1, 0) if q == 16 else (i, q)
    if q == 0: return pic(name, i)
    p = f'{CA}/ai/{name}_{i:05d}_{q:02d}.jpg'
    if fine and os.path.exists(p): return cv2.imread(p)
    return mid(name, i, x - np.floor(x)) if not fine else mid(name, i, q / 16)
LIN = ((np.arange(256) / 255.) ** 2.2).astype(np.float32)
_s = []
def mask(name, i):
    p = f'{CA}/mask/{name}_{i:05d}.png'
    if not os.path.exists(p):
        import onnxruntime as ort
        if not _s: o = ort.SessionOptions(); o.intra_op_num_threads = 1; _s.append(ort.InferenceSession(ROOT + '/models/isnet.onnx', o, providers=['CPUExecutionProvider']))
        im = pic(name, i); x = cv2.cvtColor(cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32); x = (x / max(x.max(), 1) - .5).transpose(2, 0, 1)[None]; y = _s[0].run(None, {_s[0].get_inputs()[0].name: x})[0][0, 0]; y = (y - y.min()) / (y.max() - y.min() + 1e-6); os.makedirs(CA + '/mask', exist_ok=True); cv2.imwrite(p, (cv2.resize(y, (540, 960)) * 255).astype(np.uint8))
    return np.clip((cv2.resize(cv2.imread(p, 0), (1080, 1920)).astype(np.float32) / 255 - .35) / .4, 0, 1)
def soft_mask(name, x):
    i = int(np.floor(x)); f = x - i; return mask(name, i) * (1 - f) + mask(name, i + 1) * f if .02 < f else mask(name, i)
_g = {}
def grade(x, kind, seed):
    H, W = x.shape[:2]
    if 'v' not in _g:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx / W - .5) * .95, (yy / H - .5) * 1.05); _g['v'] = (1 - .52 * np.clip((r - .27) / .52, 0, 1) ** 1.5)[..., None].astype(np.float32); _g['n'] = np.random.default_rng(1).normal(0, 1, (H + 64, W + 64, 1)).astype(np.float32); _g['s'] = np.clip(1.15 - yy / H * 2.1, 0, 1)[..., None].astype(np.float32)
    ex, ct, sat = (1.07, .56, 1.17) if kind == 'day' else (1.04, .58, 1.03); x = x * ex
    Y = (x * np.array([.114, .587, .299], np.float32)).sum(2, keepdims=True); Q = np.clip(Y, 0, 1); Q = Q * Q * (3 - 2 * Q); Y2 = Y + ct * (Q - Y); Y2 = np.minimum(Y2, .78 + .19 * np.tanh((Y2 - .78) / .19)); x = x * (Y2 / np.maximum(Y, 1e-3)); x = Y2 + (x - Y2) * sat
    b, g, r = x[..., :1], x[..., 1:2], x[..., 2:]; gr = np.clip((g - np.maximum(r, b)) * 6, 0, 1); b = b + gr * .17 * g; r = r - gr * .15 * r
    ch = np.maximum(np.maximum(b, g), r) - np.minimum(np.minimum(b, g), r); nt = np.clip(1 - ch * 5, 0, 1)
    if kind == 'day': sky = _g['s'] * np.clip((Y2 - .60) / .22, 0, 1) * nt; sky = cv2.resize(cv2.GaussianBlur(cv2.resize(sky, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), W / 60), (W, H))[..., None] * np.clip((Y2 - .52) / .3, 0, 1); r, g, b = r * (1 - .30 * sky), g * (1 - .11 * sky), b * (1 - .04 * sky)
    sh = np.clip(1 - Y2 * 1.8, 0, 1) ** 1.2; hi = np.clip((Y2 - .5) / .5, 0, 1); b = b + sh * .050 - hi * .030; g = g + sh * .030; r = r - sh * .018 + hi * .020; x = np.concatenate([b, g, r], 2)
    s = cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA); glow = cv2.GaussianBlur(np.clip(s - .70, 0, 1), (0, 0), W / 100); x = x + cv2.resize(glow, (W, H)) * np.array([.28, .34, .44], np.float32)
    q = np.random.default_rng(seed).integers(0, 64, 2); return np.clip(x * _g['v'] + _g['n'][q[0]:q[0] + H, q[1]:q[1] + W] * .007, 0, 1)
CR = np.array([[0, 1080, 0, 1080, 540], [0, 0, 1920, 1920, 960], [1] * 5], np.float64)
def moved(c, b0, b1): return np.abs((c.at(b0)[1] - c.at(b1)[1]) @ CR).max(), abs(c.at(b0)[0] - c.at(b1)[0]) * c.fps
def view(M, S_): Q = M.copy(); Q *= S_; return Q.astype(np.float32)
def expose(c, b, S_, fine):
    """one clip at one moment, in linear light, averaged over the open shutter"""
    W, H = round(1080 * S_), round(1920 * S_); fb = 1 / (BEAT * FPS); lo, hi = b - SHUT / 2 * fb, b + SHUT / 2 * fb; disp, ds = moved(c, lo, hi); K = int(np.clip(disp * S_ / 4, 1, 22)); M_ = 1 if ds < .55 else int(np.clip(np.ceil(ds * 2.2), 2, 14)); K = max(K, M_) if M_ > 1 else K
    bt = lo + (hi - lo) * (np.arange(K) + .5) / K; acc = np.zeros((H, W, 3), np.float32); last = c.n - 1.01; prev = None
    for j, q in enumerate(bt):
        g = int(j * M_ / K); qs = lo + (hi - lo) * (g + .5) / M_
        if g != prev: x = float(np.clip(c.at(qs)[0] * c.fps, 0, last)); im = slow(c.name, x, fine) if M_ == 1 else (pic(c.name, int(round(x))) if ds > 9 else mid(c.name, int(x), x - int(x))); L = cv2.LUT(im, LIN); prev = g
        acc += cv2.warpAffine(L, view(c.at(q)[1], S_), (W, H), flags=cv2.INTER_CUBIC if K == 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return np.power(np.clip(acc / K, 0, 1), 1 / 2.2) * c.d.get('ev', 1)
def words(f):
    """3D words on screen in frame f, carried along by the camera of the clip they belong to"""
    b = (f + .5) / (BEAT * FPS); L = []
    for t in TEXT:
        if not t['a'] <= b < t['b']: continue
        c = next(k for k in CL if k.name == t['clip']); it = dict(id=t['id'], t=(b - t['a']) * BEAT, q=(t['b'] - b) * BEAT, x=t['x'], y=t['y'], s=1., r=0.)
        if 'clip2' in t: it['flip'] = (b - t['flip']) * BEAT                      # day turns into night: stays put, only the letters roll over
        else:
            A, B = (np.vstack([c.at(q)[1], [0, 0, 1]]) for q in (min(b, c.b + .4), t['ref'])); R = A @ np.linalg.inv(B); z = np.hypot(R[0, 0], R[1, 0]); x, y = (R @ [t['x'], t['y'], 1])[:2]; k = t.get('k', .55); it.update(x=t['x'] + (x - t['x']) * k, y=t['y'] + (y - t['y']) * k, s=float(z ** k), r=float(np.arctan2(R[1, 0], R[0, 0]) * k))
        L.append(({k: round(v, 5) if isinstance(v, float) else v for k, v in it.items()}, t))
    return L
def lay(x, f, S_):
    """puts the rendered 3D words (type_shoot.js) into the picture, with a soft shadow, behind the person where asked"""
    p = f'{ROOT}/vid/v6/type/{f:05d}.png'; W_ = words(f)
    if not W_ or not os.path.exists(p): return x
    H, W = x.shape[:2]; t = cv2.resize(cv2.imread(p, -1), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = t[..., 3:]; b = (f + .5) / (BEAT * FPS)
    if any(q['behind'] for _, q in W_ if 'behind' in q): c = next(k for k in CL if k.name == W_[0][1]['clip']); s_, M = c.at(b); m = cv2.warpAffine(soft_mask(c.name, float(np.clip(s_ * c.fps, 0, c.n - 1.01))), view(M, S_), (W, H), flags=cv2.INTER_LINEAR); a = a * (1 - cv2.GaussianBlur(m, (0, 0), 1.2 * S_ + .3))[..., None]
    sh = cv2.warpAffine(a[..., 0], np.float32([[1, 0, 12 * S_], [0, 1, 26 * S_]]), (W, H)); sh = .30 * cv2.GaussianBlur(sh, (0, 0), 34 * S_) + .28 * cv2.GaussianBlur(sh, (0, 0), 9 * S_); return x * (1 - sh[..., None]) * (1 - a) + t[..., :3] * a
def frame(f, S_, fine):
    b = (f + .5) / (BEAT * FPS); c = on(b); o = None
    if c.i and b - c.a < XF: o, k = CL[c.i - 1], .5 + (b - c.a) / XF / 2
    elif c.i + 1 < len(CL) and c.b - b < XF: o, k = CL[c.i + 1], .5 + (c.b - b) / XF / 2
    x = grade(expose(c, b, S_, fine).astype(np.float32), c.d.get('g', 'day'), f)
    if o is not None: k = k * k * (3 - 2 * k); x = x * k + grade(expose(o, b, S_, fine).astype(np.float32), o.d.get('g', 'day'), f) * (1 - k)
    return (np.clip(lay(x, f, S_), 0, 1) * 255 + .5).astype(np.uint8)
def ranges():
    """source frames used per clip"""
    R = {}
    for c in CL:
        x = c.src[(c.t >= c.a - XF - .05) & (c.t <= c.b + XF + .05)]; lo, hi = R.get(c.name, (1e9, -1)); R[c.name] = min(lo, x.min()), max(hi, x.max())
    return R
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'info':
        print('frames', N, 'seconds', N / FPS)
        for c in CL: print(c.name, 'beats %.2f-%.2f' % (c.a, c.b), 'src %.2f..%.2f' % ranges()[c.name], 'zoom', [tuple(round(float(q[j]), 2) for j in (3, 7, 8)) for q in c.k])
    elif mode == 'type': J = {f'{f:05d}': [w for w, _ in words(f)] for f in range(N)}; json.dump({k: v for k, v in J.items() if v}, open(sys.argv[2], 'w')); print(sum(map(bool, J.values())), 'frames with words')
    elif mode == 'src':
        for n, (a, b) in ranges().items():
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            v = f'{ROOT}/vid/dl2/IMG_{n}.MOV'; p = np.sort([float(q.strip(',')) for q in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.split() if q.strip(',')]); fps = 1 / np.median(np.diff(p)); i0, i1 = max(0, int(a * fps) - 3), min(len(p) - 1, int(b * fps) + 4); d = f'{CA}/src/{n}'; os.makedirs(d, exist_ok=True)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-ss', '%.4f' % max(p[i0] - .012, 0), '-i', v, '-frames:v', str(i1 - i0 + 1), '-fps_mode', 'passthrough', '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1', '-q:v', '2', '-start_number', str(i0), f'{d}/%05d.jpg'], check=True)
            idx = np.arange(i0, i1 + 1); g = [cv2.resize(cv2.imread(f'{d}/{k:05d}.jpg', 0), (360, 640), interpolation=cv2.INTER_AREA) for k in idx]; P = [np.zeros(3)]
            for u, w in zip(g, g[1:]):
                q = cv2.goodFeaturesToTrack(u, 400, .01, 9); r, st, _ = cv2.calcOpticalFlowPyrLK(u, w, q, None, winSize=(21, 21), maxLevel=4); ok = st[:, 0] > 0; M, _ = cv2.estimateAffinePartial2D(q[ok], r[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5) if ok.sum() > 8 else (None, None)
                if M is None: P.append(P[-1]); continue
                C = M @ np.array([180, 320, 1.]) - [180, 320]; P.append(P[-1] + [C[0] / 360, C[1] / 360, np.arctan2(M[1, 0], M[0, 0])])
            os.makedirs(CA + '/stab', exist_ok=True); np.savez(f'{CA}/stab/{n}.npz', idx=idx, path=np.array(P), fps=fps, t0=p[0], n=i1 + 1); print(n, i0, i1, 'of', len(p), 'fps %.3f' % fps, flush=True)
    elif mode == 'need':
        fb = 1 / (BEAT * FPS); L = {}
        for f in range(N):
            b = (f + .5) * fb; c = on(b); q = [c] + ([CL[c.i - 1]] if c.i and b - c.a < XF else []) + ([CL[c.i + 1]] if c.i + 1 < len(CL) and c.b - b < XF else [])
            for k in q:
                if moved(k, b - SHUT / 2 * fb, b + SHUT / 2 * fb)[1] >= .55: continue
                x = float(np.clip(k.at(b)[0] * k.fps, 0, k.n - 1.01)); i = int(np.floor(x)); r = int(round((x - i) * 16))
                if 0 < r < 16: L[(k.name, i, r)] = 1
        print('\n'.join('%s %d %d' % k for k in L))
    else:
        out, S_, fine = mode, float(sys.argv[2]), float(sys.argv[2]) > .6; os.makedirs(out, exist_ok=True)
        for r in sys.argv[3:]:
            a, b = map(int, r.split(':'))
            for f in range(a, min(b, N)):
                if fine and os.path.exists(f'{out}/{f:05d}.jpg') and '--new' not in sys.argv: continue
                cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f, S_, fine), [cv2.IMWRITE_JPEG_QUALITY, 95])
