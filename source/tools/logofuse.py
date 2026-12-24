"""Logo for close-ups: fine detail from the printed sign (logosr.py), colours from the official 280px logo. usage: logofuse.py flat.png out.png"""
import os, sys, numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; N = a.shape[0]
r = cv2.imread(ROOT + '/fd9/site/img/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
ref = r[..., :3] * r[..., 3:] + 1 - r[..., 3:]; ref = np.clip(cv2.resize(ref, (N, N), interpolation=cv2.INTER_CUBIC), 0, 1)
g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
ref = cv2.bilateralFilter(ref, 0, .12, 5); S = 9
la = a[..., :3].mean(2, keepdims=True); hp = (la[..., 0] - g(la[..., 0], S))[..., None]
low = g(ref, S); L = low + hp * .92 + (ref - g(ref, S) - (ref - g(ref, S)).mean(2, keepdims=True)) * .8      # chroma edges from the official file
yy, xx = np.mgrid[0:N, 0:N]; rad = np.hypot(xx - N / 2 + .5, yy - N / 2 + .5) / (N / 2)
dark = np.clip((.62 - la) / .35, 0, 1) * np.clip((.75 - low.mean(2, keepdims=True)) / .3 + .55, 0, 1)
navy = np.array([.27, .12, .07], np.float32); txt = (((yy < N * .36) & (rad > .615)) | (yy > N * .715))[..., None] & (rad < .84)[..., None]
L = np.where(txt, L * (1 - dark * .85) + navy * dark * .85, L)
w = np.clip((rad - .925) / .03, 0, 1)[..., None]; L = np.clip(L, 0, 1) * (1 - w) + w
cv2.imwrite(sys.argv[2], (np.dstack([L, a[..., 3:]]) * 255).astype(np.uint8))
