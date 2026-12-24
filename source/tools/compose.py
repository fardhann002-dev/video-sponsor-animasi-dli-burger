"""Editorial grade: B&W background, colour subject, warm yellow light leak, cast shadows, rim light, grain."""
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, json, numpy as np, cv2
from PIL import Image

c = json.load(open(sys.argv[1]))
os.chdir(ROOT)  # config paths are relative to source/
W, H = c.get('W', 2160), c.get('H', 2880)
img = cv2.imread(c['img'])[..., ::-1].astype(np.float32)
if c.get('orig'):
    o = cv2.imread(c['orig'])[..., ::-1].astype(np.float32)
    o = cv2.resize(o, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LANCZOS4)
    k = c.get('mix_lanczos', 0.35)
    img = img * (1 - k) + o * k
m = np.array(Image.open(c['mask']).convert('L').resize((img.shape[1], img.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
s, dx, dy = c['scale'], c['dx'], c['dy']
M = np.float32([[s, 0, dx], [0, s, dy]])
src = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
a = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
a = np.clip(cv2.GaussianBlur(a, (0, 0), 1.0), 0, 1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# background: almost B&W, punchy
lum = (src[..., 0] * .3 + src[..., 1] * .59 + src[..., 2] * .11)[..., None]
bg = lum + (src - lum) * c.get('bg_sat', 0.08)
bg = bg / 255
bg = np.clip((bg - 0.5) * c.get('bg_contrast', 1.18) + 0.5, 0, 1)
bg = bg * c.get('bg_gain', 0.82)

# subject: colour, contrast, clarity
sj = src / 255
sc = c.get('subj', {})
lum2 = sj.mean(2, keepdims=True)
sj = lum2 + (sj - lum2) * sc.get('sat', 1.1)
sj = np.clip((sj - 0.5) * sc.get('contrast', 1.08) + 0.5, 0, 1)
w = sc.get('warm', 0.03)
sj = sj * np.array([1 + w, 1, 1 - w * 1.4])
sj = sj + (sj - cv2.GaussianBlur(sj, (0, 0), 22)) * sc.get('clarity', 0.35)
sj = sj + (sj - cv2.GaussianBlur(sj, (0, 0), 1.4)) * sc.get('sharpen', 0.45)
sj = np.clip(sj, 0, 1)

# cast shadow + ambient occlusion around the subject
sdx, sdy, sbl, sop = c.get('shadow', [36, 28, 34, 0.55])
sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, sdx], [0, 1, sdy]]), (W, H)), (0, 0), sbl)
ao = cv2.GaussianBlur(a, (0, 0), 140)
bg = bg * (1 - sop * sh[..., None]) * (1 - 0.35 * ao[..., None])

# vignette / dark top & bottom
v = np.ones((H, W), np.float32)
td = c.get('top_dark', [0.0, 0.42, 0.12])
v *= np.clip(td[2] + (1 - td[2]) * (yy / H - td[0]) / (td[1] - td[0]), td[2], 1)
bd = c.get('bottom_dark', [0.72, 1.0, 0.45])
v *= np.clip(1 - (1 - bd[2]) * (yy / H - bd[0]) / (bd[1] - bd[0]), bd[2], 1)
rr = ((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .55) / (H * .75)) ** 2
v *= np.clip(1 - 0.35 * rr, 0.45, 1)

# warm light leak
leak = np.zeros((H, W, 3), np.float32)
for cx, cy, rad, st, col in c.get('leak', []):
    d = np.sqrt(((xx - cx * W) / (rad * W)) ** 2 + ((yy - cy * H) / (rad * W)) ** 2)
    g = np.clip(1 - d, 0, 1) ** 1.6 * st
    leak = 1 - (1 - leak) * (1 - g[..., None] * (np.array(col, np.float32) / 255))

A = a[..., None]
bgv = bg * v[..., None]
sjv = sj * (0.55 + 0.45 * v[..., None]) ** 0.6
edge = np.clip(a - cv2.erode(a, np.ones((9, 9), np.uint8)), 0, 1)
edge = cv2.GaussianBlur(edge, (0, 0), 4)[..., None]
rimlight = edge * leak * c.get('rim', 1.2)
out_bg = 1 - (1 - bgv) * (1 - leak)
out_sj = 1 - (1 - sjv) * (1 - leak * c.get('leak_on_subject', 0.45))
res = out_bg * (1 - A) + out_sj * A + rimlight
glow = cv2.GaussianBlur(np.clip(res - 0.75, 0, 1), (0, 0), 30)
res = np.clip(res + glow * 0.35, 0, 1)
rng = np.random.default_rng(3)
res = np.clip(res + rng.normal(0, c.get('grain', 0.018), (H, W, 1)).astype(np.float32), 0, 1) * 255
Image.fromarray(res.astype(np.uint8)).save(c['out'], quality=95)
if c.get('alpha_out'):
    Image.fromarray(np.dstack([res, a * 255]).astype(np.uint8), 'RGBA').save(c['alpha_out'])
print('ok', c['out'])
