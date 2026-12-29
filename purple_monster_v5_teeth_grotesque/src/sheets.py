"""the comparison sheets:   python sheets.py
pictures: ../../purple_monster_v5_teeth/src/look_teeth.py HEAD.npz day|torch VIEW model/work/renders/{O,A,B,C,D}_{day,torch} 900 12, with GAME=1 (the colours and shine the Roblox file gets)
and VIEWS="face=(0,0,(-.013,-.45,2.09),.62)"; O is the corrected baseline, HEAD is cut out of a sculpt with purple_monster_v5_face/src/face/cut_head.py"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); sys.path.insert(0,REPO+'/purple_monster_v5_face/src'); sys.dont_write_bytecode=True
import pmf_sheets as P
P.R=os.path.join(HERE,'..','model','work','renders'); P.O=os.path.join(HERE,'..','renders'); T='PURPLE MONSTER V5, TEETH: '
N=dict(O='ORIGINAL',A='A: OVERGROWN',B='B: CROWDED',C='C: BROKEN',D='D: MALFORMED')
SUB=dict(A='The original teeth never stopped growing. Long ones bend and wander off in different directions, small ones are pushed in behind',B='Too many teeth for the jaw, in two rows. Blunt, chipped slabs turned and pressed over each other',C='Snapped, split and rotten. Splintered stumps, with a few long survivors',D='Teeth grown together, lying sideways or bent the wrong way')
if __name__=='__main__':
    al=lambda m,v:[(f'{k}_{m}_{v}',t) for k,t in N.items()]
    P.sheet('0_overview_night',T+'ORIGINAL AND FOUR VARIATIONS AT NIGHT','Forest, hand torch from about 5 m. Same camera and same torch in every column. Only the teeth and the gum right round them differ',[('CLOSE-UP',al('torch','close')),('FULL FACE',al('torch','face'))],680,2.0)
    P.sheet('0_overview_day',T+'ORIGINAL AND FOUR VARIATIONS IN DAYLIGHT','Same camera and same daylight in every column, to judge shape and colour',[('',al('day','close'))],680,1.9)
    V=[('close','close-up'),('face','full face'),('closeql','from its right'),('closeq','from its left')]
    for k in 'ABCD': P.sheet(f'{k}_{N[k][3:].lower()}','PURPLE MONSTER V5, TEETH, VARIATION '+N[k],SUB[k]+'. At night by hand torch, same camera and light in both rows',[('BEFORE: the original corrected teeth',[(f'O_torch_{v}',t) for v,t in V]),(f'VARIATION {k}',[(f'{k}_torch_{v}',t) for v,t in V])],760,2.0)
