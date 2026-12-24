"""Speed ramps: turn raw clips into 30 fps frame sequences. Fast parts are motion-blurred, slow parts interpolated by optical flow.
usage: ramp.py shot [shot ...]   (shots are defined in shots.json, frames go to work/<shot>/00000.jpg)"""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, json, subprocess, numpy as np, cv2
cv2.setNumThreads(1)
V = ROOT + '/vid/'; OUT = ROOT + '/vid/v3/'
SH = json.load(open(ROOT + '/v3/shots.json'))
FPS = 30

def smooth(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)
def speed(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if t <= t1: return float(np.exp(np.log(v0) + (np.log(v1) - np.log(v0)) * smooth(t0, t1, t)))
    return keys[-1][1]
def curve(s):
    """source time (s) and speed at each output frame, frame 0 = first handle frame"""
    n = round((s['dur'] + s.get('pre', 0) + s.get('post', 0)) * FPS); sub = 8; pos = 0; P = []; Vv = []
    for i in range(n):
        P.append(pos); Vv.append(speed(s['keys'], i / FPS - s.get('pre', 0)))
        for k in range(sub): pos += speed(s['keys'], (i + k / sub) / FPS - s.get('pre', 0)) / FPS / sub
    return np.array(P) + s['src'], np.array(Vv)

def grade(kind):
    x = np.arange(256) / 255.
    c, g, sat = {'day': (.22, .90, 1.16), 'night': (.20, .84, 1.12), 'none': (0, 1, 1)}[kind]
    y = x ** g; y = np.clip(y + c * (y - .5) * (1 - np.abs(2 * y - 1)), 0, 1)
    L = (y * 255).astype(np.uint8)
    def f(im):
        im = cv2.LUT(im, L); gr = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); im = cv2.addWeighted(im, sat, gr, 1 - sat, 0)
        return cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0)
    return f

def between(a, b, f, cache):
    """optical-flow in-between of frames a,b at fraction f"""
    f = float(f)
    if f < .04: return a
    if f > .96: return b
    if cache.get('k') is not a:
        s = .5; ga, gb = (cv2.cvtColor(cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for x in (a, b))
        d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
        up = lambda fl: cv2.GaussianBlur(cv2.resize(fl, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR), (0, 0), 3) / s
        cache.update(k=a, ab=up(d.calc(ga, gb, None)), ba=up(d.calc(gb, ga, None)))
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); cache['g'] = (xx, yy)
    xx, yy = cache['g']; ab, ba = cache['ab'], cache['ba']
    # backward-warp approximations (Super-SloMo style)
    f0 = -(1 - f) * f * ab + f * f * ba; f1 = (1 - f) ** 2 * ab - f * (1 - f) * ba
    w = lambda im, fl: cv2.remap(im, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w(a, f0), 1 - f, w(b, f1), f, 0)

def run(name):
    s = SH[name]; T, Vv = curve(s); W, H = s.get('size', [1080, 1920]); g = grade(s.get('grade', 'day')); o = OUT + name; os.makedirs(o, exist_ok=True)
    for x in os.listdir(o): os.unlink(o + '/' + x)
    t0 = max(0, T[0] - .3); vf = f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H},setsar=1'
    if s.get('vf'): vf = s['vf'] + ',' + vf
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{t0:.3f}', '-i', V + s['file'], '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    buf = {}; nx = 0; last = None; cache = {}
    def get(i):
        nonlocal nx, last
        i = max(i, 0)
        while nx <= i:
            r = p.stdout.read(W * H * 3)
            if len(r) < W * H * 3: break
            last = np.frombuffer(r, np.uint8).reshape(H, W, 3); buf[nx] = last; nx += 1
        return buf.get(i, last)
    for k, (t, v) in enumerate(zip(T, Vv)):
        c = (t - t0) * FPS
        if v > 1.25:                                   # fast: average the frames the shutter is open for
            w = min(v * .62, 9); lo, hi = int(np.floor(c)), int(np.floor(c + w)); acc = None
            for j in range(lo, hi + 1):
                im = get(j).astype(np.float32); acc = im if acc is None else acc + im
            im = (acc / (hi - lo + 1) + .5).astype(np.uint8)
        else:
            i = int(np.floor(c)); a, b = get(i), get(i + 1); im = between(a, b, c - i, cache)
        for j in [j for j in buf if j < c - 2]: del buf[j]
        if s.get('blur'): im = cv2.GaussianBlur(im, (0, 0), s['blur'])
        cv2.imwrite(f'{o}/{k:05d}.jpg', g(im), [cv2.IMWRITE_JPEG_QUALITY, 94])
    p.kill(); print(f'{name}: {len(T)} frames, source {T[0]:.1f}-{T[-1]:.1f}s, speed {Vv.min():.2f}-{Vv.max():.1f}x', flush=True)

if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
