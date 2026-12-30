"""the comparison sheets.   bash ../purple_monster_v5_r4_study/pictures.sh LIST first (LIST: see build.sh), then: python sheets.py PICTURES [PART OF A NAME]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO + '/purple_monster_v5_face/src'); sys.dont_write_bytecode = True
import pmf_sheets as P
P.R = os.path.abspath(sys.argv[1]); P.O = HERE + '/renders'; os.makedirs(P.O, exist_ok=True); only = sys.argv[2] if len(sys.argv) > 2 else ''
SETS = [('n3', 'OUTER ROW ONLY'), ('m1', '1: SECOND ROW'), ('m2', '2: SHARK ROWS'), ('m3', '3: MOUTH WITHIN A MOUTH'), ('m4', '4: CROWDED')]
NIGHT = 'Forest at night, hand torch from about 5 m. Same camera and torch in every picture, all brightened equally. '; DAY = 'Same camera and daylight in every picture, all brightened equally. '; SAME = 'Outer row, body, head and mouth are the same in all of them'


def sheet(n, *a):
    if only in n: P.sheet(n, *a)


t = lambda m, v, s=SETS: [(f'{k}_{m}_{v}', q) for k, q in s]
sheet('1_close_front_night', 'LAYERS OF TEETH: CLOSE UP FROM THE FRONT, BY TORCHLIGHT', NIGHT + SAME, [('', t('torch', 'close', SETS[1:3])), ('', t('torch', 'close', SETS[3:]))], 1000, 2.)
sheet('2_close_sides_night', 'CLOSE UP FROM BOTH SIDES, BY TORCHLIGHT', NIGHT + SAME, [('FROM ITS LEFT', t('torch', 'closeq', SETS[1:])), ('FROM ITS RIGHT', t('torch', 'closeql', SETS[1:]))], 800, 2.)
sheet('3_full_face_night', 'FULL FACE BY TORCHLIGHT', NIGHT + SAME, [('FULL FACE', t('torch', 'face')), ('HEAD AND SHOULDERS', t('torch', 'bust'))], 800, 2.)
sheet('4_before_after_night', 'BESIDE THE OUTER ROW ON ITS OWN', NIGHT + SAME, [('FRONT', t('torch', 'close')), ('FROM ITS LEFT', t('torch', 'closeq')), ('FROM ITS RIGHT', t('torch', 'closeql'))], 760, 2.)
sheet('5_close_day', 'THE LAYERS IN DAYLIGHT', DAY + 'To judge shape, wear and depth', [('FRONT', t('day', 'close')), ('FROM ITS LEFT', t('day', 'closeq')), ('FROM ITS RIGHT', t('day', 'closeql'))], 760, 1.9)
sheet('6_distance_night', 'FROM A DISTANCE', NIGHT + SAME, [('', t('torch', 'front'))], 900, 2.7)
