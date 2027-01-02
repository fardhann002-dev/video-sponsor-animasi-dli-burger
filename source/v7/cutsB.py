"""Video 6 "Narik Ikan", beat edit. 120 BPM, the bass drops on beat 15.5. Three kinds of cuts only: clean cuts on the beat, one slide (always to the left) when a new part of the story starts, and a zoom on the drop and on the last shot.
b = beat, clip / s = footage and second, v = speed between hits, k = extra speed on a hit, z = zoom, c = what to keep in the middle, h = how the shot takes the bass (zoom with strength p, sway, bounce, step, none), tr = transition into this shot"""
BPM, B0, SONG, DROP, END, REST = 120, .048, 'kane', 15.5, 52.2, [(42.7, 47.3)]
ACCENT = {15.5: 1.45, 47.5: 1.35}; PAIRCAM = {}
N, C, L = dict(g='night'), dict(tr='cut', h='none', v=.9, k=.4), dict(tr='pushL', h='none', v=.9, k=.4)      # C = clean cut, L = slide; the clip just plays
SHOTS = [
 # the fight
 dict(b=0, clip='6648', s=4.45, v=.6, k=1.2, z=1.20, c=(.40, .62), ev=.86, p=.5),
 dict(b=4, clip='6653', s=15.1, z=1.10, c=(.45, .6), **C),
 dict(b=6, clip='6667', s=3.4, z=1.12, c=(.42, .6), **C),
 dict(b=8, clip='6689', s=3.7, z=1.12, c=(.5, .66), **L, **N),
 dict(b=10.5, clip='4222', s=11.4, v=.7, k=.4, z=1.06, c=(.45, .6), h='none', tr='cut', **N),
 dict(b=13, clip='6648', s=13.1, v=.8, k=.6, z=1.14, c=(.58, .7), h='none', tr='cut'),
 # the drop: the fish comes up
 dict(b=15.5, clip='6648', s=15.35, v=.62, k=2.9, z=1.05, c=(.5, .55), p=.8, tr='zin'),
 dict(b=19.5, clip='6648', s=18.3, v=.5, k=1.2, z=1.40, c=(.68, .60), p=.3, tr='cut'),
 # what they caught
 dict(b=22, clip='4218', s=3.2, v=.5, k=.6, z=1.58, c=(.60, .70), p=.3, tr='pushL'),
 dict(b=24, clip='4203', s=35.5, v=.7, k=.6, z=1.3, c=(.70, .46), p=.3, tr='cut'),
 dict(b=26, clip='4198', s=11.6, v=.7, k=.4, z=1.12, c=(.5, .45), p=.3, tr='cut'),
 dict(b=28, clip='6673', s=1.0, v=.6, k=1.4, z=1.32, c=(.47, .58), p=.5, tr='pushL'),
 dict(b=31, clip='6674', s=.5, v=.9, k=.4, z=1.30, c=(.4, .66), p=.3, tr='cut'),
 dict(b=33, clip='6689', s=10.3, v=.7, k=.7, z=1.16, c=(.45, .6), p=.3, tr='cut', **N),
 dict(b=35, clip='6705', s=4.9, v=.6, k=1.0, z=1.12, c=(.54, .48), p=.5, tr='cut', **N),
 # the little one
 dict(b=39, clip='4222', s=19.15, v=.40, k=1.1, z=1.22, c=(.32, .55), p=.5, tr='pushL', **N),
 dict(b=42.5, clip='4222', s=30.7, v=.32, k=.9, z=1.28, gr=.02, p=.5, c=(.40, .47), tr='cut', **N),
 dict(b=47.5, clip='4222', s=34.35, v=.36, k=1.0, z=1.02, gr=.004, p=.5, c=(.645, .5), tr='zout', **N),
]
WORDS = [
 dict(id='tarik', keys=[(-.1, 540, 500, 1.)], out=3.7, still=1),
 dict(id='naik', keys=[(15.5, 540, 520, 1.12)], out=19.3),
 dict(id='giliran', keys=[(43.1, 540, 385, .84)], out=99),
 dict(id='name', keys=[(47.5, 545, 1500, .58)], out=99, d=-1),
]
BADGE = (47.4, 1500, 124, 146)
# real voices: "wow, ada ikan..." / "angkat, angkat, angkat!" right before the drop / "gede, gede, gede!" while the bass rests. REAL: clips whose own water sound is heard
VO = [(.25, '6648', 0, 3.6, -16, 170), (5.05, '4222', 5.0, 2.6, -13, 170), (21.35, '4222', 13.0, 2.4, -14, 170)]
REAL = ('4246', '4247', '6689')
