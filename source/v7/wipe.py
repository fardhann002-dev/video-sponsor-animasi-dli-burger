"""Video "Siang atau Malam": one sliding sun/moon line turns day into night at exactly the same spot (positions come from reg.py).
usage: wipe.py solve | info | need | type out.json | frames outDir scale a:b ..."""
import os, sys, json, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/vid/a7'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from look import S, grade, tint, badge
cv2.setNumThreads(1); FPS, END, OUT = 60, 27.6, 1.08; N = round(END * FPS)
# the line: (start, end, place to go). 0 = left edge, 1 = right edge. Left of it is day, right of it is night
# timing follows the song (117 BPM, first beat at .349 s, the beat drops on beat 8): the line crosses the middle exactly on these beats
BT = lambda n: .349 + n * 60 / 117.005
LINE = [(BT(n) - d / 2, BT(n) + d / 2, to) for n, d, to in ((4, 1.7, OUT), (8, 1.8, 1 - OUT), (14, 1.7, OUT), (18, 1.8, 1 - OUT), (24, 1.7, OUT), (28, 1.8, 1 - OUT), (34, 1.7, OUT), (38, 1.8, 1 - OUT), (44, 1.7, .5))]
_a = [int(x[0] * FPS) / FPS for x in LINE]
# side: (from, to, scene, which picture, first source frame, sixteenths of a source frame per video frame). A side changes place while it is hidden
DAY = [(0, _a[2], 'park', 'day', 8, 2), (_a[2], _a[4], 'warung', 'day', 342, 2), (_a[4], _a[6], 'strike', 'day', 41, 2.5), (_a[6], _a[8] - .3, 'pond', 'day', 100, 2), (_a[8] - .3, END, 'pond', 'day', 92, 2)]
NIGHT = [(0, _a[3], 'park', 'night', 10, 2), (_a[3], _a[5], 'warung', 'night', 262, 2), (_a[5], _a[7], 'strike', 'night', 93, 3), (_a[7], END, 'pond', 'night', 369, 2)]
# camera: (zoom at start, zoom at end, wanted centre x y in the shared picture, seconds it covers)
CAM = dict(park=(1.17, 1.25, 560, 1060, 0, 9.0), warung=(1.19, 1.27, 510, 1090, 6.6, 14.2), pond=(1.12, 1.22, 545, 990, 17.0, END), strikeday=(1.06, 1.20, 560, 1010, 11.6, 16.5), strikenight=(1.06, 1.20, 560, 1060, 14.2, 19.4))
REG = {k: dict(np.load(f'{R}/reg/{k}.npz')) for k in ('park', 'warung', 'pond', 'strike')}
def line(t):
    p = .5
    for a, b, to in LINE: p += (to - p) * float(S((t - a) / (b - a)))
    return p
def side(L, t): return next(x for x in L if x[0] <= t < x[1] + 1e-6)
def spot(x, t):
    """source clip, frame, sixteenth and frame->shared matrix of a side at time t"""
    a, _, sc, w, f0, st = x; c = f0 * 16 + int((t - a) * FPS * st + .25); i, q = divmod(c, 16); g = REG[sc]; M, o = g[w], int(g[w + '0']); k = min(i - o, len(M) - 2); assert 0 <= i - o < len(M) - 1, (x, i, o, len(M)); return str(g[w + 'c']), i, q, M[k] * (1 - q / 16) + M[k + 1] * (q / 16)
def steady(x, t):
    """the unmatched strikes keep a little of their own movement, smoothed"""
    return spot(x, t)[3]
CP = {}
def cam(sc, w, t):
    k = sc if sc != 'strike' else sc + w; z0, z1, cx, cy, a, b = CAM[k]; u = (t - a) / (b - a); z = z0 * (z1 / z0) ** u
    if k in CP: f = np.clip(t * FPS, 0, N - 1); z *= CP[k][0]; cx, cy = (float(np.interp(f, CP[k][1], CP[k][j])) for j in (2, 3))
    return np.array([[z, 0, 540 - z * cx], [0, z, 960 - z * cy], [0, 0, 1]])
def slack(x, t):
    """how many source pixels are left between the camera view and the edge of the footage (negative = empty corner)"""
    n, i, q, M = spot(x, t); V = np.linalg.inv(cam(x[2], x[3], t) @ M); c = (V @ np.array([[0, 1080, 0, 1080], [0, 0, 1920, 1920], [1] * 4]))[:2]; return [c[0].min(), 1080 - c[0].max(), c[1].min(), 1920 - c[1].max()]
def seen(t): p = line(t); return ([side(DAY, t)] if p > 0 else []) + ([side(NIGHT, t)] if p < 1 else [])
def solve():
    """smooth camera path that never shows an empty corner: follows the wanted centre, and gives way slowly where the hand-held footage runs out"""
    from scipy.ndimage import gaussian_filter1d as gs
    F = {}; [F.setdefault(x[2] if x[2] != 'strike' else x[2] + x[3], {}).setdefault(f, []).append(x) for f in range(N) for x in seen(f / FPS)]; out = {}
    for k, v in F.items():
        fr = np.array(sorted(v)); _, _, cx, cy, _, _ = CAM[k]; e = 1.
        while True:
            CP[k] = (e, fr, np.full(len(fr), cx), np.full(len(fr), cy)); lo, hi = np.full((len(fr), 2), -9e9), np.full((len(fr), 2), 9e9)
            for j, f in enumerate(fr):
                for x in v[f]: s = np.array(slack(x, f / FPS)) * np.hypot(*spot(x, f / FPS)[3][:2, 0]); lo[j] = np.maximum(lo[j], [cx - s[0] + 5, cy - s[2] + 5]); hi[j] = np.minimum(hi[j], [cx + s[1] - 5, cy + s[3] - 5])
            if (hi - lo).min() > 6: break
            e *= 1.01
        c = np.clip(np.tile([float(cx), float(cy)], (len(fr), 1)), lo, hi)
        for _ in range(400): c = np.clip(gs(c, 14, 0, mode='nearest'), lo, hi)
        c = gs(c, 9, 0, mode='nearest'); CP[k] = (e, fr, c[:, 0], c[:, 1]); out[k] = [e, fr.tolist(), c[:, 0].round(3).tolist(), c[:, 1].round(3).tolist()]; print(k, 'extra zoom %.2f' % e, 'centre moves %.0f x %.0f px, fastest %.2f px a frame' % (*np.ptp(c, axis=0), np.abs(np.diff(c, axis=0)).max()))
    json.dump(out, open(R + '/reg/cam.json', 'w'))
if os.path.exists(R + '/reg/cam.json'): CP.update({k: (v[0], *map(np.array, v[1:])) for k, v in json.load(open(R + '/reg/cam.json')).items()})
_c = {}
def pic(n, i, q, fine):
    if q and not fine: q = 0 if q < 8 else 16
    if q == 16: i, q = i + 1, 0
    k = (n, i, q)
    if k not in _c:
        if len(_c) > 12: _c.clear()
        im = cv2.imread(f'{R}/src/{n}/{i:05d}.jpg' if q == 0 else f'{R}/ai2/{n}_{i:05d}_{q:02d}.jpg'); assert im is not None, k; _c[k] = im
    return _c[k]
def words(t):
    """3D words: SIANG and MALAM stay in the middle of their own side of the line and slide away with it"""
    p = min(max(line(t), 0), 1); W = []; sz = lambda a, m: .53 + (m - .53) * np.clip((a - .5) / .5, 0, 1); ex = 620 * (p - .5)
    if t < 6.5: W += [dict(id='siang', t=t + 1.05, q=9, x=p * 540 + min(ex, 0), y=560, s=sz(p, 1.12)), dict(id='malam', t=t + 1.05, q=6.5 - t, x=540 + p * 540 + max(ex, 0), y=560, s=sz(1 - p, .98))]
    if t < 2.1: W += [dict(id='tim', t=t + 1.05, q=2.1 - t, x=540, y=372, s=1.)]
    if t > 23.25: W += [dict(id='siang', t=t - 23.25, q=9, x=270, y=560, s=.53), dict(id='malam', t=t - 23.45, q=9, x=810, y=560, s=.53), dict(id='tim', t=t - 23.85, q=9, x=540, y=372, s=1.), dict(id='vote', t=t - 24.85, q=9, x=540, y=1560, s=1.)]
    return [{a: round(float(b), 4) if a != 'id' else b for a, b in it.items()} for it in W if it['t'] > 0 and -320 * it['s'] * 1.6 < it['x'] < 1080 + 320 * it['s'] * 1.6]
_i = []
def handle(x, px, S_, t=0., y=1180):
    """the white line with its sun/moon button"""
    H, W = x.shape[:2]; X = px * W
    if not -80 * S_ < X < W + 80 * S_: return x
    d = np.abs(np.arange(W) + .5 - X) / S_; x = x * (1 - .30 * np.exp(-(d / 26) ** 2))[None, :, None]; a = np.clip(4.2 - d, 0, 1)[None, :, None]; x = x * (1 - a) + a
    if not _i: _i.append(cv2.imread(os.path.dirname(os.path.abspath(__file__)) + '/knob.png', -1).astype(np.float32) / 255)
    k = _i[0]; s = 190 * S_ / k.shape[1] * (1 + .085 * np.exp(-((t - BT(0)) % (60 / 117.005)) * 7) * (t > BT(8) - .01)); M = np.float32([[s, 0, X - k.shape[1] * s / 2], [0, s, y * S_ - k.shape[0] * s / 2]]); k = cv2.warpAffine(cv2.GaussianBlur(k, (0, 0), .35 / s) if s < .7 else k, M, (W, H), flags=cv2.INTER_LINEAR); return x * (1 - k[..., 3:]) + k[..., :3]
def lay(x, t4, S_):
    H, W = x.shape[:2]; t4 = cv2.resize(t4, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = t4[..., 3:]; sh = cv2.warpAffine(a[..., 0], np.float32([[1, 0, 10 * S_], [0, 1, 22 * S_]]), (W, H)); sh = .34 * cv2.GaussianBlur(sh, (0, 0), 30 * S_) + .30 * cv2.GaussianBlur(sh, (0, 0), 8 * S_); return x * (1 - sh[..., None]) * (1 - a) + t4[..., :3] * a
# number plates of visitors, in the locked picture: (x0, y0, x1, y1)
PLATE = {('park', 'day'): [(42, 1455, 122, 1502), (258, 1530, 346, 1592), (454, 1536, 546, 1592), (600, 1422, 678, 1472), (588, 1372, 650, 1404), (816, 1414, 872, 1452), (484, 1302, 526, 1340), (242, 1424, 308, 1458), (122, 1310, 156, 1342), (874, 1322, 928, 1352), (1026, 1402, 1076, 1428)],
         ('park', 'night'): [(350, 1646, 490, 1714), (0, 1684, 120, 1746), (596, 1385, 668, 1415), (710, 1402, 770, 1442), (882, 1392, 944, 1422), (414, 1306, 466, 1338)], ('warung', 'day'): [(955, 1450, 1070, 1530)]}
def soften(y, x, t, S_):
    B = PLATE.get((x[2], x[3]))
    if not B: return y
    C = np.diag([S_, S_, 1]) @ cam(x[2], x[3], t); H, W = y.shape[:2]; m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in B: a, b = C @ [x0, y0, 1], C @ [x1, y1, 1]; cv2.rectangle(m, (round(a[0]), round(a[1])), (round(b[0]), round(b[1])), 1., -1)
    m = cv2.GaussianBlur(m, (0, 0), 4 * S_)[..., None]; return y * (1 - m) + cv2.GaussianBlur(y, (0, 0), 11 * S_) * m
STILL = ('park', 'warung')                       # only small things move here: two locked pictures flow into each other, no AI needed
_m, YX = {}, np.mgrid[0:1920, 0:1080].astype(np.float32)
def melt(n, i, f, A):
    if (n, i) not in _m:
        _m.clear(); a = pic(n, i, 0, True); b = cv2.warpAffine(pic(n, i + 1, 0, True), A[:2], (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); ga, gb = (cv2.cvtColor(cv2.resize(z, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for z in (a, b)); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); up = lambda fl: cv2.GaussianBlur(cv2.resize(fl, (1080, 1920)), (0, 0), 3) * 2; _m[n, i] = a, b, up(d.calc(ga, gb, None)), up(d.calc(gb, ga, None))
    a, b, ab, ba = _m[n, i]; w = lambda im, fl: cv2.remap(im, YX[1] + fl[..., 0], YX[0] + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(w(a, -(1 - f) * f * ab + f * f * ba), 1 - f, w(b, (1 - f) ** 2 * ab - f * (1 - f) * ba), f, 0)
def half(x, f, S_, fine):
    t = f / FPS; n, i, q, M = spot(x, t); W, H = round(1080 * S_), round(1920 * S_); C = np.diag([S_, S_, 1]) @ cam(x[2], x[3], t); w = lambda im, m: cv2.warpAffine(im if S_ > .6 else cv2.GaussianBlur(im, (0, 0), .45 / S_), (C @ m)[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32) / 255
    if x[2] in STILL: g = REG[x[2]]; k = i - int(g[x[3] + '0']); im = w(melt(n, i, q / 16, np.linalg.inv(g[x[3]][k]) @ g[x[3]][k + 1]) if q and fine else pic(n, i, 0, True), g[x[3]][k])
    else: im = w(pic(n, i, q, fine), M)
    im = soften(im, x, t, S_); return tint(grade(im * EV.get((x[2], x[3]), 1), x[3], f), x[3])
EV = {('warung', 'night'): .90, ('pond', 'day'): .93, ('park', 'night'): 1.0, ('strike', 'night'): .96}
def frame(f, S_, fine, T):
    t = f / FPS; p = line(t); d = half(side(DAY, t), f, S_, fine) if p > 0 else None; n = half(side(NIGHT, t), f, S_, fine) if p < 1 else None
    W = round(1080 * S_)
    if d is None or n is None: x = n if d is None else d
    else: m = np.clip(p * W - np.arange(W), 0, 1).astype(np.float32)[None, :, None]; x = d * m + n * (1 - m)
    x = handle(x, p, S_, t)
    if T and os.path.exists(f'{T}/{f:05d}.png'): x = lay(x, cv2.imread(f'{T}/{f:05d}.png', -1), S_)
    if t > 24.45: x = badge(x, t - 24.45, S_)
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    m = sys.argv[1]; L = {}
    if m == 'solve': CP.clear(); solve()
    elif m in ('info', 'need'):
        mi = {}
        for f in range(N):
            for x in seen(f / FPS):
                n, i, q, _ = spot(x, f / FPS); s = slack(x, f / FPS); k = (x[2], x[3], x[0]); mi[k] = np.minimum(mi.get(k, [9e9] * 4), s)
                if q and x[2] not in STILL: L[(n, i, q)] = 1
        if m == 'need': print('\n'.join('%s %d %d' % k for k in L))
        else: print('frames', N, 'in-betweens', len(L)); [print(k, 'spare px left %.0f right %.0f top %.0f bottom %.0f' % tuple(v)) for k, v in mi.items()]
    elif m == 'type': J = {f'{f:05d}': words(f / FPS) for f in range(N)}; J = {k: v for k, v in J.items() if v}; json.dump(J, open(sys.argv[2], 'w')); print(len(J), 'word pictures')
    else:
        out, S_ = sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True); T = os.environ.get('TYPE', R + '/typeA')
        for r in sys.argv[4:]:
            a, b, *st = map(int, r.split(':'))
            for f in range(a, min(b, N), *(st or [1])):
                if S_ > .6 and os.path.exists(f'{out}/{f:05d}.jpg'): continue
                cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f, S_, S_ > .6, T), [1, 95])
