"""the comparison sheets.   bash pictures.sh LIST first (pictures in work/renders), then: python sheets.py [PART OF A NAME]"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE); sys.path.insert(0,REPO+'/purple_monster_v5_face/src'); sys.dont_write_bytecode=True
import pmf_sheets as P
P.R=HERE+'/work/renders'; P.O=HERE+'/renders'; os.makedirs(P.O,exist_ok=True); only=sys.argv[1] if len(sys.argv)>1 else ''
HIDE=dict(O='CURRENT',taut='HIDE 1: DRAWN TIGHT',old='HIDE 2: OLD AND CREASED',scarred='HIDE 3: SCARRED'); MOUTH=dict(O='CURRENT',HUMAN='BORROWED TEETH',QUILLS='BRISTLES',RIDGE='BROKEN RIDGE',THROAT='LINED THROAT')
T='PURPLE MONSTER V5, '; NIGHT='Forest at night, hand torch from about 5 m. Same camera and same torch in every picture, all brightened equally to show the forms. '; DAY='Same camera and same daylight in every picture, all brightened equally. '
def sheet(n,*a,**k):
    if only in n: P.sheet(n,*a,**k)
hs=lambda m,v:[(f'{k}_{m}_{v}',t) for k,t in HIDE.items()]; ms=lambda m,v:[(f'm{k}_{m}_{v}',t) for k,t in MOUTH.items()]
sheet('hide_1_form',T+'BODY SURFACE: THE FORM IN PLAIN CLAY','No colour, so only the shape of the surface shows. Same camera and light. Head, pincers, proportions and stance are the current ones',[('FRONT',hs('clay','front')),('BACK',hs('clay','bfront'))],900,1.)
sheet('hide_2_day',T+'BODY SURFACE: IN DAYLIGHT',DAY+'The head and the pincers are the approved ones in all four',[('FRONT',hs('day','front')),('THREE-QUARTER',hs('day','q34')),('BACK',hs('day','bfront'))],900,1.9)
sheet('hide_3_close',T+'BODY SURFACE: CLOSE UP',DAY,[('CHEST AND BELLY',hs('day','chest')),('BACK',hs('day','bback')),('THIGH AND KNEE',hs('day','thigh')),('ARM',hs('day','arm'))],760,1.9)
sheet('mouth_1_night',T+'MOUTH: FOUR NEW IDEAS, CLOSE UP AT NIGHT',NIGHT+'Only the teeth and the gum round them differ',[('FRONT',ms('torch','close')),('FROM ITS LEFT',ms('torch','closeq')),('FROM ITS RIGHT',ms('torch','closeql'))],680,2.)
sheet('mouth_2_day',T+'MOUTH: FOUR NEW IDEAS IN DAYLIGHT',DAY+'To judge shape and colour',[('FRONT',ms('day','close')),('FROM ITS LEFT',ms('day','closeq'))],680,1.9)
sheet('night_1_body',T+'FULL BODY AT NIGHT: THE THREE HIDES',NIGHT+'All with the current teeth',[('FRONT',hs('torch','front')),('THREE-QUARTER',hs('torch','q34')),('BACK',hs('torch','bfront'))],900,2.7)
sheet('night_2_face',T+'FULL FACE AT NIGHT: THE FOUR MOUTHS',NIGHT+'All with the current hide',[('FULL FACE',ms('torch','face')),('HEAD AND SHOULDERS',ms('torch','bust'))],760,2.)
sheet('night_3_distance',T+'THE MOUTHS FROM A DISTANCE',NIGHT+'All with the current hide',[('',ms('torch','front'))],900,2.7)
C=dict(O='CURRENT'); cs=lambda v:[(f'O_torch_{v}','CURRENT')]+[(f'c{k}HUMAN_torch_{v}',HIDE[k]) for k in ('taut','old','scarred')]
sheet('night_4_together',T+'TOGETHER: EACH HIDE WITH THE BORROWED TEETH',NIGHT+'An example of how the two parts meet. Any hide can go with any mouth',[('FULL BODY',cs('front')),('HEAD AND SHOULDERS',cs('bust')),('FULL FACE',cs('face'))],900,2.4)
