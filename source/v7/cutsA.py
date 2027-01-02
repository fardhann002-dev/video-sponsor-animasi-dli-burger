"""Video 5 "Siang atau Malam", beat edit. 117 BPM, the bass drops on beat 8. Same numbers as cutsB.py; pair = a place filmed from the same spot by day and by night, flips = when the sun/moon line whips across"""
BPM, B0, SONG, DROP, END, REST = 117.005, .349, 'amnesia', 7.9, 40.2, []
ACCENT = {8: 1.45, 32: 1.3}; PAIRCAM = dict(park=(1.19, 560, 1060), warung=(1.22, 510, 1090), pond=(1.17, 545, 990))
N = dict(g='night')
SHOTS = [
 dict(b=-1, pair='park', flips=[(-1, 'split'), (2, 'day'), (3, 'night')], z=1.02, v=.3, k=.5),
 dict(b=4, clip='6666', s=.2, v=.7, z=1.3, c=(.45, .52), tr='L'),
 dict(b=5, clip='6690', s=1.4, v=.7, z=1.25, c=(.5, .55), tr='zin', **N),
 dict(b=6, clip='6648', s=4.6, v=.8, z=1.3, c=(.45, .62), ev=.86, tr='R'),
 dict(b=7, clip='6689', s=4.0, v=.9, z=1.3, c=(.6, .7), tr='zin', **N),
 dict(b=8, pair='warung', flips=[(8, 'day'), (9, 'night'), (9.5, 'day'), (10.5, 'night'), (11, 'day')], z=1.02, v=.3, k=.6, tr='zout'),
 dict(b=12, clip='6673', s=.95, v=.5, z=1.35, c=(.47, .58), tr='spin'),
 dict(b=14, clip='6689', s=10.3, v=.6, z=1.3, c=(.45, .6), tr='L', **N),
 dict(b=16, pair='pond', flips=[(16, 'day'), (17, 'night'), (17.5, 'day'), (18.5, 'night'), (19, 'day')], z=1.02, v=.3, k=.6, tr='zout'),
 dict(b=20, clip='4247', s=19.0, v=.6, z=1.1, c=(.5, .6), tr='R'),
 dict(b=21.5, clip='6705', s=4.9, v=.5, z=1.15, c=(.52, .48), tr='zin', **N),
 dict(b=24, clip='4246', s=23.6, v=.8, z=1.15, c=(.5, .5), tr='spinb'),
 dict(b=26, clip='4222', s=19.3, v=.5, z=1.2, c=(.32, .55), tr='L', **N),
 dict(b=28, clip='6648', s=18.3, v=.5, z=1.4, c=(.68, .60), tr='zin'),
 dict(b=29.5, clip='6689', s=8.3, v=.8, z=1.3, c=(.55, .68), tr='R', **N),
 dict(b=30.5, clip='4198', s=11.5, v=.5, z=1.15, c=(.5, .45), tr='U'),
 dict(b=32, pair='pond', flips=[(31.9, 'night'), (32, 'split')], z=1.02, v=.3, k=.25, f=dict(day=8, night=30), tr='zout', p=.8),
]
WORDS = [
 dict(id='tim', keys=[(-.7, 540, 372, 1.)], out=1.95, still=1),
 dict(id='siang', keys=[(-.7, 270, 560, .53), (1.95, 540, 560, 1.12), (2.95, -500, 560, 1.)], out=3.6, still=1),
 dict(id='malam', keys=[(-.7, 810, 560, .53), (1.95, 1700, 560, .9), (2.95, 540, 560, .98)], out=3.9, still=1, d=-1),
 dict(id='siang', keys=[(32, 270, 560, .53)], out=99),
 dict(id='malam', keys=[(32, 810, 560, .53)], out=99, d=-1),
 dict(id='tim', keys=[(33, 540, 372, .96)], out=99),
 dict(id='vote', keys=[(35, 540, 1560, 1.)], out=99, d=-1),
]
BADGE = (34, 222, 156, 540)
VO = []; QUIET = ('6692', '4222', '4203', '4218', '4198', '6673', '6705')
