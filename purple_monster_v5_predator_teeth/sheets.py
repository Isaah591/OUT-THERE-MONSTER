"""the comparison sheets.   bash ../purple_monster_v5_r4_study/pictures.sh LIST first (LIST: see build.sh), then: python sheets.py PICTURES [PART OF A NAME]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO + '/purple_monster_v5_face/src'); sys.dont_write_bytecode = True
import pmf_sheets as P
P.R = os.path.abspath(sys.argv[1]); P.O = HERE + '/renders'; os.makedirs(P.O, exist_ok=True); only = sys.argv[2] if len(sys.argv) > 2 else ''
SETS = [('n0', 'CURRENT TEETH (R3)'), ('n1', '1: OLD BIG CAT'), ('n2', '2: BONE CRUSHER'), ('n3', '3: STARVED WOLF'), ('n4', '4: OLD SURVIVOR')]
NIGHT = 'Forest at night, hand torch from about 5 m. Same camera and torch in every picture, all brightened equally. '; DAY = 'Same camera and daylight in every picture, all brightened equally. '; SAME = 'Body, head and mouth are the same in all of them'


def sheet(n, *a):
    if only in n: P.sheet(n, *a)


t = lambda m, v, s=SETS: [(f'{k}_{m}_{v}', q) for k, q in s]
sheet('1_close_front_night', 'PREDATOR TEETH: CLOSE UP FROM THE FRONT, BY TORCHLIGHT', NIGHT + SAME, [('', t('torch', 'close', SETS[1:3])), ('', t('torch', 'close', SETS[3:]))], 1000, 2.)
sheet('2_close_sides_night', 'CLOSE UP FROM BOTH SIDES, BY TORCHLIGHT', NIGHT + SAME, [('FROM ITS LEFT', t('torch', 'closeq', SETS[1:])), ('FROM ITS RIGHT', t('torch', 'closeql', SETS[1:]))], 800, 2.)
sheet('3_full_face_night', 'FULL FACE BY TORCHLIGHT', NIGHT + SAME, [('FULL FACE', t('torch', 'face')), ('HEAD AND SHOULDERS', t('torch', 'bust'))], 800, 2.)
sheet('4_close_day', 'THE TEETH IN DAYLIGHT', DAY + 'To judge shape, wear and colour', [('FRONT', t('day', 'close', SETS[1:])), ('FROM ITS LEFT', t('day', 'closeq', SETS[1:])), ('FROM ITS RIGHT', t('day', 'closeql', SETS[1:]))], 800, 1.9)
sheet('5_with_current_night', 'BESIDE THE CURRENT TEETH', NIGHT + SAME, [('FRONT', t('torch', 'close')), ('FROM ITS LEFT', t('torch', 'closeq')), ('FROM ITS RIGHT', t('torch', 'closeql'))], 760, 2.)
sheet('6_distance_night', 'FROM A DISTANCE', NIGHT + SAME, [('', t('torch', 'front'))], 900, 2.7)
