"""look.py SRC MODE VIEWS OUT HEIGHT SAMPLES   SRC: fbx path or npz sculpt; MODE: day|torch|clay|back(faces that show their back = red)|norm"""
import os; HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'..','..','..'))
import sys, os, math
sys.path[:0]=[REPO+'/purple_monster_v5_final/src']
import numpy as np, scipy.spatial, bpy
from mathutils import Vector
import pmf_shape as S, pm5_view as V
src,mode,views,out,h,n=sys.argv[1:4]+[sys.argv[4],int(sys.argv[5]),int(sys.argv[6])]
VW={ # azimuth (0 = front, + = its left), elevation, target m, width m
 'face':(0,0,(.0,-.50,1.98),.75),'faceq':(35,5,(.0,-.50,1.98),.75),'faceql':(-35,5,(.0,-.50,1.98),.75),
 'mouth':(0,-5,(.02,-.62,1.86),.36),'mouthup':(0,-30,(.02,-.60,1.90),.36),'mouthq':(35,0,(.02,-.62,1.86),.36),'mouthql':(-35,0,(.02,-.62,1.86),.36),'mouthside':(75,0,(.02,-.45,1.88),.40),'mouthsidel':(-75,0,(.02,-.45,1.88),.40),'maw':(3,14,(.03,-.50,1.86),.19),'mawup':(0,-38,(.03,-.50,1.92),.19),
 'tooth':(75,0,(.09,-.41,1.89),.13),'toothq':(40,5,(.09,-.41,1.89),.13),
 'nface':(6,-6,(.0,-.50,1.98),.60),
 'eyes':(0,5,(.02,-.62,2.08),.40),'eyesq':(35,8,(.02,-.62,2.08),.40),'eyesql':(-35,8,(.02,-.62,2.08),.40),'under':(0,-55,(.02,-.55,1.86),.5),'top':(0,50,(.02,-.5,2.1),.6)}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
if src.endswith('.fbx'):
    bpy.ops.import_scene.fbx(filepath=src,use_custom_normals=True); obs=[o for o in bpy.data.objects if o.type=='MESH']
    bpy.context.view_layer.update(); hi=max((o.matrix_world@Vector(c)).z for o in obs for c in o.bound_box); k=2.411/hi if hi>5 else 1
    e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
    for o in obs:
        if o.parent is None: o.parent=e
    e.scale=(k,)*3
else:
    d=dict(np.load(src)); met=np.zeros(len(d['v']),np.float32)
    if os.environ.get('GAME'):          # with the material the Roblox file gets (pmf_game.translate)
        sys.path.insert(0,os.path.join(HERE,'..')); import pmf_game; d['c'],d['r'],met=pmf_game.translate(d['c'],d['r'],d['micro']); d['micro']=np.full(len(d['v']),2.25,np.float32)          # .05 + .20 * 2.25 = .5, Roblox's fixed highlight
    o=V.mesh_from(d['v'],d['f'],'sculpt'); obs=[o]
    if mode=='full': V.hide(o,d['c'],d['r'],d['micro'],d['eye'])
    elif mode!='clay' and mode!='back':
        me=o.data; q=me.attributes.new('Col','FLOAT_COLOR','POINT'); q.data.foreach_set('color',np.c_[d['c'],np.ones(len(d['c']))].astype(np.float32).ravel()); q=me.attributes.new('Rg','FLOAT','POINT'); q.data.foreach_set('value',d['r'].astype(np.float32)); m=bpy.data.materials.new('vc'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value=.22
        for nm,s in (('Col','Base Color'),('Rg','Roughness')): a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=nm; nt.links.new(a.outputs['Color' if nm=='Col' else 'Fac'],b.inputs[s])
        q=me.attributes.new('Mi','FLOAT','POINT'); q.data.foreach_set('value',(.05+.20*d['micro']).astype(np.float32)); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Mi'; nt.links.new(a.outputs['Fac'],b.inputs['Specular IOR Level'])          # the hide's own shine (pm5_view.hide)
        q=me.attributes.new('Me','FLOAT','POINT'); q.data.foreach_set('value',met.astype(np.float32)); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Me'; nt.links.new(a.outputs['Fac'],b.inputs['Metallic'])
        me.materials.append(m)
def cull(m):
    nt=m.node_tree; o=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); s=o.inputs['Surface'].links[0].from_socket; g=nt.nodes.new('ShaderNodeNewGeometry'); mix=nt.nodes.new('ShaderNodeMixShader'); t=nt.nodes.new('ShaderNodeBsdfTransparent' if mode!='back' else 'ShaderNodeEmission')
    if mode=='back': t.inputs[0].default_value=(1,0,0,1); lp=nt.nodes.new('ShaderNodeLightPath'); nt.links.new(lp.outputs['Is Camera Ray'],t.inputs[1])          # a marker for the eye only: it lights nothing
    nt.links.new(g.outputs['Backfacing'],mix.inputs[0]); nt.links.new(s,mix.inputs[1]); nt.links.new(t.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],o.inputs['Surface'])
if mode in('clay','back'):
    m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.5,.5,.5,1); b.inputs['Roughness'].default_value=.8
    for o in obs: o.data.materials.clear(); o.data.materials.append(m)
if src.endswith('.fbx') or mode=='back':
    for m in {m for o in obs for m in o.data.materials}: cull(m)
sc.render.engine='CYCLES'; sc.cycles.samples=n; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=16; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS',4)); sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.7,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=(.9 if mode=='day' else .45); sc.world=w
L=bpy.data.lights.new('s','SUN'); L.energy=3.5 if mode=='day' else 1.6; L.angle=.01; lo=bpy.data.objects.new('s',L); lo.rotation_euler=(math.radians(50),0,math.radians(25)); sc.collection.objects.link(lo)
if mode=='torch':          # night: a hand torch held beside the viewer about 5 m away, and a little moonlight from behind (as pm5_view.night)
    w.node_tree.nodes['Background'].inputs[0].default_value=(.0010,.0014,.0021,1); w.node_tree.nodes['Background'].inputs[1].default_value=1; L.energy=.05; L.color=(.62,.76,1); lo.rotation_euler=(math.radians(-50),0,math.radians(-25)); q=bpy.data.lights.new('t','SPOT'); q.energy=1600; q.spot_size=math.radians(36); q.spot_blend=.7; q.shadow_soft_size=.03; q.color=(1,.95,.88); to=bpy.data.objects.new('t',q); to.location=(-1.35,-4.5,1.8); to.rotation_euler=(Vector((0,-.4,1.7))-to.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(to)
cd=bpy.data.cameras.new('c'); cd.lens=60; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; sc.render.resolution_x=sc.render.resolution_y=h; cd.clip_start=.01
for v in views.split(','):
    az,el,t,wd=VW[v]; a,e=math.radians(az),math.radians(el); dr=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); cam.location=Vector(t)+dr*(wd*60/36); cam.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
