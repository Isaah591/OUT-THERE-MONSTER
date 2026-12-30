"""the comparison sheets.   bash pictures.sh LIST first (LIST: see build.sh), then: python sheets.py PICTURES [PART OF A NAME]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO + '/purple_monster_v5_face/src'); sys.dont_write_bytecode = True
import pmf_sheets as P
P.R = os.path.abspath(sys.argv[1]); P.O = HERE + '/renders'; os.makedirs(P.O, exist_ok=True); only = sys.argv[2] if len(sys.argv) > 2 else ''
B, A = 'BEFORE: head and hands in the old, waxy surface', 'AFTER: one hide from head to feet'
DAY = 'Same camera and daylight in every picture, all brightened equally. '; NIGHT = 'Forest at night, hand torch from about 5 m. Same camera and torch in every picture, all brightened equally. '; SAME = 'Shape, claws, teeth and proportions unchanged'


def sheet(n, *a):
    if only in n: P.sheet(n, *a)


row = lambda k, m, views: [(f'{k}_{m}_{v}', t) for v, t in views]; pair = lambda m, views: [(B, row('b', m, views)), (A, row('a', m, views))]; two = lambda m, v: [('', [(f'b_{m}_{v}', B), (f'a_{m}_{v}', A)])]
ALL = [('bfront', 'front'), ('q34', 'three-quarter'), ('side', 'side'), ('back', 'back')]; HANDS = [('handR', 'its right hand'), ('handRo', 'its right hand, from outside'), ('handL', 'its left hand'), ('handLo', 'its left hand, from outside')]; HEAD = [('skull', 'front'), ('skullq', 'from its left'), ('skullr', 'from its right'), ('nape', 'neck and back of the head')]
sheet('1_full_body_day', 'THE WHOLE CREATURE IN DAYLIGHT', DAY + SAME, pair('day', ALL), 1100, 2.5)
sheet('2_full_body_night', 'THE WHOLE CREATURE BY TORCHLIGHT', NIGHT + SAME, two('torch', 'bfront'), 1300, 2.3)
sheet('3_head_day', 'THE HEAD IN DAYLIGHT', DAY + SAME, pair('day', HEAD), 760, 2.4)
sheet('4_hands_day', 'BOTH HANDS IN DAYLIGHT', DAY + SAME, pair('day', HANDS), 760, 2.4)
sheet('5_head_night', 'THE HEAD BY TORCHLIGHT', NIGHT + SAME, two('torch', 'skull'), 1100, 2.0)
sheet('6_hands_night', 'BOTH HANDS BY TORCHLIGHT', NIGHT, pair('torch', [('handR', 'its right hand'), ('handL', 'its left hand')]), 800, 2.2)
sheet('7_teeth_a_or_b', 'THE NEW HIDE WITH EACH LENGTH OF TEETH', NIGHT + 'Same hide; single creases fall a little differently', [('', [('t_torch_face', 'A: LONG'), ('a_torch_face', 'B: OVERGROWN (used in all other pictures)')])], 1000, 2.0)
