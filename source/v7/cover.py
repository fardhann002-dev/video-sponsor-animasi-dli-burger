"""Cover pictures. usage: cover.py A|B out.jpg [frame]  (needs THREE and NODE_PATH like type.sh)"""
import sys, os, json, subprocess, cv2, numpy as np
k, out = sys.argv[1:3]; f = int(sys.argv[3]) if len(sys.argv) > 3 else dict(A=80, B=1800)[k]; sys.argv = ['x']; import wipe; O = wipe.R + '/cv' + k; os.makedirs(O, exist_ok=True)
W = dict(A=[dict(id='tim', t=2.6, q=9, x=540, y=430, s=1.06), dict(id='siang', t=2.6, q=9, x=270, y=625, s=.55), dict(id='malam', t=2.6, q=9, x=810, y=625, s=.53)], B=[dict(id='tarik', t=2.6, q=9, x=540, y=455, s=.80), dict(id='name', t=2.6, q=9, x=618, y=1500, s=.72)])[k]
json.dump({f'{f:05d}': W}, open(O + '/l.json', 'w')); p = f'{O}/{f:05d}.png'; os.path.exists(p) and os.remove(p); subprocess.run(['node', '../v5/type_shoot.js', O + '/l.json', O], check=True)
if k == 'A': x = wipe.frame(f, 1, True, O)
else: import ramp; from look import badge; ramp.TEXT = []; b = (f + .5) / (ramp.BEAT * ramp.FPS); c = ramp.on(b); g = c.d.get('g', 'day'); x = ramp.tint(ramp.grade(ramp.expose(c, b, 1, True).astype(np.float32), g, f), g); x = (np.clip(badge(wipe.lay(x, cv2.imread(p, -1), 1), 3, 1, 1500, 138, 172), 0, 1) * 255 + .5).astype(np.uint8)
cv2.imwrite(out, x, [1, 94])
