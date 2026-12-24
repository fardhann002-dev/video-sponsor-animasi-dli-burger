"""cover picture. usage: cover.py out.jpg [frame]   words in ../vid/v6/cv/{a,b}.png come from type_shoot.js"""
import sys, json, subprocess, os; out = sys.argv[1]; f = int(sys.argv[2]) if len(sys.argv) > 2 else 690; sys.argv = ['x']
import edit, cv2, numpy as np
O = edit.ROOT + '/vid/v6/cv'; os.makedirs(O, exist_ok=True); it = dict(edit.words(f)[0][0], t=2.25, q=9, shine=2.05); json.dump(dict(a=[it], b=[dict(id='name', t=2.2, q=9, x=540, y=1500, shine=9)]), open(O + '/l.json', 'w')); [os.remove(f'{O}/{k}.png') for k in 'ab' if os.path.exists(f'{O}/{k}.png')]
subprocess.run(['node', 'type_shoot.js', O + '/l.json', O], check=True)
b = (f + .5) / (edit.BEAT * edit.FPS); c = edit.on(b); x = edit.grade(edit.expose(c, b, 1, True).astype(np.float32), 'day', f); s, M = c.at(b); m = cv2.GaussianBlur(cv2.warpAffine(edit.soft_mask(c.name, s * c.fps), edit.view(M, 1), (1080, 1920)), (0, 0), 1.5)
for k in 'ab':
    t = cv2.imread(f'{O}/{k}.png', -1).astype(np.float32) / 255; a = t[..., 3:] * (1 - m[..., None] if k == 'a' else 1); sh = cv2.warpAffine(a[..., 0], np.float32([[1, 0, 12], [0, 1, 26]]), (1080, 1920)); sh = .34 * cv2.GaussianBlur(sh, (0, 0), 34) + .32 * cv2.GaussianBlur(sh, (0, 0), 9); x = x * (1 - sh[..., None]) * (1 - a) + t[..., :3] * a
cv2.imwrite(out, (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
