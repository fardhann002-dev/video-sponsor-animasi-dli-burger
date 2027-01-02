"""January 2027 catches: polaroid crop with a warm film grade, plus the blurred navy background. Same look as fd16."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
import numpy as np, cv2
D, SITE, OW, OH, W, H = 'fd17/', 'fd9/site/img/', 1440, 1630, 2160, 2880
# crop in original pixels (x0, y0, width), exposure, haze to remove
SET = {'q1': ((170, 300, 1130), 1.13, 0), 'q2': ((25, 50, 640), .96, .10), 'q3': ((260, 440, 1150), 1.0, .02)}
STOPS = [(0.0, (3, 10, 26)), (0.5, (12, 38, 82)), (0.85, (40, 86, 150)), (1.0, (110, 150, 205))]
def load(n):
    if n != 'q2': return cv2.imread(D + f'src/{n}.jpg'), 1
    u, o = cv2.imread(D + 'up/q2_up.jpg'), cv2.imread(D + 'src/q2c.png'); return cv2.addWeighted(u, .55, cv2.resize(o, u.shape[1::-1], interpolation=cv2.INTER_LANCZOS4), .45, 0), 4
for n, ((x0, y0, w), ev, haze) in SET.items():
    im, k = load(n); h = w * OH / OW; c = im[int(y0 * k):int((y0 + h) * k), int(x0 * k):int((x0 + w) * k)]; print(n, c.shape)
    c = cv2.resize(c, (OW, OH), interpolation=cv2.INTER_AREA if c.shape[1] > OW else cv2.INTER_LANCZOS4)[..., ::-1].astype(np.float32) / 255
    c = np.clip((c - haze) / (1 - haze) * ev, 0, 1); lum = c.mean(2, keepdims=True); c = lum + (c - lum) * .96; c = c - .18 * (c - c ** 2) * (2 * c - 1) * -1; c = np.clip((c - .5) * 1.06 + .5, 0, 1)
    hl = np.clip((lum - .45) / .55, 0, 1); c = c * (1 + np.concatenate([.05 * hl, .015 * hl, -.06 * hl], 2)); sh = 1 - np.clip(lum / .35, 0, 1); c = c + np.concatenate([-.005 * sh, .012 * sh, .02 * sh], 2); c = .035 + .95 * c
    yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32); r = ((xx - OW / 2) / (OW * .7)) ** 2 + ((yy - OH / 2) / (OH * .7)) ** 2; c = c * np.clip(1 - .22 * r, .7, 1)[..., None]
    c = c + (c - cv2.GaussianBlur(c, (0, 0), 1.2)) * .35 + np.random.default_rng(7).normal(0, .013, (OH, OW, 1)).astype(np.float32); cv2.imwrite(SITE + f'pol27_{n}.jpg', (np.clip(c, 0, 1) * 255).astype(np.uint8)[..., ::-1], [1, 95])
    b = im[..., ::-1].astype(np.float32) / 255; s = max(W / b.shape[1], H / b.shape[0]) * 1.15; b = cv2.resize(b, None, fx=s, fy=s); y, x = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2; b = cv2.GaussianBlur(b[y:y + H, x:x + W], (0, 0), 26)
    l = np.clip((b @ np.array([.3, .59, .11], np.float32) - .05) / .85, 0, 1) * (.62 if n != 'q1' else 1); b = np.stack([np.interp(l, [q[0] for q in STOPS], [q[1][j] for q in STOPS]) for j in range(3)], 2).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W / 2) / (W * .42)) ** 2 + ((yy - H * .52) / (H * .36)) ** 2))[..., None]; b = b * (.62 + .38 * g) + np.array([20, 60, 120], np.float32) / 255 * .22 * g
    b = b * np.clip(1 - .45 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2), .4, 1)[..., None] + np.random.default_rng(11).normal(0, .012, (H, W, 1)).astype(np.float32); cv2.imwrite(SITE + f'blu27_{n}.jpg', (np.clip(b, 0, 1) * 255).astype(np.uint8)[..., ::-1], [1, 92])
