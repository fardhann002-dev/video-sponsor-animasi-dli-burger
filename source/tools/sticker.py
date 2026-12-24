"""Make a white-outlined sticker cutout.
usage: python3 -I sticker.py src mask out x0 y0 x1 y1 target_h outline_px [sat] [contrast]
crop box is in source-image pixels; mask is resized to the source size."""
import sys, numpy as np, cv2
from PIL import Image, ImageEnhance
src, mask, out = sys.argv[1:4]
x0, y0, x1, y1, th, ol = map(int, sys.argv[4:10])
sat = float(sys.argv[10]) if len(sys.argv) > 10 else 1.1
con = float(sys.argv[11]) if len(sys.argv) > 11 else 1.05
im = Image.open(src).convert('RGB')
m = Image.open(mask).convert('L').resize(im.size, Image.BICUBIC)
im = im.crop((x0, y0, x1, y1)); m = m.crop((x0, y0, x1, y1))
s = th / im.size[1]
W, H = round(im.size[0] * s), th
im = im.resize((W, H), Image.LANCZOS); m = m.resize((W, H), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Contrast(im).enhance(con)
a = np.array(m).astype(np.float32) / 255
# pad so the outline has room on the sides and top (bottom is a straight crop)
P = ol * 2
A = np.zeros((H + P, W + 2 * P), np.float32); A[P:, P:P + W] = a
RGB = np.zeros((H + P, W + 2 * P, 3), np.float32); RGB[P:, P:P + W] = np.array(im, np.float32)
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ol + 1, 2 * ol + 1))
outline = cv2.dilate((A > 0.5).astype(np.uint8), k).astype(np.float32)
outline = cv2.GaussianBlur(outline, (0, 0), max(1, ol / 6))
# soft-close small gaps (between arms/body) so the outline reads as one sticker
outline = np.clip(outline, 0, 1)
white = np.ones_like(RGB) * 255
Af = A[..., None]
rgb = RGB * Af + white * (1 - Af)
alpha = np.maximum(outline, A)
# straight bottom edge: no outline below the crop line
alpha[-2:, :] = A[-2:, :]
Image.fromarray(np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(out)
print(out, (W + 2 * P, H + P))
