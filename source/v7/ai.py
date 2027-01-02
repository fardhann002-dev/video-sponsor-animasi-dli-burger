"""AI slow motion: renders the in-between pictures of a list. usage: ai.py list part parts   (lines: clip frame sixteenth)
RIFE 4.22 lite finds the motion on a small picture, once per pair of real pictures; the full-size footage itself is then moved along it, so detail stays. Any picture width."""
import os, sys, numpy as np, cv2, onnx, onnxruntime as ort
from onnx import helper, TensorProto
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X = ['/flownet/Concat_10_output_0', '/flownet/Concat_11_output_0', '/flownet/Sigmoid_output_0']; cv2.setNumThreads(1)
m = onnx.load(R + '/models/rife422l.onnx'); del m.graph.output[:]; m.graph.output.extend(helper.make_tensor_value_info(x, TensorProto.FLOAT, None) for x in X)
o = ort.SessionOptions(); o.intra_op_num_threads = 1; s = ort.InferenceSession(m.SerializeToString(), o, providers=['CPUExecutionProvider']); C, K = {}, {}
def const(W0, H0):
    if W0 not in K: H, W = 1024, 576 if W0 == 1080 else 768; gx, gy = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)); K[W0] = W, H, np.stack([gx, gy])[None].astype(np.float32), np.array([(W - 1) / 2, (H - 1) / 2], np.float32), np.mgrid[0:H0, 0:W0].astype(np.float32)
    return K[W0]
def pic(n, i):
    if (n, i) not in C:
        if len(C) > 4: C.clear()
        a = cv2.imread(f'{R}/vid/a7/src/{n}/{i:05d}.jpg'); W, H = const(a.shape[1], a.shape[0])[:2]; C[n, i] = a, cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
    return C[n, i]
HALF, HARD = {}, .5
def half(n, i):
    """motion seen from the exact middle between two pictures (one AI run for the whole pair), and which of the two to trust"""
    if (n, i) not in HALF:
        HALF.clear(); (a, x), (b, y) = pic(n, i), pic(n, i + 1); H0, W0 = a.shape[:2]; W, H, G, D, YX = const(W0, H0); f0, f1, k = s.run(X, {'img0': x, 'img1': y, 'timestep': np.full((1, 1, 1, 1), .5, np.float32), 'tenFlow_div': D, 'backwarp_tenGrid': G}); f0, f1, k = (q.astype(np.float32) for q in (f0, f1, k)); up = lambda q: cv2.resize(q, (W0, H0), interpolation=cv2.INTER_LINEAR)
        HALF[n, i] = np.stack([up(f0[0, 0]) * (W0 / 2), up(f0[0, 1]) * (H0 / 2)]), np.stack([up(f1[0, 0]) * (W0 / 2), up(f1[0, 1]) * (H0 / 2)]), up(k[0, 0])[..., None]
    return HALF[n, i]
def between(n, i, t):
    """the motion grows evenly with time, so the first in-between grows out of one real picture and the last one melts into the next: no jump half way"""
    a, b = pic(n, i)[0], pic(n, i + 1)[0]; f0, f1, m = half(n, i); YX = const(a.shape[1], a.shape[0])[4]; w = lambda im, f: cv2.remap(im, YX[1] + f[0], YX[0] + f[1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m = .5 + HARD * (m - .5); k = (1 - t) * m / ((1 - t) * m + t * (1 - m)); return np.clip(w(a, f0 * (2 * t)) * k + w(b, f1 * (2 - 2 * t)) * (1 - k) + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    L = sorted(l.split() for l in open(sys.argv[1]) if l.strip()); P = sorted({(n, i) for n, i, q in L})[int(sys.argv[2])::int(sys.argv[3])]; P = set(P); L = [l for l in L if (l[0], l[1]) in P]; O = R + '/vid/a7/ai2'; os.makedirs(O, exist_ok=True)
    for n, i, q in L:
        i, q = int(i), int(q); p = f'{O}/{n}_{i:05d}_{q:02d}.jpg'
        if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', between(n, i, q / 16), [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(p + '.tmp.jpg', p)
