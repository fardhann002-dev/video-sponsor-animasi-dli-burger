"""Shared look: the soft bell-shaped speed curve and the day/night colour grade (same as video 4)."""
import os, numpy as np, cv2
LOGO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/v3/img/logo1024.png'
K_BELL = 1.55
def S(u):
    """0..1 with a bell-shaped speed that starts and ends at exactly zero"""
    u = np.clip(u, 0, 1); k = K_BELL; t = np.tanh(k); q = 1 / np.cosh(k) ** 2; return ((np.tanh(k * (2 * u - 1)) + t) / (2 * k) - u * q) / (t / k - q)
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
def tint(y, kind):
    """warm day, blue night. Bright water stays neutral; at night only grey dark parts turn blue, so skin and clothes keep their colour"""
    l = y.mean(2, keepdims=True)
    if kind == 'day': return y * (1 + np.array([-.045, -.005, .035], np.float32) * np.clip(1.5 - l * 1.7, 0, 1))
    c = y.max(2, keepdims=True) - y.min(2, keepdims=True); k = np.clip(1 - l * 1.7, 0, 1) ** 1.3 * np.clip(1.25 - c * 9, .12, 1); k = cv2.GaussianBlur(k, (0, 0), y.shape[1] / 360)[..., None]; return (l + (y - l) * (1 - .45 * k)) * (1 - .10 * k) + k * np.array([.115, .038, -.010], np.float32) * np.clip(l * 7, .35, 1)
def badge(x, t, S_, cy=222, d=156, cx=540):
    H, W = x.shape[:2]; L = cv2.imread(LOGO, -1).astype(np.float32) / 255; u = float(np.clip(t / .8, 0, 1)); e = 1 + 1.9 * (u - 1) ** 3 + .9 * (u - 1) ** 2; s = d * S_ / L.shape[1] * (.6 + .4 * e); L[..., :3] *= L[..., 3:]; L = cv2.GaussianBlur(L, (0, 0), .40 / s); M = np.float32([[s, 0, cx * S_ - L.shape[1] * s / 2], [0, s, cy * S_ - L.shape[0] * s / 2]])
    k = cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR) * min(u * 2.5, 1); sh = .45 * cv2.GaussianBlur(k[..., 3], (0, 0), 12 * S_)[..., None]; return x * (1 - sh) * (1 - k[..., 3:]) + k[..., :3]
