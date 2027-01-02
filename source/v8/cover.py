"""Cover pictures: the person as a sticker on a plain colour, small clean words. usage: cover.py 7|8 out.jpg"""
import os, sys; k, out = sys.argv[1:3]; os.environ['EDIT'] = 'cuts' + k; import recap as r, numpy as np, cv2; jj = r.jj
YL, WH = (255, 210, 63), (255, 255, 255)
V = dict(**{'7': dict(clip='4117', i=3030, box=(0, 0, 1080, 1920), lo=.16, col=((26, 100, 184), (17, 76, 150)), s=1.06, x=508, y=2375, lift=.74, words=[('11,76 kg', 236, 'InterDisplay-ExtraBold', -.045, 205, YL), ('Umpan kamu apa?', 100, 'InterDisplay-Bold', -.02, 520, WH)], bad=(190, 1590, 210)),
                '8': dict(clip='6653', i=349, box=(0, 860, 1080, 1920), lo=.35, col=((20, 62, 126), (11, 37, 69)), s=1.16, x=540, y=1920, words=[('Nggak punya', 158, 'InterDisplay-ExtraBold', -.04, 250, WH), ('pancing?', 158, 'InterDisplay-ExtraBold', -.04, 425, YL), ('Sewa aja.', 92, 'InterDisplay-Bold', -.02, 640, WH)], bad=(930, 1560, 200))})[k]
im = jj.pic(V['clip'], V['i']); o = (im.shape[1] - 1080) // 2; im = im[:, o:o + 1080]; x0, y0, x1, y1 = V['box']
def alpha(a):
    """mask of the crop, seen twice (also mirrored) for a steadier edge"""
    def one(q): z = cv2.cvtColor(cv2.resize(q, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32); z = (z / z.max() - .5).transpose(2, 0, 1)[None]; y = S.run(None, {S.get_inputs()[0].name: z})[0][0, 0]; return cv2.resize((y - y.min()) / (y.max() - y.min()), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC)
    return np.clip((one(a) + one(a[:, ::-1])[:, ::-1]) / 2, 0, 1)
import onnxruntime as ort; S = ort.InferenceSession(r.R + '/models/isnet.onnx', providers=['CPUExecutionProvider']); A = np.zeros(im.shape[:2], np.float32); A[y0:y1, x0:x1] = alpha(im[y0:y1, x0:x1]); A = np.clip((A - V['lo']) / .3, 0, 1)
n, L, st, _ = cv2.connectedComponentsWithStats((A > .5).astype(np.uint8)); A *= cv2.GaussianBlur(np.isin(L, [i for i in range(1, n) if st[i, 4] > 9000]).astype(np.float32), (0, 0), 1.5)
P = r.film((im.astype(np.float32) / 255) ** V.get('lift', 1.), 'day', 1.06 if 'lift' not in V else .98); s = V['s']; M = np.float32([[s, 0, V['x'] - 540 * s], [0, s, V['y'] - 1920 * s]]); P = cv2.warpAffine(P, M, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); A = cv2.warpAffine(A, M, (1080, 1920), flags=cv2.INTER_CUBIC); A = cv2.GaussianBlur(np.clip(A, 0, 1), (0, 0), 1.2)
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (39, 39)); W = cv2.GaussianBlur(cv2.dilate((A > .4).astype(np.float32), K), (0, 0), 2.2); W = np.clip((W - .35) / .3, 0, 1)
x = r.paper(V['col'], 1920, 1080); sh = cv2.GaussianBlur(np.vstack([W[:1].repeat(16, 0), W[:-16]]), (0, 0), 22)[..., None]; x *= 1 - .30 * sh
for t, px, wt, sp, y, ink in V['words']: m = r.line(t, px, wt, sp); h, w = m.shape; X = (1080 - w) // 2; q = m[:, max(-X, 0):max(-X, 0) + 1080]; X = max(X, 0); z = x[y:y + h, X:X + q.shape[1]]; z[:] = z * (1 - q[..., None]) + np.array(ink[::-1], np.float32) / 255 * q[..., None]
x = x * (1 - W[..., None]) + W[..., None]; x = x * (1 - A[..., None]) + np.clip(P, 0, 1) * A[..., None]; x = r.badge(np.clip(x, 0, 1).astype(np.float32), 3, 1, V['bad'][1], V['bad'][2], V['bad'][0]); cv2.imwrite(out, (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [1, 94])
