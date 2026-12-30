"""the comparison sheets.   bash pictures.sh LIST first, then: python sheets.py PICTURES [PART OF A NAME]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO + '/purple_monster_v5_face/src'); sys.dont_write_bytecode = True
import pmf_sheets as P
P.R = os.path.abspath(sys.argv[1]); P.O = HERE + '/renders'; os.makedirs(P.O, exist_ok=True); only = sys.argv[2] if len(sys.argv) > 2 else ''
BODY = dict(R3='CURRENT: R3', A1='BODY A: HEALED OVER', B1='BODY B: VEINED'); TEETH = dict(R3='CURRENT: R3', A1='TEETH 1: STRETCHED', A2='TEETH 2: FORKED', A3='TEETH 3: SPLINTERED')
NIGHT = 'Forest at night, hand torch from about 5 m. Same camera and torch in every picture, all brightened equally. '; DAY = 'Same camera and daylight in every picture, all brightened equally. '


def sheet(n, *a):
    if only in n: P.sheet(n, *a)


b = lambda m, v: [(f'{k}_{m}_{v}', t) for k, t in BODY.items()]; t = lambda m, v: [(f'm{k}_{m}_{v}', q) for k, q in TEETH.items()]
sheet('1_body_day', 'BODY: R3 AND TWO CLOSED HIDES IN DAYLIGHT', DAY + 'A and B are both shown with teeth 1. Head, pincers, proportions and stance are the same in all three', [('FRONT', b('day', 'front')), ('BACK', b('day', 'bfront'))], 900, 1.9)
sheet('2_body_sides', 'BODY: THREE-QUARTER AND SIDE', DAY, [('THREE-QUARTER', b('day', 'q34')), ('SIDE', b('day', 'side'))], 900, 1.9)
sheet('3_body_close', 'BODY: THE HIDE CLOSE UP', DAY, [('CHEST AND BELLY', b('day', 'chest')), ('BACK', b('day', 'bback')), ('THIGH AND KNEE', b('day', 'thigh')), ('ARM', b('day', 'arm'))], 760, 2.1)
sheet('4_body_night', 'BODY BY TORCHLIGHT', NIGHT + 'A and B are both shown with teeth 1', [('FRONT', b('torch', 'front')), ('THREE-QUARTER', b('torch', 'q34')), ('BACK', b('torch', 'bfront'))], 900, 2.7)
sheet('5_teeth_night', 'TEETH: R3 AND THREE NEW SETS, CLOSE UP BY TORCHLIGHT', NIGHT + 'Only the teeth and the gum right round them differ', [('FRONT', t('torch', 'close')), ('FROM ITS LEFT', t('torch', 'closeq')), ('FROM ITS RIGHT', t('torch', 'closeql'))], 760, 2.)
sheet('6_teeth_day', 'TEETH IN DAYLIGHT', DAY + 'To judge shape and colour', [('FRONT', t('day', 'close')), ('FROM ITS LEFT', t('day', 'closeq'))], 760, 1.9)
sheet('7_face_night', 'FULL FACE BY TORCHLIGHT', NIGHT + 'New teeth shown on body A', [('FULL FACE', t('torch', 'face')), ('HEAD AND SHOULDERS', t('torch', 'bust'))], 800, 2.)
sheet('8_together_night', 'EVERYTHING TOGETHER, SEEN FROM A DISTANCE', NIGHT + 'Any teeth can go with either body', [('', [('R3_torch_front', 'CURRENT: R3'), ('A1_torch_front', 'BODY A, TEETH 1'), ('A2_torch_front', 'BODY A, TEETH 2'), ('A3_torch_front', 'BODY A, TEETH 3')])], 900, 2.7)
