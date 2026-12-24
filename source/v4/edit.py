"""Speed-ramp editor for video 4. usage: edit.py outDir scale cellA cellB   (frames of cells A..B-1)
Every frame is the average of up to 28 samples taken while the shutter is open: source time and camera both move during the exposure."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, subprocess, numpy as np, cv2
sys.path.insert(0, ROOT + '/v4'); from cells import C, B
cv2.setNumThreads(1); FPS = 30.
hit = [0]
for c in C: hit.append(hit[-1] + round(c[2] * B))
N = hit[-1]; RO = 3
def rin(i): return 0 if i >= len(C) else (6 if C[i][8].get('lock') else 4) if C[i][4] not in ('ramp',) else 0
def rlen(i): return C[i][8].get('r', 6)
def dur(f, _c={}):
    if f not in _c: _c[f] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/vid/{f}.MOV'], capture_output=True, text=True).stdout)
    return _c[f]
io = lambda u: u ** 3 * (u * (6 * u - 15) + 10)
P = 2.3
def cam(kind, side, e):
    """camera offset: log2 zoom, rotation, x, y   (side: out = leaving, in = arriving; e 1 = furthest from rest)"""
    s = 1 if side == 'out' else -1
    return {'in': (s * .95 * e, 0, 0, 0), 'out': (-s * .85 * e, 0, 0, 0), 'L': (.12 * e, s * 2 * e, -s * 1.05 * e, 0), 'R': (.12 * e, -s * 2 * e, s * 1.05 * e, 0),
            'U': (.12 * e, 0, 0, -s * .8 * e), 'D': (.12 * e, 0, 0, s * .8 * e), 'spin': (.55 * e, s * 75 * e, 0, 0), 'match': (0, 0, 0, 0)}[kind]
def owner(f):
    """cell on screen at (float) frame f"""
    for i in range(len(C)):
        nxt = hit[i + 1] - (rin(i + 1) if i + 1 < len(C) and C[i + 1][4] != 'ramp' else 0)
        if f < nxt: return i
    return len(C) - 1
def state(i, f):
    """source second + camera (zoom, rot, x, y) + how hard the camera rushes, for cell i at frame f"""
    clip, t0, _, v, mv, z0, ax, ay, ex = C[i]; h, e = hit[i], hit[i + 1]; last = i + 1 >= len(C); nx = None if last else C[i + 1]; D = dur(clip); z = np.log2(z0); r = x = y = 0.; rush = 0.
    if f < h and mv == 'ramp': return state(i - 1, f)
    if f < h:                                             # arriving after a cut
        n = rin(i) or 4; u = (h - f) / n; q = max(u, 0) ** P
        s = t0 - ((t0 - ex['from']) * q if mv == 'match' else min(.9, t0) * q * (.10 if ex.get('lock') else .8)); dz, dr, dx, dy = cam(mv, 'in', q); return max(s, 0), z + dz, r + dr, x + dx, y + dy, q, ax, ay
    k = f - h; s = t0 + v * k / FPS; z += .0032 * k - .055 * np.exp(-k / 2.2) * (1 if h else 0) + (.7 * max(1 - k / 4, 0) ** P if i == 0 else 0); hold_end = e - (rlen(i + 1) if nx and nx[4] == 'ramp' else RO + (rin(i + 1) or 4) if nx else 4)
    if 'pulse' in ex and abs(k - ex['pulse']) < 5:         # extra hit: background jumps, subject stays
        d = k - ex['pulse']; rush = ((d + 4) / 4 if d < 0 else 1 - d / 5) if d > -4 else 0; rush = max(rush, 0) ** P; z += .62 * rush; r += 5 * rush
    if nx and nx[4] == 'ramp' and f > hold_end:           # same clip: real speed ramp to the next hit
        u = (f - hold_end) / (e - hold_end); s0 = t0 + v * (hold_end - h) / FPS; g = io(min(u, 1)); s = s0 + (nx[1] - s0) * g; b = np.sin(np.pi * u) ** 2
        dirn = 1 if i % 2 else -1; z = z * (1 - g) + np.log2(nx[5]) * g + .16 * b - .055 * g; return s, z, dirn * 3.5 * b, 0, 0, b, ax + (nx[6] - ax) * g, ay + (nx[7] - ay) * g
    if f > hold_end:                                      # leaving into a cut
        end = e - (rin(i + 1) or 4) if nx else e; u = min((f - hold_end) / (end - hold_end), 1.05); q = u ** P; kind = nx[4] if nx else 'in'
        s = s + ((nx[8]['prev_to'] - s) * io(min(u, 1)) if kind == 'match' else .7 * q); dz, dr, dx, dy = cam(kind, 'out', q); return min(s, D - .07), z + dz, dr, dx, dy, q, ax, ay
    return min(s, D - .07), z, r, x, y, rush, ax, ay
def mat(z, r, x, y, ax, ay, W, H, k=1.):
    a = np.deg2rad(r * k); s = 2 ** (z * k if k < 1 else z); A, Bb = ax * W, ay * H; c, d = s * np.cos(a), s * np.sin(a)
    return np.array([[c, -d, A - c * A + d * Bb + x * W * k], [d, c, Bb - d * A - c * Bb + y * H * k]], np.float32)
# --- picture
def flow_mid(a, b, f):
    if f < .05: return a
    if f > .95: return b
    s = .5; ga, gb = (cv2.cvtColor(cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b)); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    up = lambda fl: cv2.GaussianBlur(cv2.resize(fl, (a.shape[1], a.shape[0])), (0, 0), 3) / s
    ab, ba = up(d.calc(ga, gb, None)), up(d.calc(gb, ga, None)); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); f = float(f)
    w = lambda im, fl: cv2.remap(im, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w(a, -(1 - f) * f * ab + f * f * ba), 1 - f, w(b, (1 - f) ** 2 * ab - f * (1 - f) * ba), f, 0)
LIN = ((np.arange(256) / 255.) ** 2.2).astype(np.float32)
_sess = []
def mask(clip, idx, im):
    near = [k for k in (idx, idx - 1, idx + 1, idx - 2, idx + 2) if os.path.exists(f'{ROOT}/vid/v4/mask{im.shape[1]}/{os.path.basename(clip)}_{k:05d}.png')]; idx = near[0] if near else idx     # one cutout serves 5 source frames
    p = f'{ROOT}/vid/v4/mask{im.shape[1]}/{os.path.basename(clip)}_{idx:05d}.png'
    if os.path.exists(p): m = cv2.imread(p, 0)
    else:
        import onnxruntime as ort
        if not _sess: o = ort.SessionOptions(); o.intra_op_num_threads = 1; _sess.append(ort.InferenceSession(ROOT + '/models/isnet.onnx', o, providers=['CPUExecutionProvider']))
        x = cv2.cvtColor(cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32); x = (x / max(x.max(), 1) - .5).transpose(2, 0, 1)[None]
        y = _sess[0].run(None, {_sess[0].get_inputs()[0].name: x})[0][0, 0]; y = (y - y.min()) / (y.max() - y.min() + 1e-6); m = (cv2.resize(y, (540, 960)) * 255).astype(np.uint8); os.makedirs(os.path.dirname(p), exist_ok=True); cv2.imwrite(p, m)
    m = cv2.resize(m, (im.shape[1], im.shape[0])).astype(np.float32) / 255; return np.clip((m - .35) / .4, 0, 1)
def clean_bg(im, m):
    """remove the subject from the background (soft fill), so that the rushing background has no ghost"""
    H, W = m.shape; k = 8; d = cv2.dilate(m, np.ones((25, 25))); w = cv2.resize(1 - d, (W // k, H // k), interpolation=cv2.INTER_AREA)[..., None]; s = cv2.resize(im, (W // k, H // k), interpolation=cv2.INTER_AREA).astype(np.float32); num = s * w; den = w.copy(); out = s * w; have = w.copy()
    for sg in (3, 8, 20, 50): a = cv2.GaussianBlur(num, (0, 0), sg); b = cv2.GaussianBlur(den, (0, 0), sg)[..., None] + 1e-5; need = np.clip(1 - have, 0, 1); out += need * a / b * np.clip(b * 8, 0, 1); have += need * np.clip(b * 8, 0, 1)
    f = cv2.resize(out / np.maximum(have, 1e-3), (W, H)); e = cv2.GaussianBlur(d, (0, 0), 6)[..., None]; return np.clip(im * (1 - e) + f * e, 0, 255).astype(np.uint8)
_g = {}
def grade(x, kind):
    """x: float 0..1 (display). Teal shadows and sky, warm skin and fish, darker corners."""
    H, W = x.shape[:2]
    if 'v' not in _g:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx / W - .5) * .95, (yy / H - .5) * 1.05); _g['v'] = (1 - .50 * np.clip((r - .30) / .5, 0, 1) ** 1.6)[..., None].astype(np.float32); _g['n'] = np.random.default_rng(1).normal(0, 1, (H + 64, W + 64, 1)).astype(np.float32); _g['i'] = 0
        _g['s'] = np.clip(1.15 - yy / H * 2.1, 0, 1)[..., None].astype(np.float32)
    ex, ct, sat = (1.03, .62, 1.20) if kind == 'day' else (1.08, .58, 1.03); x = x * ex
    Y = (x * np.array([.114, .587, .299], np.float32)).sum(2, keepdims=True); S = np.clip(Y, 0, 1); S = S * S * (3 - 2 * S); Y2 = Y + ct * (S - Y); Y2 = np.minimum(Y2, .80 + .20 * np.tanh((Y2 - .80) / .20)); x = x * (Y2 / np.maximum(Y, 1e-3)); x = Y2 + (x - Y2) * sat
    b, g, r = x[..., :1], x[..., 1:2], x[..., 2:]; gr = np.clip((g - np.maximum(r, b)) * 6, 0, 1); b = b + gr * .16 * g; r = r - gr * .14 * r                      # greens go teal
    chroma = np.maximum(np.maximum(b, g), r) - np.minimum(np.minimum(b, g), r); nt = np.clip(1 - chroma * 5, 0, 1); sky = _g['s'] * np.clip((Y2 - .60) / .22, 0, 1) * nt if kind == 'day' else 0 * Y2; sky = cv2.resize(cv2.GaussianBlur(cv2.resize(sky, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), W / 60), (W, H))[..., None] * np.clip((Y2 - .52) / .3, 0, 1)   # white sky -> soft teal gradient
    sh = np.clip(1 - Y2 * 1.8, 0, 1) ** 1.2; hi = np.clip((Y2 - .5) / .5, 0, 1); b = b + sh * .050 - hi * .030; g = g + sh * .030; r = r - sh * .018 + hi * .020
    r, g, b = r * (1 - .30 * sky), g * (1 - .11 * sky), b * (1 - .04 * sky); x = np.concatenate([b, g, r], 2)
    s = cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA); glow = cv2.GaussianBlur(np.clip(s - .74, 0, 1), (0, 0), W / 110); x = x + cv2.resize(glow, (W, H)) * np.array([.26, .32, .42], np.float32)
    x = x * _g['v']; _g['i'] += 1; q = np.random.default_rng(_g['i']).integers(0, 64, 2); return np.clip(x + _g['n'][q[0]:q[0] + H, q[1]:q[1] + W] * .008, 0, 1)
def stamp(im, name, W, H):
    if name not in _g: t = cv2.imread(f'{ROOT}/v4/{name}', cv2.IMREAD_UNCHANGED); _g[name] = cv2.resize(t, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    t = _g[name]; a = t[..., 3:] / 255; return (im * (1 - a) + t[..., :3] * a).astype(np.uint8)
def frames_of(i):
    return [f for f in range(N) if owner(f) == i]
def run(i, out, S):
    clip, *_ , ex = C[i]; ax, ay = C[i][6:8]; W, H = int(1080 * S), int(1920 * S); F = frames_of(i); D = dur(clip); nf = int(D * FPS) - 1; jobs = {}; need = {}; lock = bool(ex.get('lock') or 'pulse' in ex); lf = (lambda f: f <= hit[i] or ('pulse' in ex and abs(f - hit[i] - ex['pulse']) < 6) or (i + 1 < len(C) and C[i + 1][4] != 'ramp' and f >= hit[i + 1] - RO - rin(i + 1) - 1)) if lock else (lambda f: False); kind = ex.get('g', 'day')
    for f in F:
        a, b = state(i, f - .46), state(i, f + .46); c = state(i, f); Ma, Mb = (mat(*q[1:5], *q[6:8], W, H) for q in (a, b)); cr = np.array([[0, W, 0, W, W / 2], [0, 0, H, H, H / 2], [1] * 5], np.float32); disp = np.abs((Ma - Mb) @ cr).max() / S; ds = abs(b[0] - a[0]) * FPS
        K = int(np.clip(max(disp / 9, ds * 1.6), 1, 28)); hold = K == 1 or (c[5] < .001 and disp < 9 and ds < 1.2)
        if hold: q = c[0] * FPS; k = min(int(q), nf - 1); jobs[f] = ('hold', k, q - k, c); need.setdefault(k, []); need.setdefault(k + 1, []); continue
        jobs[f] = ('rush', K)
        for j in range(K): st = state(i, f - .46 + .92 * (j + .5) / K); need.setdefault(int(np.clip(round(st[0] * FPS), 0, nf)), []).append((f, st))
    lo, hi = min(need), max(need); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', '%.3f' % max(lo / FPS - .001, 0), '-i', f'{ROOT}/vid/{clip}.MOV', '-vf', f'fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H},setsar=1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    keep = {}; hk = {k for j in jobs.values() if j[0] == 'hold' for k in (j[1], j[1] + 1)}; acc = {f: np.zeros((H, W, 3), np.float32) for f in F if jobs[f][0] == 'rush'}; fg = {f: [np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)] for f in acc if lf(f)}; im = None
    for idx in range(lo, hi + 1):
        r = p.stdout.read(W * H * 3)
        if len(r) == W * H * 3: im = np.frombuffer(r, np.uint8).reshape(H, W, 3)
        if idx not in need: continue
        if 'text' in ex: im = stamp(im, ex['text'], W, H)
        if idx in hk: keep[idx] = im
        if not need[idx]: continue
        L0 = cv2.LUT(im, LIN)
        if any(f in fg for f, _ in need[idx]): m = mask(clip, idx, im); L1 = cv2.LUT(clean_bg(im, m), LIN); FL = L0 * m[..., None]
        for f, st in need[idx]:
            K = jobs[f][1]; lock = f in fg; L = L1 if lock else L0; acc[f] += cv2.warpAffine(L, mat(*st[1:5], *st[6:8], W, H), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) / K
            if lock: M = mat(np.log2(C[i][5]) + (st[1] - np.log2(C[i][5])) * .16, st[2] * .10, st[3] * .12, st[4] * .12, ax, ay, W, H); fg[f][0] += cv2.warpAffine(FL, M, (W, H), flags=cv2.INTER_LINEAR) / K; fg[f][1] += cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR) / K
    p.kill()
    for f in F:
        j = jobs[f]
        if j[0] == 'hold': _, k, q, c = j; x = flow_mid(keep[k], keep.get(k + 1, keep[k]), q); x = cv2.warpAffine(x, mat(*c[1:5], *c[6:8], W, H), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32) / 255
        else:
            x = acc.pop(f)
            if f in fg: a = fg[f][1][..., None]; x = x * (1 - a) + fg[f][0]
            x = np.power(np.clip(x, 0, 1), 1 / 2.2)
        cv2.imwrite(f'{out}/{f:05d}.jpg', (grade(np.asarray(x, np.float32) * ex.get('ev', 1), kind) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(i, os.path.basename(clip), len(F), 'frames, blurred', sum(j[0] == 'rush' for j in jobs.values()), flush=True)
if __name__ == '__main__':
    out, S = sys.argv[1], float(sys.argv[2]); os.makedirs(out, exist_ok=True)
    for i in (range(int(sys.argv[3]), int(sys.argv[4])) if '-' not in sys.argv[3] else map(int, sys.argv[3].strip('-').split('-'))): run(i, out, S)
