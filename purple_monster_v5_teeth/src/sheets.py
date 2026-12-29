"""Purple Monster V5, refined teeth: the comparison sheets.    python sheets.py
pictures: look_teeth.py MESH.npz day|torch|clay VIEW model/work/renders/{now,new}_{day,torch,clay} HEIGHT SAMPLES, with GAME=1 (the colours and shine the Roblox file gets)"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); sys.path.insert(0,REPO+'/purple_monster_v5_face/src'); sys.dont_write_bytecode=True
import pmf_sheets as P
P.R=os.path.join(HERE,'..','model','work','renders'); P.O=os.path.join(HERE,'..','renders'); T='PURPLE MONSTER V5: '; B,A='BEFORE: current teeth (your corrected baseline)','AFTER: refined teeth (proposal)'; L='Same camera and same daylight on both sides. Preview of the sculpt with the colours and shine of the Roblox version'
def rows(views,m='day'): return [(l,[(f'{k}_{m}_{v}',t) for v,t in views]) for l,k in ((B,'now'),(A,'new'))]
if __name__=='__main__':
    P.sheet('teeth_1_closeup_and_face',T+'TEETH, CLOSE UP AND IN THE FULL FACE',L,rows([('close','close-up'),('full','full face')]),1000,1.9)
    P.sheet('teeth_2_from_the_sides',T+'TEETH FROM THE SIDES',L,rows([('closeql','from its right'),('closeq','from its left'),('closes','its left side')]),800,1.9)
    P.sheet('teeth_3_rows',T+'UPPER AND LOWER TEETH',L,rows([('upper','upper teeth'),('lower','lower teeth'),('closeup','from below')]),800,1.9)
    P.sheet('teeth_4_night',T+'TEETH AT NIGHT','Forest, hand torch from about 5 m. Same camera and same torch on both sides',rows([('close','close-up'),('full','full face')],'torch'),1000,2.0)
    P.sheet('teeth_5_shape',T+'SHAPE ONLY',"Plain grey material, so that only the form counts. Same camera, same light",rows([('close','front'),('closeql','from its right'),('closeq','from its left')],'clay'),800,1.0)
