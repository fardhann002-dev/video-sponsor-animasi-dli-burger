"""Video "Narik Ikan": 120 BPM, 60 fps, same calm engine as video 4 (see v5/shots.py for the meaning of every number). id = name of the shot, clip = footage."""
BPM, FPS = 120, 60
END = 62
SHOTS = [
 dict(id='burst', clip='6648', cut=dict(dz=-.22, rot=-2, si=.1, D=3), stab=30, ev=.80, keys=[(.6, 4.52, .32, 1.12, -2, .42, .66, .50, .62), (5.8, 5.42, .34, 1.34, 2, .28, .70, .46, .64, 3.8)]),
 dict(id='surface', clip='6648', cut=dict(dz=.32, rot=3, so=.2, si=.15), stab=30, ev=.80, keys=[(9.2, 8.12, .36, 1.34, -2, .72, .70, .53, .62), (13.2, 9.72, .34, 1.48, 2, .48, .75, .50, .62, 3.4)]),
 dict(id='lift', clip='6648', cut=dict(dz=-.34, rot=-3, so=.2, si=.15), stab=30, keys=[(17, 14.75, .40, 1.08, -2, .50, .72, .50, .66), (20.6, 16.55, .42, 1.05, 1, .50, .60, .50, .60, 3.2), (24.8, 18.75, .40, 1.16, 0, .58, .62, .50, .60, 3.6), (28.8, 20.95, .36, 1.36, -2, .66, .60, .52, .56, 3.6)]),
 dict(id='pull', clip='4222', cut=dict(dz=.26, rot=2, so=.2, si=.15), stab=30, g='night', keys=[(33, 11.35, .45, 1.04, 0, .42, .60, .46, .60), (36.4, 12.62, .36, 1.12, 2, .48, .62, .50, .62, 3)]),
 dict(id='laugh', clip='4222', cut=dict(dz=.26, rot=-3, so=.15, si=.12), stab=30, g='night', keys=[(40.2, 15.45, .28, 1.16, -2, .22, .50, .44, .52)]),
 dict(id='up', clip='4222', cut=dict(dz=-.26, rot=2, so=.15, si=.12), stab=30, g='night', keys=[(44.4, 17.55, .34, 1.02, 1, .58, .55, .50, .55), (49.2, 19.95, .26, 1.24, -2, .30, .55, .48, .56, 4)]),
 dict(id='end', clip='4222', cut=dict(dz=-.24, rot=-2, so=.12, si=.2, D=2.8), stab=30, g='night', keys=[(54.4, 31.15, .30, 1.05, 0, .52, .56, .50, .62)]),
]
TEXT = [
 dict(id='tarik', clip='burst', a=.1, b=6.6, ref=2.5, x=540, y=520, k=.12),
 dict(id='naik', clip='lift', a=18.2, b=23.2, ref=20, x=540, y=440, k=.3),
 dict(id='giliran', clip='end', a=54.2, b=99, ref=55.5, x=540, y=418, k=.3, s=.84),
 dict(id='name', clip='end', a=56.8, b=99, ref=57, x=618, y=1500, k=.0, s=.72),
]
