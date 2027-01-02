"""Video 6 "Narik Ikan", beat edit. 120 BPM, the bass drops on beat 15.5. Most cuts are clean and sit on the beat; every big moment gets its own transition and no two neighbours are alike.
b = beat, clip / s = footage and second, v = speed between hits, k = extra speed on a hit, z = zoom, c = what to keep in the middle, h = how the shot takes the bass (zoom, sway, bounce, step, none), tr = transition into this shot"""
BPM, B0, SONG, DROP, END, REST = 120, .048, 'kane', 15.5, 52.2, [(42.7, 47.3)]
ACCENT = {15.5: 1.45, 47.5: 1.35}; PAIRCAM = {}
N, C = dict(g='night'), dict(tr='cut', h='none', v=.95, k=.5)         # C = clean cut, the clip just plays
SHOTS = [
 dict(b=0, clip='6648', s=4.45, v=.7, k=1.4, z=1.20, c=(.40, .62), ev=.86, p=.7),
 dict(b=3, clip='6653', s=15.2, v=.8, z=1.10, c=(.45, .6), h='none', tr='pushL'),
 dict(b=5, clip='6667', s=3.4, z=1.12, c=(.42, .6), **C),
 dict(b=7, clip='6689', s=3.7, v=.8, z=1.12, c=(.5, .66), h='none', tr='strips', **N),
 dict(b=9, clip='4242', s=.3, z=1.08, c=(.5, .55), **C),
 dict(b=10.5, clip='4222', s=11.4, v=.8, z=1.06, c=(.45, .6), h='none', tr='pushU', **N),
 # quick run up to the drop
 dict(b=12, clip='6673', s=.05, z=1.12, c=(.5, .5), **C),
 dict(b=12.5, clip='6688', s=4.3, z=1.65, c=(.2, .60), **C, **N),
 dict(b=13, clip='6670', s=.35, z=1.10, c=(.6, .55), **C),
 dict(b=13.5, clip='4199', s=.7, z=1.10, c=(.5, .5), **C),
 dict(b=14, clip='6648', s=13.7, v=.7, k=1., z=1.14, c=(.58, .7), h='none', tr='cut'),
 dict(b=15.5, clip='6648', s=15.35, v=.62, k=2.9, z=1.05, c=(.5, .55), tr='peekL'),
 dict(b=19.5, clip='6648', s=18.3, v=.5, k=1.4, z=1.42, c=(.68, .60), h='sway', tr='cut'),
 dict(b=21, clip='4218', s=3.2, v=.6, k=1.2, z=1.58, c=(.60, .70), h='none', tr='pushD'),
 dict(b=22.5, clip='4203', s=35.6, z=1.3, c=(.70, .46), **C),
 dict(b=23, clip='4198', s=10.0, z=1.10, c=(.5, .5), **C),
 dict(b=23.5, clip='4198', s=12.0, z=1.50, c=(.55, .40), **C),
 dict(b=24, clip='4247', s=19.3, z=1.06, c=(.5, .6), **C),
 dict(b=24.5, clip='4246', s=18.5, z=1.06, c=(.55, .6), **C),
 dict(b=25, clip='4246', s=23.4, v=.9, k=1.2, z=1.08, c=(.5, .5), h='none', tr='iris', at=(.40, .66)),
 dict(b=27, clip='4247', s=29.0, z=1.08, c=(.5, .5), **C),
 dict(b=28, clip='6673', s=1.15, v=.6, k=1.5, z=1.32, c=(.47, .58), h='bounce', tr='flip'),
 dict(b=30.5, clip='6674', s=.6, z=1.30, c=(.4, .66), **C),
 dict(b=31, clip='6653', s=16.6, z=1.15, c=(.5, .6), **C),
 dict(b=31.5, clip='6667', s=18.0, z=1.12, c=(.5, .6), **C),
 dict(b=32, clip='4242', s=5.6, z=1.08, c=(.5, .55), **C),
 dict(b=32.5, clip='6689', s=8.3, z=1.15, c=(.5, .66), **C, **N),
 dict(b=33, clip='6689', s=10.6, v=.6, k=1.4, z=1.16, c=(.45, .6), h='sway', p=.8, tr='vstrips', **N),
 dict(b=34.5, clip='6705', s=4.9, v=.6, k=1.2, z=1.08, c=(.52, .5), h='step', steps=[(35.5, 1.42, .60, .40), (36.5, 1.75, .60, .56)], tr='pushR', **N),
 dict(b=37, tr='cut', subs=[dict(b=37, clip='6673', s=1.5, v=.5, k=1., z=1.25, c=(.48, .56), h='none'), dict(b=38, clip='4222', s=15.1, v=.5, k=1., z=1.06, c=(.30, .44), h='none', g='night'), dict(b=38.5, clip='6648', s=18.9, v=.4, k=1., z=1.25, c=(.62, .60), h='none')]),
 dict(b=39.5, clip='4222', s=19.3, v=.5, z=1.22, c=(.32, .55), p=.8, tr='zin', **N),
 dict(b=42.5, clip='4222', s=30.7, v=.32, k=.9, z=1.28, gr=.02, p=.6, c=(.40, .47), tr='blink', **N),
 dict(b=47.5, clip='4222', s=34.35, v=.36, k=1.0, z=1.02, gr=.004, p=.7, c=(.645, .5), tr='zout', **N),
]
WORDS = [
 dict(id='tarik', keys=[(-.1, 540, 500, 1.)], out=2.8, still=1),
 dict(id='naik', keys=[(15.5, 540, 520, 1.12)], out=19.3),
 dict(id='giliran', keys=[(43.1, 540, 385, .84)], out=99),
 dict(id='name', keys=[(47.5, 545, 1500, .58)], out=99, d=-1),
]
BADGE = (47.4, 1500, 124, 146)
# real voices: "wow, ada ikan..." / "angkat, angkat, angkat!" right before the drop / "gede, gede, gede!" while the bass rests. REAL: clips whose own water sound is heard
VO = [(.25, '6648', 0, 3.6, -16, 170), (5.05, '4222', 5.0, 2.6, -13, 170), (21.35, '4222', 13.0, 2.4, -14, 170)]
REAL = ('4246', '4247', '6689')
