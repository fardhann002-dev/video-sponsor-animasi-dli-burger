"""AI slow motion: renders the in-between pictures of a list. usage: ai.py list part parts   (lines: clip frame sixteenth)
RIFE 4.22 lite finds the motion on a small picture; the full-size footage itself is then moved along it, so detail stays. Any picture width."""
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
def between(n, i, t):
    (a, x), (b, y) = pic(n, i), pic(n, i + 1); H0, W0 = a.shape[:2]; W, H, G, D, YX = const(W0, H0); f0, f1, k = s.run(X, {'img0': x, 'img1': y, 'timestep': np.full((1, 1, 1, 1), t, np.float32), 'tenFlow_div': D, 'backwarp_tenGrid': G}); f0, f1, k = (q.astype(np.float32) for q in (f0, f1, k)); up = lambda q: cv2.resize(q, (W0, H0), interpolation=cv2.INTER_LINEAR)
    w = lambda im, f: cv2.remap(im, YX[1] + up(f[0, 0]) * (W0 / 2), YX[0] + up(f[0, 1]) * (H0 / 2), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    k = up(k[0, 0])[..., None]; return np.clip(w(a, f0) * k + w(b, f1) * (1 - k) + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    L = sorted(l.split() for l in open(sys.argv[1]))[int(sys.argv[2])::int(sys.argv[3])]; O = R + '/vid/a7/ai'; os.makedirs(O, exist_ok=True)
    for n, i, q in L:
        i, q = int(i), int(q); p = f'{O}/{n}_{i:05d}_{q:02d}.jpg'
        if not os.path.exists(p): cv2.imwrite(p + '.tmp.jpg', between(n, i, q / 16), [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(p + '.tmp.jpg', p)
