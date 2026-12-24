"""Crop each catch photo for the polaroid layout and give it a warm film grade."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)  # paths below are relative to source/
import os
import numpy as np, cv2

D = "fd16/"
SITE = "fd9/site/img/"
OW, OH = 1440, 1630  # 2x of 720x815
# crop in ORIGINAL pixel coords (x0, y0, width); height follows the aspect
CROPS = {"p1": (160, 330, 1250), "p2": (0, 470, 900), "p3": (175, 235, 1000), "p4": (340, 320, 960)}
EXPO = {"p1": 1.06, "p2": 1.0, "p3": 1.02, "p4": 1.04}

for n, (x0, y0, w) in CROPS.items():
    h = w * OH / OW
    up = D + "up/%s_up.jpg" % n
    if os.path.exists(up):
        im, k = cv2.imread(up), 4
    else:
        im, k = cv2.imread(D + "src/%s.jpg" % n), 1
    c = im[int(y0 * k):int((y0 + h) * k), int(x0 * k):int((x0 + w) * k)]
    interp = cv2.INTER_AREA if c.shape[1] > OW else cv2.INTER_LANCZOS4
    c = cv2.resize(c, (OW, OH), interpolation=interp)[..., ::-1].astype(np.float32) / 255
    c = np.clip(c * EXPO[n], 0, 1)
    lum = c.mean(2, keepdims=True)
    c = lum + (c - lum) * 0.9                       # slightly muted colour
    c = c + 0.18 * (c - c ** 2) * (2 * c - 1) * -1   # gentle S-curve
    c = np.clip((c - 0.5) * 1.06 + 0.5, 0, 1)
    hl = np.clip((lum - 0.45) / 0.55, 0, 1)
    c = c * (1 + np.concatenate([0.05 * hl, 0.015 * hl, -0.06 * hl], 2))   # warm highlights
    sh = 1 - np.clip(lum / 0.35, 0, 1)
    c = c + np.concatenate([-0.005 * sh, 0.012 * sh, 0.02 * sh], 2)       # cool shadows
    c = 0.045 + 0.94 * c                              # lifted blacks / faded film
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
    r = ((xx - OW / 2) / (OW * .7)) ** 2 + ((yy - OH / 2) / (OH * .7)) ** 2
    c = c * np.clip(1 - 0.22 * r, 0.7, 1)[..., None]
    c = c + (c - cv2.GaussianBlur(c, (0, 0), 1.2)) * 0.35
    c = c + np.random.default_rng(7).normal(0, 0.016, (OH, OW, 1)).astype(np.float32)
    out = (np.clip(c, 0, 1) * 255).astype(np.uint8)[..., ::-1]
    cv2.imwrite(SITE + "pol26_%s.jpg" % n, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("ok", n, k)
