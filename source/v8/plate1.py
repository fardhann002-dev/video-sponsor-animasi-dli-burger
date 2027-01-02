"""Blurs the one readable number plate in clip 6215 (follows it from frame to frame) -> clip 6215p"""
import os, cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A, B = R + '/vid/a7/src/6215', R + '/vid/a7/src/6215p'; os.makedirs(B, exist_ok=True)
x, y = 585, 1330; f0 = cv2.imread(f'{A}/00020.jpg'); t = f0[y:y + 110, x:x + 75]                                       # back of the scooter; the plate sits in its lower half
for i in range(0, 33):
    im = cv2.imread(f'{A}/{i:05d}.jpg'); y0, x0 = y - 120, max(x - 160, 0); m = cv2.matchTemplate(im[y0:y + 230, x0:x + 240], t, cv2.TM_CCOEFF_NORMED); _, v, _, (dx, dy) = cv2.minMaxLoc(m); X, Y = x0 + dx, y0 + dy
    k = np.zeros(im.shape[:2], np.float32); cv2.rectangle(k, (X + 4, Y + 66), (X + 68, Y + 104), 1., -1); k = cv2.GaussianBlur(k, (0, 0), 3)[..., None]; im = (im * (1 - k) + cv2.GaussianBlur(im, (0, 0), 9) * k).astype(np.uint8); cv2.imwrite(f'{B}/{i:05d}.jpg', im, [1, 96])
    if i % 9 == 0: print(i, X, Y, round(v, 2))
