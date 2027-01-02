"""Video 5 "Siang atau Malam", beat edit. 117 BPM, the bass drops on beat 8. Many short clips that keep switching between day and night, all clean cuts on the beat; the sun/moon line belongs to the places filmed from the same spot by day and by night; a zoom only on the drop and on the last shot.
Same numbers as cutsB.py; pair = such a place, flips = (beat, day | night | split | place of the line). Half beats stay on one side (day day, night night), so the picture does not flicker"""
BPM, B0, SONG, DROP, END, REST = 117.005, .349, 'amnesia', 7.9, 40.2, []
ACCENT = {8: 1.45, 32: 1.3}; PAIRCAM = dict(park=(1.19, 560, 1060), warung=(1.22, 510, 1090), pond=(1.17, 545, 990))
def C(b, clip, s, z=1.10, c=(.5, .55), g='day', **k): return {**dict(b=b, clip=clip, s=s, z=z, c=c, g=g, tr='cut', p=.35, v=.9, k=.5), **k}
def Q(*a, **k): return C(*a, g='night', **k)
def P(b, name, flips, **k): return {**dict(b=b, pair=name, flips=flips, z=1.02, v=.3, k=.6, p=.5, tr='cut'), **k}
SHOTS = [
 P(-1, 'park', [(-1, 'split'), (1.5, 'day'), (2.5, 'night')]),
 C(4, '4181', 3.2, 1.08, (.55, .6)), Q(5, '6690', .8, 1.08, (.55, .6)),
 C(6, '4194', .6, 1.06), C(6.5, '4217', .4, 1.06, (.45, .55)), Q(7, '6698', .4, 1.06), Q(7.5, '4155', .8, 1.06),
 P(8, 'warung', [(8, 'day'), (9.5, 'night')], tr='zin'),
 C(11, '6648', 4.6, 1.15, (.45, .62), ev=.86), Q(12, '6689', 4.0, 1.15, (.55, .7)), C(13, '6673', .95, 1.32, (.47, .58)), Q(14, '6689', 10.6, 1.15, (.45, .6)),
 C(15, '6671', 3.3, 1.15, (.45, .62)), C(15.5, '4242', .5, 1.08),
 P(16, 'pond', [(16, 'day'), (17.5, 'night')]),
 C(19, '4177', 7.0, 1.08, (.5, .5)), Q(20, '6687', 4.25, 1.06), C(21, '4247', 19.3, 1.06, (.5, .6)), C(21.5, '4246', 23.5, 1.08, (.5, .5)),
 Q(22, '6705', 4.9, 1.08, (.52, .5), v=.6, k=1.2, h='step', steps=[(23, 1.45, .60, .42)]),
 C(24, '6669', .5, 1.15, (.55, .66)), Q(25, '6692', 2.75, 1.12, (.55, .62)), C(26, '4203', 35.6, 1.3, (.70, .46)), C(26.5, '4199', .7, 1.08),
 Q(27, '4222', 9.0, 1.05), Q(27.5, '4222', 13.0, 1.06), C(28, '6667', 3.4, 1.12, (.42, .6)),
 Q(29, '4222', 19.15, 1.18, (.32, .55), v=.38, k=1.0, p=.5, tr='sweep'), C(30.5, '6665', 9.0, 1.06), Q(31, '6704', 25.6, 1.06),
 # last question: the line stays in the middle and leans once to each side
 P(32, 'pond', [(31.9, 'split'), (34, .64), (36, .36), (38, .5)], k=.25, f=dict(day=8, night=30), tr='zin', p=.45),
]
WORDS = [
 dict(id='tim', keys=[(-.7, 540, 372, 1.)], out=1.45, still=1),
 dict(id='siang', keys=[(-.7, 270, 560, .53), (1.45, 540, 560, 1.12), (2.45, -500, 560, 1.)], out=3.1, still=1),
 dict(id='malam', keys=[(-.7, 810, 560, .53), (1.45, 1700, 560, .9), (2.45, 540, 560, .98)], out=3.8, still=1, d=-1),
 dict(id='siang', keys=[(32, 275, 556, .47)], out=99, pop=.25),
 dict(id='malam', keys=[(32, 802, 556, .47)], out=99, pop=.25, d=-1),
 dict(id='tim', keys=[(33, 540, 372, .96)], out=99),
 dict(id='vote', keys=[(35, 540, 1560, 1.)], out=99, d=-1),
]
BADGE = (34, 222, 156, 540)
VO = []; REAL = ('4246', '4247', '6689', '6648')
