"""the baseline's own light and camera set-up (look.py) with closer views of the teeth"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..')); FACE=REPO+'/purple_monster_v5_face/src/face'
import sys; FD=FACE+'/'
s=open(FD+'look.py').read().replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE=%r"%FD.rstrip('/'))
s=s.replace("bpy.ops.wm.read_factory_settings","C_=(.037,-.45,1.93); VW.update({'close':(0,-4,C_,.27),'closeup':(0,-32,C_,.27),'closeq':(38,0,C_,.27),'closeql':(-38,0,C_,.27),'closes':(72,2,C_,.27),'closesl':(-72,2,C_,.27),'upper':(8,-10,(.037,-.46,1.99),.17),'lower':(5,22,(.037,-.44,1.865),.17),'full':(0,0,(.0,-.45,2.075),.78)}); [VW.update({q.split('=')[0]:eval(q.split('=')[1])}) for q in os.environ.get('VIEWS','').split(';') if q]\nbpy.ops.wm.read_factory_settings",1)
exec(compile(s,'look','exec'))
