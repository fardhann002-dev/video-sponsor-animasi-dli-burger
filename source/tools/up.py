import sys, numpy as np, cv2, onnxruntime as ort
M = sys.argv[3]
sess = ort.InferenceSession(M, providers=['CPUExecutionProvider'])
im = cv2.imread(sys.argv[1])[..., ::-1].astype(np.float32) / 255
H, W = im.shape[:2]; T = 256; pad = 16
x = np.transpose(im[:64, :64], (2, 0, 1))[None]
sc = sess.run(None, {'input': x})[0].shape[2] // 64
out = np.zeros((H * sc, W * sc, 3), np.float32)
for y in range(0, H, T):
    for x0 in range(0, W, T):
        ya, yb = max(0, y - pad), min(H, y + T + pad); xa, xb = max(0, x0 - pad), min(W, x0 + T + pad)
        tile = np.ascontiguousarray(np.transpose(im[ya:yb, xa:xb], (2, 0, 1))[None])
        r = np.transpose(sess.run(None, {'input': tile})[0][0], (1, 2, 0))
        oy, ox = (y - ya) * sc, (x0 - xa) * sc; h = min(T, H - y) * sc; w = min(T, W - x0) * sc
        out[y * sc:y * sc + h, x0 * sc:x0 * sc + w] = r[oy:oy + h, ox:ox + w]
out = np.clip(out, 0, 1)[..., ::-1] * 255
cv2.imwrite(sys.argv[2], out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('scale', sc, out.shape)
