"""Locks day and night pictures of the same spot onto each other. usage: reg.py pair   -> ../vid/a7/reg/<pair>.npz (frame -> shared picture, one matrix per source frame) + a check picture"""
import sys, os, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/vid/a7'; cv2.setNumThreads(2)
# pair: (clip, first, last, reference) for day and for night
PAIR = dict(park=(('6675', 0, 70, 20), ('6702', 0, 92, 30)), warung=(('6675', 326, 395, 354), ('6702', 250, 306, 284)), pond=(('6672', 88, 146, 116), ('6692', 358, 436, 396)), strike=(('6673', 20, 88, 50), ('6689', 88, 184, 120)))
pic = lambda n, i: cv2.imread(f'{R}/src/{n}/{i:05d}.jpg'); cla = cv2.createCLAHE(4, (12, 20)); G = lambda n, i: cla.apply(cv2.cvtColor(pic(n, i), cv2.COLOR_BGR2GRAY))
def track(n, a, b, r):
    """similarity from every frame to the reference frame, by following the same points outward from it"""
    M = {r: np.eye(3)}; g0 = G(n, r); p0 = cv2.goodFeaturesToTrack(g0, 1500, .006, 14).astype(np.float32); err = []
    for st in (1, -1):
        g, p, ok = g0, p0.copy(), np.ones(len(p0), bool)
        for i in (range(r + 1, b + 1) if st > 0 else range(r - 1, a - 1, -1)):
            h = G(n, i); q, s, _ = cv2.calcOpticalFlowPyrLK(g, h, p, None, winSize=(31, 31), maxLevel=4); w, s2, _ = cv2.calcOpticalFlowPyrLK(h, g, q, None, winSize=(31, 31), maxLevel=4); ok &= (s[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(w - p).max((1, 2)) < 1); A, inl = cv2.estimateAffinePartial2D(q[ok], p0[ok], method=cv2.RANSAC, ransacReprojThreshold=3, maxIters=4000)
            M[i] = np.vstack([A, [0, 0, 1]]); err.append((int(inl.sum()), int(ok.sum()))); g, p = h, q
    print(n, 'frames', a, b, 'fewest matched points', min(err)); return np.stack([M[i] for i in range(a, b + 1)])
def match(D, N):
    """night reference -> day reference"""
    sf = cv2.SIFT_create(12000, contrastThreshold=.012); rs = lambda d: np.sqrt(d / (d.sum(1, keepdims=True) + 1e-6)); (ka, da), (kb, db) = (sf.detectAndCompute(G(n, r), None) for n, _, _, r in (D, N)); q = [u for u, v in cv2.BFMatcher().knnMatch(rs(db), rs(da), k=2) if u.distance < .86 * v.distance]; P, Q = np.float32([kb[u.queryIdx].pt for u in q]), np.float32([ka[u.trainIdx].pt for u in q])
    A, inl = cv2.estimateAffinePartial2D(P, Q, method=cv2.RANSAC, ransacReprojThreshold=14, maxIters=20000); k = inl[:, 0] > 0; e = np.linalg.norm(P[k] @ A[:, :2].T + A[:, 2] - Q[k], axis=1); print('night to day: points', k.sum(), 'scale %.3f turn %.2f shift %.0f %.0f' % (np.hypot(*A[:, 0]), np.degrees(np.arctan2(A[1, 0], A[0, 0])), *A[:, 2]), 'median error %.1f px' % np.median(e)); return np.vstack([A, [0, 0, 1]])
if __name__ == '__main__':
    k = sys.argv[1]; D, N = PAIR[k]; Md, Mn = track(*D), track(*N); H = match(D, N) if k != 'strike' else np.eye(3)
    a = np.arctan2(H[1, 0], H[0, 0]) / 2; C = np.array([540, 960.]); q = np.eye(3); q[:2, :2] = [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]; q[:2, 2] = C - q[:2, :2] @ C       # share the tilt difference between both
    Md, Mn = q @ Md, q @ H @ Mn; os.makedirs(R + '/reg', exist_ok=True); np.savez(f'{R}/reg/{k}.npz', day=Md, day0=D[1], dayc=D[0], night=Mn, night0=N[1], nightc=N[0])
    L = []
    for u, v in ((0, 0), (.5, .5), (1, 1)):
        x, y = (cv2.warpAffine(pic(c, a + round(t * (b - a))), m[round(t * (b - a)), :2], (1080, 1920)) for (c, a, b, _), m, t in ((D, Md, u), (N, Mn, v))); z = x.copy(); s = 160
        for j in range(0, 1080 // s + 1):
            if j % 2: z[:, j * s:(j + 1) * s] = y[:, j * s:(j + 1) * s]
        L.append(cv2.resize(z, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'{R}/reg/{k}.jpg', np.hstack(L), [1, 88])
