"""the comparison sheets.   bash ../purple_monster_v5_r4_study/pictures.sh LIST first (LIST: see build.sh), then: python sheets.py PICTURES [PART OF A NAME]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO + '/purple_monster_v5_face/src'); sys.dont_write_bytecode = True
import pmf_sheets as P
P.R = os.path.abspath(sys.argv[1]); P.O = HERE + '/renders'; os.makedirs(P.O, exist_ok=True); only = sys.argv[2] if len(sys.argv) > 2 else ''
SETS = [('n3', 'CURRENT OUTER ROW'), ('l1', 'A: LONG'), ('l2', 'B: OVERGROWN')]
NIGHT = 'Forest at night, hand torch from about 5 m. Same camera and torch in every picture, all brightened equally. '; DAY = 'Same camera and daylight in every picture, all brightened equally. '; SAME = 'The same 16 teeth in one row; body, head and mouth unchanged'


def sheet(n, *a):
    if only in n: P.sheet(n, *a)


t = lambda m, v, s=SETS: [(f'{k}_{m}_{v}', q) for k, q in s]
sheet('1_full_face_night', 'FULL FACE BY TORCHLIGHT', NIGHT + SAME, [('', t('torch', 'face'))], 1000, 2.)
sheet('2_close_front_night', 'CLOSE UP FROM THE FRONT, BY TORCHLIGHT', NIGHT + SAME, [('', t('torch', 'close'))], 1000, 2.)
sheet('3_close_sides_night', 'CLOSE UP FROM BOTH SIDES, BY TORCHLIGHT', NIGHT + SAME, [('FROM ITS LEFT', t('torch', 'closeq')), ('FROM ITS RIGHT', t('torch', 'closeql'))], 900, 2.)
sheet('4_shoulders_night', 'HEAD AND SHOULDERS BY TORCHLIGHT', NIGHT + SAME, [('', t('torch', 'bust'))], 900, 2.)
sheet('5_distance_night', 'FROM A DISTANCE', NIGHT + SAME, [('', t('torch', 'front'))], 1000, 2.7)
sheet('6_close_day', 'THE TEETH IN DAYLIGHT', DAY + 'To judge shape and wear', [('FRONT', t('day', 'close')), ('FROM ITS LEFT', t('day', 'closeq')), ('FROM ITS RIGHT', t('day', 'closeql'))], 800, 1.9)
