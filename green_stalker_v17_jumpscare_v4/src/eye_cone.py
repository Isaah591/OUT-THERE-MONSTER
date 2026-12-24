"""From where can both pupils be seen?  Measured on the V17 head itself, with the eyes turned to the camera.

    python eye_cone.py <file.blend holding the V17 rig> <out.json>

For each distance from the eyes (studs): rows = camera above (+) or below (-) the direction the skull faces, columns = to the creature's left (+)
or right (-) of it, degrees.  Each entry is the smaller of the two pupils' visible shares; 0.78 is a whole pupil (the rest is its far side), 0 is hidden.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); ao=bpy.data.objects[J.ARMATURE]; R={b.name:np.array(b.matrix_local) for b in ao.data.bones}
def geo(n):
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles(); g={x.index:x.name for x in o.vertex_groups}
    return np.array([(*v.co,1.0) for v in me.vertices]), np.array([g[max(v.groups,key=lambda q:q.weight).group] for v in me.vertices]), [tuple(t.vertices) for t in me.loop_triangles]
H,E,Jw=geo("GreenStalkerV17_Head"),geo("GreenStalkerV17_Eyes"),geo("GreenStalkerV17_Jaw")
mid=(R["LeftEye"][:3,3]+R["RightEye"][:3,3])/2
def vis(c):
    M={}
    for e in ("LeftEye","RightEye"):
        o=R[e][:3,3]; d=c-o; q=J.rot(z=math.degrees(math.atan2(d[0],-d[1])))@J.rot(x=-math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))))
        m=np.eye(4); m[:3,:3]=q[:3,:3]; M[e]=J.move(*o)@m@J.move(*-o)
    def pose(g):
        x=g[0].copy()
        for e in M: x[g[1]==e]=g[0][g[1]==e]@M[e].T
        return x[:,:3]
    t=BVHTree.FromPolygons([Vector(v) for v in pose(H)],H[2]); e=pose(E); r=[]
    for s in ("LeftEye","RightEye"):
        p=e[E[1]==s]; r.append(sum(t.ray_cast(Vector(c),(Vector(v)-Vector(c)).normalized(),(Vector(v)-Vector(c)).length-0.004)[0] is None for v in p)/len(p))
    return r
AZ, EL = list(range(-20, 21, 5)), list(range(-30, 31, 5))
out = {"left": AZ, "up": EL}
for d in (0.9, 1.2, 1.6, 2.0, 5.0):
    out[f"{d} studs"] = [[round(float(min(vis(mid + d * np.array([math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))])))), 2) for a in AZ] for e in EL]
open(sys.argv[2], "w").write(json.dumps(out).replace("[[", "[\n  [").replace("], [", "],\n  [").replace('"up"', '\n "up"').replace(', "0', ',\n "0').replace(', "1', ',\n "1').replace(', "2', ',\n "2').replace(', "5', ',\n "5'))
