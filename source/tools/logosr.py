"""Sharper Obara logo from the printed sign: align ~170 frames of the same sign, average them at 6x, flatten to a circle.
Real detail only (no AI upscaling). usage: logosr.py sign.MOV out.png"""
import sys, subprocess, numpy as np, cv2
src, out = sys.argv[1:3]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'crop=300:300:150:0', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 300, 300, 3)
K = 6
g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
sharp = np.array([cv2.Laplacian(x, cv2.CV_64F).var() for x in g]); r = int(np.argmax(sharp)); print('frames', len(F), 'ref', r)
sift = cv2.SIFT_create(contrastThreshold=.01); up = [cv2.resize(x, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) for x in g]
kr, dr = sift.detectAndCompute(up[r], None); acc = np.zeros((300 * K, 300 * K, 3)); n = 0; bf = cv2.BFMatcher()
S = np.diag([K, K, 1.0]); s2 = np.diag([2.0, 2, 1])
for i in np.argsort(-sharp)[:int(len(F) * .85)]:
    k, d = sift.detectAndCompute(up[i], None)
    m = [a for a, b in bf.knnMatch(d, dr, k=2) if a.distance < .7 * b.distance]
    if len(m) < 25: continue
    H, inl = cv2.findHomography(np.float32([k[a.queryIdx].pt for a in m]), np.float32([kr[a.trainIdx].pt for a in m]), cv2.RANSAC, 1.0)
    if H is None or inl.sum() < 20: continue
    M = S @ np.linalg.inv(s2) @ H @ s2                       # frame px -> ref px * K
    acc += cv2.warpPerspective(F[i], M, (300 * K, 300 * K), flags=cv2.INTER_CUBIC); n += 1
im = (acc / n).astype(np.float32); print('averaged', n)
cv2.imwrite(out, im)
# --- flatten: match the existing 280px logo (orientation + circle), then white-balance and sharpen
import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = cv2.imread(ROOT + '/fd9/site/img/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32); al = R[..., 3:] / 255
ref = R[..., :3] * al + 255 * (1 - al); N = 1024; ref = cv2.resize(ref, (N, N), interpolation=cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:N, 0:N]; rad = np.hypot(xx - N / 2 + .5, yy - N / 2 + .5) / (N / 2)
a8 = np.clip(im, 0, 255).astype(np.uint8); sm = cv2.resize(a8, (900, 900), interpolation=cv2.INTER_AREA)
gr = lambda x: cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(np.clip(x, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY))
k1, d1 = sift.detectAndCompute(gr(cv2.resize(ref, (512, 512))), None); k2, d2 = sift.detectAndCompute(gr(sm), None)
m = [a for a, b in bf.knnMatch(d1, d2, k=2) if a.distance < .8 * b.distance]
H, inl = cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in m]) * 2, np.float32([k2[a.trainIdx].pt for a in m]) * 2, cv2.RANSAC, 8.0)
print('match', len(m), 'inliers', int(inl.sum()))
mask = (rad < .93).astype(np.uint8) * 255; G = lambda x: cv2.GaussianBlur(cv2.cvtColor(np.clip(x, 0, 255).astype(np.float32), cv2.COLOR_BGR2GRAY), (0, 0), 4)
try: cc, H = cv2.findTransformECC(G(ref), G(im), H.astype(np.float32), cv2.MOTION_HOMOGRAPHY, (3, 120, 1e-6), mask, 5); print('ecc %.3f' % cc)
except cv2.error as e: print('ecc skipped')
L = cv2.warpPerspective(im, H, (N, N), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP).astype(np.float32)
ring = (rad > .9) & (rad < .955)                             # white border of the disc
wp = np.percentile(L[ring], 60, axis=0); bk = np.percentile(L[rad < .9], .4, axis=0); print('white', wp, 'black', bk)
L = np.clip((L - bk) / (wp - bk), 0, 1.1); L = np.clip(L * 1.02, 0, None)
for s, k in ((2.2, 1.3), (5, .5)): L = L + k * (L - cv2.GaussianBlur(L, (0, 0), s))
L = np.clip(L, 0, 1); lum = L.mean(2, keepdims=True); L = np.clip(lum + (L - lum) * 1.35, 0, 1)
w = np.clip((rad - .915) / .03, 0, 1)[..., None]; L = L * (1 - w) + w     # clean white edge
A = np.clip((1 - rad) * N / 2, 0, 1)[..., None]
cv2.imwrite(out.replace('.png', '_flat.png'), (np.dstack([L, A]) * 255).astype(np.uint8))
