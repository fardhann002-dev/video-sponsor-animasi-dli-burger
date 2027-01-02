"""Video 5 "Siang atau Malam", beat edit. 117 BPM, the bass drops on beat 8. One rule: day to night (and back) is always the same sun/moon line, going to another place is always a clean cut; a zoom only on the drop and on the last shot.
Same numbers as cutsB.py; pair = a place filmed from the same spot by day and by night, flips = (beat, day | night | split | place of the line)"""
BPM, B0, SONG, DROP, END, REST = 117.005, .349, 'amnesia', 7.9, 40.2, []
ACCENT = {8: 1.45, 32: 1.3}; PAIRCAM = dict(park=(1.19, 560, 1060), warung=(1.22, 510, 1090), pond=(1.17, 545, 990))
N, C, L = dict(g='night'), dict(tr='cut', h='none', v=.9, k=.4), dict(tr='sweep', h='none', v=.9, k=.4)
SHOTS = [
 dict(b=-1, pair='park', flips=[(-1, 'split'), (1.5, 'day'), (2.5, 'night')], z=1.02, v=.3, k=.5, p=.5),
 dict(b=4, clip='4193', s=5.6, z=1.06, c=(.5, .55), **C),
 dict(b=6, clip='6687', s=4.25, z=1.06, c=(.5, .55), **L, **N),
 dict(b=8, pair='warung', flips=[(8, 'day'), (10, 'night')], z=1.02, v=.3, k=.6, p=.55, tr='zout'),
 dict(b=12, clip='6673', s=.95, v=.6, k=1.3, z=1.32, c=(.47, .58), p=.3, tr='cut'),
 dict(b=14, clip='6689', s=10.3, v=.7, k=.9, z=1.15, c=(.45, .6), p=.3, tr='sweep', **N),
 dict(b=16, pair='pond', flips=[(16, 'day'), (18, 'night')], z=1.02, v=.3, k=.6, p=.5, tr='cut'),
 dict(b=20, clip='4177', s=6.6, v=.9, k=.4, z=1.08, c=(.5, .5), p=.3, tr='cut'),
 dict(b=22, clip='6705', s=4.9, v=.6, k=1.0, z=1.10, c=(.53, .48), p=.45, tr='sweep', **N),
 dict(b=25, clip='4242', s=.3, v=.8, k=.4, z=1.08, c=(.5, .55), p=.3, tr='sweep'),
 dict(b=28, clip='4222', s=19.15, v=.36, k=1.0, z=1.18, c=(.32, .55), p=.5, tr='sweep', **N),
 # last question: the line stays in the middle and leans once to each side
 dict(b=32, pair='pond', flips=[(31.9, 'split'), (34, .64), (36, .36), (38, .5)], z=1.02, v=.3, k=.25, f=dict(day=8, night=30), tr='zout', p=.45),
]
WORDS = [
 dict(id='tim', keys=[(-.7, 540, 372, 1.)], out=1.45, still=1),
 dict(id='siang', keys=[(-.7, 270, 560, .53), (1.45, 540, 560, 1.12), (2.45, -500, 560, 1.)], out=3.1, still=1),
 dict(id='malam', keys=[(-.7, 810, 560, .53), (1.45, 1700, 560, .9), (2.45, 540, 560, .98)], out=3.8, still=1, d=-1),
 dict(id='siang', keys=[(32, 275, 556, .47)], out=99),
 dict(id='malam', keys=[(32, 802, 556, .47)], out=99, d=-1),
 dict(id='tim', keys=[(33, 540, 372, .96)], out=99),
 dict(id='vote', keys=[(35, 540, 1560, 1.)], out=99, d=-1),
]
BADGE = (34, 222, 156, 540)
VO = []; REAL = ('4246', '4247', '6689', '6648')
