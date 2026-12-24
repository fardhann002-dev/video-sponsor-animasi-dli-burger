"""Video 4 (smooth version): 120 BPM, 60 fps. One dict per clip.
cut  : move that carries the previous clip into this one (dz octaves, rotation deg, dx, dy in screen widths/heights), D = length in beats, so/si = extra source seconds rushed before/after the cut
keys : (beat of arrival, source second, slow-motion speed at rest, zoom, rotation, lock point in the picture x y, where it sits on screen x y[, D of the move into this key])"""
BPM, FPS = 120, 60
END = 46.5
SHOTS = [
 dict(clip='4246', cut=dict(dz=-1.3, rot=-16, so=0, si=.5, D=1.6), stab=30, keys=[(1, 21.55, .32, 1.22, -7, .55, .70, .52, .58), (3.5, 23.75, .34, 1.50, 7, .58, .76, .52, .60, 1.4)]),
 dict(clip='6648', cut=dict(dz=1.5, rot=22, so=.35, si=.25), stab=30, ev=.84, keys=[(6, 4.50, .42, 1.72, -5, .44, .655, .50, .58)]),
 dict(clip='6676', cut=dict(dz=-1.5, rot=-14, so=.25, si=.4), stab=7, keys=[(8, 1.0, .8, 1.08, 0, .5, .5, .5, .5), (9, 13.6, .8, 1.25, -5, .31, .62, .46, .57), (10, 24.7, .35, 1.30, 7, .30, .55, .47, .50), (11.5, 36.6, .6, 1.08, 0, .5, .5, .5, .5, 1.4)]),
 dict(clip='4193', cut=dict(dz=.15, rot=6, dx=1.2, so=.3, si=.2), stab=7, keys=[(13, 9.1, .8, 1.10, -2, .5, .5, .5, .5), (14, 1.45, .6, 1.42, 4, .36, .84, .48, .66, 1.3)]),
 dict(clip='6673', cut=dict(dz=-.8, rot=62, so=.1, si=.10), stab=30, lock=.18, keys=[(15, .42, .40, 1.18, -4, .49, .64, .50, .57), (16.5, 1.40, .30, 1.62, 6, .42, .67, .50, .58), (18.5, 4.12, .32, 1.24, -5, .50, .74, .50, .62)]),
 dict(clip='4203', cut=dict(dz=.9, rot=-10, so=.4, si=.10), stab=30, lock=.18, enter=-1, keys=[(20.5, 21.05, .42, 1.10, 0, .55, .50, .52, .50), (22.5, 21.95, .36, 1.48, 6, .60, .56, .52, .54, 1.4), (24.2, 23.0, .42, 1.14, -4, .5, .42, .5, .44)]),
 dict(clip='4218', cut=dict(dz=.2, rot=5, dy=-1.0, so=.2, si=.5), stab=30, keys=[(25.5, 11.22, .30, 1.38, -5, .58, .76, .50, .60)]),
 dict(clip='6675', cut=dict(dz=-1.4, rot=-14, so=.4, si=.4), stab=10, keys=[(28, 5.2, .8, 1.10, 0, .5, .5, .5, .5), (29, 11.3, .6, 1.34, 5, .20, .73, .38, .62)]),
 dict(clip='4194', cut=dict(dz=.92, rot=-8, so=.2, si=.1), stab=30, keys=[(30, .60, .5, 1.22, -7, .52, .80, .50, .60)]),
 dict(clip='6699', cut=dict(dz=-.92, rot=8, so=.1, si=.1), stab=30, g='night', keys=[(31, 2.0, .5, 1.17, 5, .33, .80, .42, .66), (32, 2.5, .5, 1.85, -6, .33, .80, .50, .60)]),
 dict(clip='6702', cut=dict(dz=-.8, rot=6, dx=-.7, so=.1, si=-13, D=1.8), stab=10, g='night', keys=[(33.5, 2.7, .8, 1.08, 0, .5, .5, .5, .5)]),
 dict(clip='6689', cut=dict(dz=.15, rot=-6, dx=-1.2, so=-.3, si=.5), stab=30, g='night', keys=[(35, 8.28, .40, 1.30, 5, .52, .74, .50, .60), (36.5, 11.75, .32, 1.55, -6, .56, .66, .50, .55)]),
 dict(clip='6705', cut=dict(dz=.9, rot=12, so=.4, si=.1), stab=30, g='night', lock=.18, enter=1, keys=[(38.5, 4.25, .45, 1.12, 3, .5, .56, .5, .54), (40, 5.75, .36, 1.44, -6, .5, .56, .5, .54, 1.4), (41.5, 6.70, .40, 1.10, 2, .5, .50, .5, .50)]),
 dict(clip='6704', cut=dict(dz=1.1, rot=10, so=.3, si=5.0, D=1.7), stab=10, g='night', text='name.png', keys=[(43, 30.4, .55, 1.08, 0, .5, .5, .5, .5)]),
]
