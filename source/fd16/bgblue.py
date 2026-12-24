"""Blurred navy-duotone background made from each catch photo (for the blue polaroid version)."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)  # paths below are relative to source/
import numpy as np, cv2

D = "fd16/"
SITE = "fd9/site/img/"
W, H = 2160, 2880
STOPS = [(0.0, (3, 10, 26)), (0.5, (12, 38, 82)), (0.85, (40, 86, 150)), (1.0, (110, 150, 205))]


def tone(l):
    out = np.zeros(l.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(STOPS[:-1], STOPS[1:]):
        t = np.clip((l - a) / (b - a), 0, 1)[..., None]
        seg = (l >= a) & (l <= b)
        out[seg] = (np.array(ca) * (1 - t) + np.array(cb) * t)[seg]
    return out / 255


for n in ["p1", "p2", "p3", "p4"]:
    im = cv2.imread(D + "src/%s.jpg" % n)[..., ::-1].astype(np.float32) / 255
    h, w = im.shape[:2]
    s = max(W / w, H / h) * 1.15
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    im = im[y0:y0 + H, x0:x0 + W]
    im = cv2.GaussianBlur(im, (0, 0), 26)
    l = im[..., 0] * .3 + im[..., 1] * .59 + im[..., 2] * .11
    l = np.clip((l - 0.05) / 0.85, 0, 1)
    c = tone(l)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-(((xx - W / 2) / (W * .42)) ** 2 + ((yy - H * .52) / (H * .36)) ** 2))
    c = c * (0.62 + 0.38 * glow[..., None]) + np.array([20, 60, 120], np.float32) / 255 * 0.22 * glow[..., None]
    v = np.clip(1 - 0.45 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2), 0.4, 1)
    c = c * v[..., None]
    c = c + np.random.default_rng(11).normal(0, 0.012, (H, W, 1)).astype(np.float32)
    cv2.imwrite(SITE + "blu26_%s.jpg" % n, (np.clip(c, 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
    print("ok", n)
