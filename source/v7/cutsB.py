"""Video 6 "Narik Ikan", beat edit. 120 BPM, the bass drops on beat 15.5. Many short clips, a new one on almost every beat, all clean cuts; a slide only when a new part starts, a zoom only on the drop and on the last shot.
b = beat, clip / s = footage and second, v = speed between hits, k = extra speed on a hit, z = zoom, c = what to keep in the middle, h = how the shot takes the bass (zoom with strength p, sway, bounce, step, none), tr = transition into this shot.
Quick runs of half beats stay all day or all night, so the picture does not flicker"""
BPM, B0, SONG, DROP, END, REST = 120, .048, 'kane', 15.5, 52.2, [(42.7, 47.3)]
ACCENT = {15.5: 1.45, 47.5: 1.35}; PAIRCAM = {}
def C(b, clip, s, z=1.10, c=(.5, .55), g='day', **k): return {**dict(b=b, clip=clip, s=s, z=z, c=c, g=g, tr='cut', p=.35, v=.9, k=.5), **k}
def Q(*a, **k): return C(*a, g='night', **k)
SHOTS = [
 # the fight
 C(0, '6648', 4.45, 1.20, (.40, .62), v=.7, k=1.3, ev=.86, p=.5),
 C(3, '6653', 15.2, 1.10, (.45, .6)), C(4, '6667', 3.4, 1.12, (.42, .6)), Q(5, '6689', 3.7, 1.12, (.5, .66)), C(6, '4242', .3, 1.08),
 Q(7, '4222', 9.0, 1.05), C(8, '6671', 3.3, 1.15, (.45, .62)), C(9, '4217', .4, 1.06, (.45, .55)), Q(10, '4222', 11.4, 1.06, (.45, .6)), Q(11, '6692', 2.75, 1.12, (.55, .62)),
 C(12, '6673', .05, 1.12, (.5, .5)), C(12.5, '4199', .7, 1.08), C(13, '6670', .35, 1.10, (.6, .55)), C(13.5, '4217', 18.1, 1.10, (.45, .6)),
 C(14, '6648', 13.7, 1.14, (.58, .7), v=.7, k=1.),
 # the drop: the fish comes up
 C(15.5, '6648', 15.45, 1.05, (.5, .55), v=.85, k=3.0, p=.8, tr='zin'),
 C(18.5, '6648', 18.3, 1.40, (.68, .60), v=.5, k=1.2),
 # what they caught
 C(20, '4218', 3.2, 1.58, (.60, .70), v=.6, tr='pushL'), C(21, '4203', 35.6, 1.3, (.70, .46)), C(22, '4198', 12.0, 1.12, (.5, .45)),
 C(23, '4247', 19.3, 1.06, (.5, .6)), C(24, '4246', 18.5, 1.06, (.55, .6)), C(25, '4246', 23.4, 1.08, (.5, .5)), C(26, '4247', 29.0, 1.08, (.5, .5)),
 C(27, '6673', 1.15, 1.32, (.47, .58), v=.6, k=1.5),
 C(28.5, '6674', .6, 1.30, (.4, .66)), C(29, '6667', 18.0, 1.12, (.5, .6)), C(29.5, '4242', 5.6, 1.08), C(30, '6671', 4.5, 1.15, (.35, .62)), C(30.5, '6669', .5, 1.15, (.55, .66)),
 Q(31, '6689', 8.3, 1.15, (.5, .66)), Q(32, '6689', 10.6, 1.16, (.45, .6), v=.7, k=.9), Q(33.5, '4220', 10.5, 1.02, (.4, .42), p=.15),
 Q(34.5, '6705', 4.9, 1.08, (.52, .5), v=.6, k=1.2, h='step', steps=[(35.5, 1.45, .60, .42)]),
 # the little one
 Q(36.5, '4222', 13.0, 1.06, tr='pushL'), Q(37.5, '4222', 14.75, 1.03, (.45, .45), v=.6, p=.2), Q(39, '4222', 19.15, 1.22, (.32, .55), v=.40, k=1.1, p=.5), Q(41, '4222', 28.9, 1.06, (.55, .6), v=.6),
 Q(42.5, '4222', 30.7, 1.28, (.40, .47), v=.32, k=.9, gr=.02, p=.5),
 Q(47.5, '4222', 34.35, 1.02, (.645, .5), v=.36, k=1.0, gr=.004, p=.5, tr='zout'),
]
WORDS = [
 dict(id='tarik', keys=[(-.1, 540, 500, 1.)], out=3.9, still=1),
 dict(id='naik', keys=[(15.5, 540, 520, 1.12)], out=18.3),
 dict(id='giliran', keys=[(43.1, 540, 385, .84)], out=99),
 dict(id='name', keys=[(47.5, 545, 1500, .58)], out=99, d=-1),
]
BADGE = (47.4, 1500, 124, 146)
# real voices: "wow, ada ikan..." / "angkat, angkat, angkat!" right before the drop / "gede, gede, gede!" while the bass rests. REAL: clips whose own water sound is heard
VO = [(.25, '6648', 0, 3.6, -16, 170), (5.05, '4222', 5.0, 2.6, -13, 170), (21.35, '4222', 13.0, 2.4, -14, 170)]
REAL = ('4246', '4247', '6689')
