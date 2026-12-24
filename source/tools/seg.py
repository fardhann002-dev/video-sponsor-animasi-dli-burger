import sys, numpy as np, cv2
from PIL import Image
from rembg import new_session, remove
sess = new_session('birefnet-general-lite')
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert('RGB')
    small = im.copy(); small.thumbnail((1600, 1600))
    m = remove(small, session=sess, only_mask=True)
    m = np.array(m.resize(im.size, Image.BICUBIC))
    b = (m > 128).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = (lab == k)
        keep = cv2.dilate(keep.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
        m = (m * keep).astype(np.uint8)
    Image.fromarray(m).save(dst); print(dst, im.size)
