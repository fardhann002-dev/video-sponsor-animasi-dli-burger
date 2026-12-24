import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)  # paths below are relative to source/
import json, sys, os
D = "fd16/"
SITE = "fd9/site/img/"
LEAK = [[0.0, 1.0, 0.95, 1.0, [255, 168, 32]], [1.0, 0.95, 0.5, 0.6, [255, 196, 60]], [1.0, 0.0, 0.35, 0.22, [255, 214, 120]]]
# name: (scale on original, dx, dy, extra)
P = {
    "p1": (1.75, -294, 0, {}),
    "p2": (2.4, 0, -385, {}),
    "p3": (2.52, -621, 0, {}),
    "p4": (2.0, -558, 0, {}),
}
use_up = set(sys.argv[1:])  # names whose ESRGAN x4 version is ready
for n, (s, dx, dy, ex) in P.items():
    up = D + "up/%s_up.jpg" % n
    c = {
        "img": up if (n in use_up and os.path.exists(up)) else D + "src/%s.jpg" % n,
        "orig": D + "src/%s.jpg" % n if n in use_up else None,
        "mix_lanczos": 0.3,
        "mask": D + "mask/%s.png" % n,
        "out": SITE + "c26_%s.jpg" % n,
        "alpha_out": None,
        "scale": s / 4 if n in use_up else s, "dx": dx, "dy": dy,
        "leak": LEAK, "shadow": [40, 30, 36, 0.6],
        "bg_sat": 0.08, "bg_gain": 0.88, "bg_contrast": 1.12,
        "top_dark": [0.0, 0.42, 0.12], "bottom_dark": [0.8, 1.0, 0.5],
        "rim": 0.5, "leak_on_subject": 0.4,
        "subj": {"sat": 1.1, "contrast": 1.08, "warm": 0.02, "clarity": 0.3, "sharpen": 0.35},
    }
    c.update(ex)
    json.dump(c, open(D + "cfg/%s.json" % n, "w"))
    print(n, c["img"].split("/")[-1], c["scale"])
