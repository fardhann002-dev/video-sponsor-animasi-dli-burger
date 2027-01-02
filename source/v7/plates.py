"""Blurs number plates in extracted frames: boxes marked in one frame follow the camera (homography from features around the bikes).
usage: plates.py   -> ../vid/a7/src/6676p/ = clip 6676 with its car-park seconds made unreadable, the rest linked"""
import os, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/vid/a7/src'; N, O = '6676', '6676p'
REF = {15: (0, 78, [(0, 1228, 44, 1262), (94, 1258, 164, 1304), (228, 1188, 282, 1224), (350, 1232, 404, 1274), (450, 1228, 510, 1266), (534, 1174, 580, 1206), (646, 1164, 690, 1194), (74, 1124, 112, 1150), (874, 1152, 916, 1182), (926, 1146, 974, 1176), (684, 1120, 714, 1144), (826, 1300, 876, 1350), (896, 1226, 930, 1254), (340, 1180, 384, 1204)]),
       120: (79, 200, [(434, 1202, 484, 1234), (518, 1238, 584, 1278), (630, 1184, 684, 1220), (750, 1234, 810, 1276), (858, 1244, 924, 1286), (946, 1190, 1006, 1226), (490, 1110, 532, 1138), (784, 1190, 836, 1220), (1036, 1160, 1080, 1194)]),
       279: (201, 330, [(660, 1190, 716, 1226), (754, 1242, 822, 1280), (874, 1192, 936, 1224), (1022, 1256, 1080, 1296), (718, 1100, 760, 1128), (904, 1108, 942, 1136), (948, 1190, 1004, 1222)])}
def feats(i): g = cv2.imread(f'{R}/{N}/{i:05d}.jpg', 0); m = np.zeros_like(g); m[950:1500] = 255; return cv2.SIFT_create(3000).detectAndCompute(g, m)
def work(a):
    r, L = a; k0, d0 = feats(r); B = REF[r][2]
    for i in L:
        p = f'{O}/{i:05d}.jpg'; im = cv2.imread(f'{R}/{N}/{i:05d}.jpg'); k1, d1 = feats(i); M = [m for m, n in cv2.BFMatcher().knnMatch(d0, d1, 2) if m.distance < .72 * n.distance]
        H, q = cv2.findHomography(np.float32([k0[m.queryIdx].pt for m in M]), np.float32([k1[m.trainIdx].pt for m in M]), cv2.RANSAC, 6.); mk = np.zeros(im.shape[:2], np.float32)
        for x0, y0, x1, y1 in B:
            c = cv2.perspectiveTransform(np.float32([[[x0 - 5, y0 - 5], [x1 + 5, y0 - 5], [x1 + 5, y1 + 5], [x0 - 5, y1 + 5]]]), H)[0]; cv2.fillConvexPoly(mk, c.round().astype(np.int32), 1.)
        mk = cv2.GaussianBlur(mk, (0, 0), 3)[..., None]; cv2.imwrite(f'{R}/{p}', (im * (1 - mk) + cv2.GaussianBlur(im, (0, 0), 9) * mk + .5).astype(np.uint8), [1, 95])
    return r, len(L), len(M), int(q.sum())
if __name__ == '__main__':
    os.makedirs(f'{R}/{O}', exist_ok=True); J, A = [], sorted(int(f[:5]) for f in os.listdir(f'{R}/{N}') if f.endswith('.jpg'))
    for i in A:
        p = f'{R}/{O}/{i:05d}.jpg'
        if os.path.lexists(p): os.remove(p)
        if i > 330: os.symlink(f'../{N}/{i:05d}.jpg', p)
    # only the seconds that are used: near each marked frame
    for r, (a, b, _) in REF.items(): L = [i for i in A if max(a, r - 24) <= i <= min(b, r + 54)]; J += [(r, L[k::2]) for k in (0, 1)]
    with ProcessPoolExecutor(4) as P: [print(*q) for q in P.map(work, J)]
