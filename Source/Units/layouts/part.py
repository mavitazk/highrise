"""One picture of single kit parts, without a home: blender -b --factory-startup -P part.py -- out.png "s.put(0,0,0,isle,268,100,[(4,60,'D')])" [x y z  tx ty tz]   for looking at a new part"""
import os,sys
_l=__file__;_here=os.path.dirname(os.path.abspath(__file__));_k=os.path.join(_here,'..','U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l
_t=open(os.path.join(_here,'..','shared','kitx.py'),encoding='utf-8').read();exec(_t[_t.index("PT='S_U02_Putty'"):]);exec(open(os.path.join(_here,'..','shared','premium.py'),encoding='utf-8').read())
from mathutils import Vector
a=_arg[_arg.index('--')+1:];s=U('SM_Look')
for c in a[1].split('|'):exec(c)
s.finish();v=[float(q)/100 for q in a[2:8]] or [1.5,4,1.9,1.3,.3,.8];C=dict(S_U02_Cabinet=(.42,.36,.30),S_U02_Quartz=(.75,.74,.72),S_U02_Steel3=(.55,.55,.55),S_U02_BlackGlass=(.01,.01,.012),S_U02_BlackPlastic=(.015,.015,.015),S_U02_SteelDark=(.1,.1,.1),S_U02_Gunmetal=(.05,.05,.05),S_U02_Putty=(.6,.57,.52))
for m in b.data.materials:
    c=next((q for n,q in C.items() if m.name.startswith(n)),(.5,.5,.5));m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF')
    if n:n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=1. if 'Steel' in m.name else 0.;n.inputs['Roughness'].default_value=.3
S=b.context.scene;cam=b.data.objects.new('c',b.data.cameras.new('c'));S.collection.objects.link(cam);p=Vector((v[0],-v[1],v[2]));cam.location=p;cam.rotation_euler=(Vector((v[3],-v[4],v[5]))-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=24;S.camera=cam
w=b.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
L=b.data.objects.new('l',b.data.lights.new('l','AREA'));L.data.energy=120;L.data.size=2;L.location=(v[3]+1,-v[4]-2.5,3.2);L.rotation_euler=(Vector((v[3],-v[4],v[5]))-L.location).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(L)
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=1100,700;S.render.filepath=a[0];b.ops.render.render(write_still=True);print('PART',len(b.data.objects['SM_Look'].data.polygons))
