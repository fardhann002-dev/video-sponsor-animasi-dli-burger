"""Video 6 "Narik Ikan", beat edit. 120 BPM, bass drops on beat 15.5. b = beat, clip / s = footage and second, v = speed between hits, k = extra speed on a hit, z = zoom, c = what to keep in the middle, tr = cut into this shot"""
BPM, B0, SONG, DROP, END, REST = 120, .048, 'kane', 15.5, 52.2, [(42.7, 47.3)]
ACCENT = {15.5: 1.45, 47.5: 1.35}; PAIRCAM = {}
N = dict(g='night')
SHOTS = [
 dict(b=0, clip='6648', s=4.45, v=.62, k=1.6, z=1.22, c=(.40, .62), ev=.86),
 dict(b=4, clip='6653', s=15.2, v=.7, z=1.12, c=(.45, .6), tr='L'),
 dict(b=5.5, clip='6648', s=7.0, v=.6, z=1.35, c=(.70, .56), ev=.86, tr='zin'),
 dict(b=7.5, clip='6689', s=3.6, v=.6, z=1.15, c=(.5, .66), tr='R', **N),
 dict(b=9.5, clip='4222', s=11.4, v=.6, z=1.06, c=(.45, .6), tr='spin', **N),
 dict(b=11.5, clip='6673', s=0.05, v=.7, z=1.15, c=(.5, .5), tr='L'),
 dict(b=12.5, clip='6674', s=.5, v=.7, z=1.3, c=(.45, .66), tr='U'),
 dict(b=13.5, clip='6648', s=8.2, v=.8, z=1.4, c=(.72, .70), ev=.86, tr='zin'),
 dict(b=14.5, clip='6648', s=10.2, v=.9, z=1.45, c=(.40, .64), ev=.86, tr='D'),
 dict(b=15.5, clip='6648', s=15.35, v=.62, k=2.9, z=1.05, c=(.5, .55), tr='zin'),
 dict(b=19.5, clip='6648', s=18.3, v=.5, z=1.42, c=(.68, .60), tr='spin'),
 dict(b=21, clip='4218', s=3.2, v=.5, z=1.15, c=(.5, .7), tr='zout'),
 dict(b=22.5, clip='4203', s=35.6, v=.6, z=1.3, c=(.70, .46), tr='zin'),
 dict(b=23.5, clip='4198', s=9.9, v=.5, z=1.1, c=(.5, .5), tr='U'),
 dict(b=25, clip='4198', s=11.8, v=.4, z=1.45, c=(.55, .42), tr='zin'),
 dict(b=26, clip='4246', s=23.4, v=.8, z=1.15, c=(.5, .5), tr='zout'),
 dict(b=27.5, clip='4247', s=29.0, v=.8, z=1.15, c=(.5, .5), tr='spinb'),
 dict(b=29, clip='6673', s=1.15, v=.6, z=1.45, c=(.47, .58), tr='L'),
 dict(b=30.5, clip='6674', s=1.0, v=.6, z=1.4, c=(.4, .68), tr='zin'),
 dict(b=31.5, clip='6689', s=8.2, v=.8, z=1.2, c=(.5, .66), tr='D', **N),
 dict(b=33, clip='6689', s=10.6, v=.6, z=1.3, c=(.45, .6), tr='zin', **N),
 dict(b=34.5, clip='6705', s=4.9, v=.5, z=1.1, c=(.52, .5), tr='spin', **N),
 dict(b=35.5, clip='6705', s=6.3, v=.45, z=1.4, c=(.6, .40), tr='zin', **N),
 dict(b=37, clip='4222', s=15.1, v=.6, z=1.1, c=(.3, .55), tr='R', **N),
 dict(b=38.5, clip='4222', s=16.9, v=.9, z=1.08, c=(.6, .55), tr='L', **N),
 dict(b=39.5, clip='4222', s=19.3, v=.5, z=1.25, c=(.32, .55), tr='zin', **N),
 dict(b=42.5, clip='4222', s=30.7, v=.32, k=.9, z=1.28, gr=.02, p=.6, c=(.40, .47), tr='zout', **N),
 dict(b=47.5, clip='4222', s=34.35, v=.36, k=1.0, z=1.02, gr=.004, p=.7, c=(.645, .5), tr='zout', **N),
]
WORDS = [
 dict(id='tarik', keys=[(-.1, 540, 500, 1.)], out=3.72, still=1),
 dict(id='naik', keys=[(15.5, 540, 520, 1.12)], out=19.3),
 dict(id='giliran', keys=[(43.0, 540, 385, .84)], out=99),
 dict(id='name', keys=[(47.5, 545, 1500, .58)], out=99, d=-1),
]
BADGE = (47.4, 1500, 124, 146)
# real voices: "wow, ada ikan..." / "angkat, angkat, angkat!" right before the drop / "gede, gede, gede!" while the bass rests. QUIET: clips whose own sound is not used
VO = [(.25, '6648', 0, 3.6, -16, 170), (5.05, '4222', 5.0, 2.6, -13, 170), (21.35, '4222', 13.0, 2.4, -14, 170)]
QUIET = ('6692', '4222', '4203', '6648', '4218', '4198', '6673', '6705')
