"""Video 4 (calm version): 120 BPM, 60 fps. One dict per clip.
cut  : gentle move that carries the previous clip into this one (dz octaves, rotation deg, dx, dy in screen widths/heights), D = length in beats, so/si = extra source seconds around the cut
keys : (beat of arrival, source second, slow-motion speed at rest, zoom, rotation, lock point in the picture x y, where it sits on screen x y[, D of the move into this key])
TEXT : 3D words (type.js): clip it belongs to, first and last beat, beat whose camera pose it was placed for, screen position; behind = passes behind the person, k = how much of the camera move the word follows"""
BPM, FPS = 120, 60
END = 66
SHOTS = [
 dict(clip='4246', cut=dict(dz=-.22, rot=-2, si=.1, D=3), stab=30, keys=[(1.5, 23.15, .36, 1.10, -2.5, .54, .72, .53, .67), (6.5, 24.72, .36, 1.28, 2.5, .50, .74, .50, .67, 4)]),
 dict(clip='6648', cut=dict(dz=.45, rot=4, so=.2, si=.15), stab=30, ev=.84, keys=[(10, 4.47, .38, 1.55, -3, .44, .655, .50, .58)]),
 dict(clip='6676', cut=dict(dz=-.40, rot=-3, so=.1, si=.5, D=2.8), stab=16, keys=[(13.5, 32.2, .55, 1.16, -2, .42, .62, .48, .58), (18, 37.0, .5, 1.07, 0, .5, .5, .5, .5, 4.3)]),
 dict(clip='6673', cut=dict(dz=.38, rot=3, so=.3, si=.12), stab=30, keys=[(21.5, .40, .30, 1.10, -2, .49, .64, .50, .62), (25.5, 1.42, .32, 1.46, 3, .42, .67, .50, .58, 2.4), (29, 4.12, .34, 1.18, -2, .50, .74, .50, .66, 3.3)]),
 dict(clip='4203', cut=dict(dz=.32, rot=-3, so=.2, si=.12), stab=30, keys=[(32, 21.05, .42, 1.08, 0, .55, .50, .52, .50), (35.5, 22.80, .32, 1.16, -2, .5, .42, .5, .42, 2.6)]),
 dict(clip='4194', cut=dict(dz=-.35, rot=2, so=.2, si=.1), stab=30, keys=[(40, .50, .5, 1.20, -3, .52, .80, .56, .74)]),
 dict(clip='6699', cut=dict(dz=-0.724, rot=4, so=.1, si=.1, dx=0.151, dy=-0.030, D=2.6), stab=30, g='night', keys=[(43.5, 1.95, .5, 1.28, 3, .33, .80, .46, .74)]),
 dict(clip='6689', cut=dict(dz=.32, rot=-3, so=.1, si=.4), stab=30, g='night', keys=[(47, 8.25, .42, 1.18, 2, .52, .74, .50, .68), (50.5, 11.75, .32, 1.44, -3, .56, .66, .50, .56, 3.3)]),
 dict(clip='6705', cut=dict(dz=.32, rot=3, so=.2, si=.12), stab=30, g='night', keys=[(53.5, 4.20, .45, 1.10, 2, .5, .56, .5, .56), (56.5, 5.95, .38, 1.34, -2, .5, .56, .5, .54, 2.8)]),
 dict(clip='6704', cut=dict(dz=.22, rot=-2, so=.2, si=1.9, D=3), stab=14, g='night', keys=[(60.5, 30.4, .55, 1.06, 0, .5, .5, .5, .5)]),
]
TEXT = [
 dict(id='tebar', clip='4246', a=1.0, b=5.9, ref=2.5, x=715, y=455, k=.3),
 dict(id='strike', clip='6673', a=20.9, b=24.7, ref=22, x=540, y=610, behind=True),
 dict(id='jackpot', clip='4203', a=35.3, b=39, ref=36.2, x=520, y=1395),
 dict(id='hari', clip='4194', clip2='6699', a=39.6, b=46, ref=40.5, x=540, y=470, flip=42.1),
 dict(id='end', clip='6704', a=59.4, b=99, ref=61, x=540, y=445, k=.3),
]
