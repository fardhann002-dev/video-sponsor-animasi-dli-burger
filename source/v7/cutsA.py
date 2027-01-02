"""Video 5 "Siang atau Malam", beat edit. 117 BPM, the bass drops on beat 8. Same numbers as cutsB.py; pair = a place filmed from the same spot by day and by night, flips = (beat, day | night | split | place of the line, shape of the change)"""
BPM, B0, SONG, DROP, END, REST = 117.005, .349, 'amnesia', 7.9, 40.2, []
ACCENT = {8: 1.45, 32: 1.3}; PAIRCAM = dict(park=(1.19, 560, 1060), warung=(1.22, 510, 1090), pond=(1.17, 545, 990))
N, C = dict(g='night'), dict(tr='cut', h='none', v=.95, k=.5)
SHOTS = [
 dict(b=-1, pair='park', flips=[(-1, 'split'), (1.5, 'day'), (2.5, 'night')], z=1.02, v=.3, k=.5),
 dict(b=3.5, clip='4193', s=6.0, v=.95, k=.5, z=1.06, c=(.5, .55), h='none', tr='pushL'),
 dict(b=4.5, clip='6687', s=4.25, z=1.06, c=(.5, .55), **C, **N),
 # day, night, day, night: faster and faster
 dict(b=5.5, clip='6676', s=39.0, z=1.06, c=(.5, .5), **C),
 dict(b=6, clip='6704', s=25.6, z=1.06, c=(.5, .5), **C, **N),
 dict(b=6.5, clip='4194', s=.6, z=1.06, c=(.5, .5), **C),
 dict(b=7, clip='6698', s=.4, z=1.06, c=(.5, .5), **C, **N),
 dict(b=7.33, clip='6648', s=4.6, z=1.15, c=(.45, .62), ev=.86, **C),
 dict(b=7.67, clip='6689', s=4.2, z=1.15, c=(.55, .7), **C, **N),
 dict(b=8, pair='warung', flips=[(8, 'day'), (9, 'night', 'down'), (9.5, 'day', 'iris'), (10.5, 'night', 'diag'), (11, 'day', 'blinds')], at=(.42, .36), z=1.02, v=.3, k=.6, p=.55, tr='zout'),
 dict(b=12, clip='6673', s=.95, v=.6, k=1.5, z=1.32, c=(.47, .58), h='sway', tr='cut'),
 dict(b=14, clip='6689', s=10.3, v=.7, k=1.2, z=1.15, c=(.45, .6), h='none', tr='pushU', **N),
 dict(b=15, clip='4247', s=19.3, z=1.06, c=(.5, .6), **C),
 dict(b=15.5, clip='6692', s=21.6, z=1.12, c=(.55, .66), **C, **N),
 dict(b=16, pair='pond', flips=[(16, 'day'), (17, 'night', 'line'), (17.5, 'day', 'up'), (18.5, 'night', 'iris'), (19, 'day', 'diag')], at=(.5, .5), z=1.02, v=.3, k=.6, p=.5, tr='strips'),
 dict(b=20, clip='4177', s=7.0, z=1.08, c=(.5, .5), **C),
 dict(b=21.5, clip='6705', s=4.9, v=.6, k=1.2, z=1.08, c=(.52, .5), h='step', steps=[(22.5, 1.42, .60, .40)], tr='flip', **N),
 dict(b=24, tr='cut', subs=[dict(b=24, clip='4242', s=.4, v=.9, k=.4, z=1.10, c=(.5, .52), h='none'), dict(b=25, clip='6688', s=4.0, v=.6, k=.3, z=1.65, c=(.2, .66), h='none', g='night')]),
 dict(b=27, clip='4222', s=19.3, v=.5, z=1.18, c=(.32, .55), p=.8, tr='iris', at=(.42, .45), **N),
 dict(b=29, clip='6648', s=18.3, v=.5, k=1.4, z=1.38, c=(.68, .60), h='bounce', tr='pushR'),
 dict(b=30, clip='4223', s=3.0, z=1.06, c=(.5, .5), **C, **N),
 dict(b=30.5, clip='4203', s=35.6, z=1.3, c=(.70, .46), **C),
 dict(b=31, clip='6689', s=8.4, z=1.15, c=(.5, .66), **C, **N),
 dict(b=31.5, clip='4246', s=23.6, z=1.08, c=(.5, .5), **C),
 # tug of war: the bass throws the line from side to side
 dict(b=32, pair='pond', flips=[(31.9, 'night'), (32, 'split'), (33, .70), (33.5, .30), (34.5, .66), (35, .5), (36, .30), (37, .70), (37.5, .34), (38.5, .5)], z=1.02, v=.3, k=.25, f=dict(day=8, night=30), tr='vstrips', p=.5),
]
WORDS = [
 dict(id='tim', keys=[(-.7, 540, 372, 1.)], out=1.45, still=1),
 dict(id='siang', keys=[(-.7, 270, 560, .53), (1.45, 540, 560, 1.12), (2.45, -500, 560, 1.)], out=3.1, still=1),
 dict(id='malam', keys=[(-.7, 810, 560, .53), (1.45, 1700, 560, .9), (2.45, 540, 560, .98)], out=3.36, still=1, d=-1),
 dict(id='siang', keys=[(32, 275, 556, .47)], out=99),
 dict(id='malam', keys=[(32, 802, 556, .47)], out=99, d=-1),
 dict(id='tim', keys=[(33, 540, 372, .96)], out=99),
 dict(id='vote', keys=[(35, 540, 1560, 1.)], out=99, d=-1),
]
BADGE = (34, 222, 156, 540)
VO = []; REAL = ('4246', '4247', '6689', '6648')
