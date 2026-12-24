"""Magazine-cover style: compose base + cutout, then navy duotone background with full-colour subject."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)  # paths below are relative to source/
import json, subprocess, sys
import numpy as np
from PIL import Image

D = "fd16/"
T = "tools/"
SITE = "fd9/site/img/"
# scale on ORIGINAL pixels, dx, dy (HD canvas 2160x2880)
P = {
    "p1": (1.6, -176, -346, False),
    "p2": (2.4, 0, -865, True),
    "p3": (2.0, -240, -320, True),
    "p4": (1.8, -394, -330, False),
}
# tritone: shadow -> mid -> highlight
STOPS = [(0.0, (4, 12, 28)), (0.45, (18, 52, 104)), (0.8, (96, 142, 196)), (1.0, (226, 236, 248))]


def tritone(lum):
    out = np.zeros(lum.shape + (3,), np.float32)
    for (a, ca), (b, cb) in zip(STOPS[:-1], STOPS[1:]):
        t = np.clip((lum - a) / (b - a), 0, 1)[..., None]
        seg = (lum >= a) & (lum <= b)
        out[seg] = (np.array(ca) * (1 - t) + np.array(cb) * t)[seg]
    return out


names = sys.argv[1:] or list(P)
for n in names:
    s, dx, dy, up = P[n]
    c = {
        "img": D + ("up/%s_up.jpg" % n if up else "src/%s.jpg" % n),
        "orig": D + "src/%s.jpg" % n if up else None, "mix_lanczos": 0.3,
        "mask": D + "mask/%s.png" % ("p2b" if n == "p2" else n),
        "out": D + "out/mag_%s_base.jpg" % n, "alpha_out": D + "out/mag_%s_rgba.png" % n,
        "scale": s / 4 if up else s, "dx": dx, "dy": dy,
        "leak": [[0.5, 0.25, 0.55, 0.35, [255, 200, 90]]],
        "shadow": [40, 30, 36, 0.6], "bg_sat": 0.0, "bg_gain": 1.0, "bg_contrast": 1.1,
        "top_dark": [0.0, 0.3, 0.7], "bottom_dark": [0.85, 1.0, 0.75],
        "rim": 0.6, "leak_on_subject": 0.12,
        "subj": {"sat": 1.15, "contrast": 1.1, "warm": 0.03, "clarity": 0.3, "sharpen": 0.35},
    }
    json.dump(c, open(D + "cfg/mag_%s.json" % n, "w"))
    subprocess.run([sys.executable, "-I", T + "compose.py", D + "cfg/mag_%s.json" % n], check=True)
    rgba = np.array(Image.open(c["alpha_out"])).astype(np.float32)
    rgb, a = rgba[..., :3] / 255, rgba[..., 3:] / 255
    lum = rgb[..., 0] * .3 + rgb[..., 1] * .59 + rgb[..., 2] * .11
    lum = np.clip((lum - 0.04) / 0.9, 0, 1) ** 0.95
    duo = tritone(lum) / 255
    H, W = lum.shape
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    duo *= np.clip(0.55 + 0.45 * (yy / 0.35), 0.55, 1)[..., None]  # darker top for the masthead
    duo *= np.clip(1 - 0.5 * (yy - 0.78) / 0.22, 0.5, 1)[..., None]  # darker bottom for headline
    res = duo * (1 - a) + rgb * a
    Image.fromarray((np.clip(res, 0, 1) * 255).astype(np.uint8)).save(SITE + "mag_%s_bg.jpg" % n, quality=95)
    cut = np.dstack([rgb * 255, a[..., 0] * 255]).astype(np.uint8)
    Image.fromarray(cut, "RGBA").save(SITE + "mag_%s_cut.png" % n, optimize=False)
    print("done", n)
