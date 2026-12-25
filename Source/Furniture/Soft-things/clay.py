"""blender -b -P clay.py -- out.png file.npz ... : clay pictures, the old shape (left) and each new one"""
import bpy,sys,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;x=0
m=bpy.data.materials.new('m');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.55,.5,.45,1);q.inputs['Roughness'].default_value=.9
def put(P,x,R):
    n=P.shape[1];V=(P.reshape(-1,3)-P.reshape(-1,3).mean(0))@R.T+[x,0,0];F=[]
    for s in(0,1):
        for i in range(n-1):
            for j in range(n-1):a=s*n*n+i*n+j;f=[a,a+n,a+n+1,a+1];F.append(f if s else f[::-1])
    a=bpy.data.meshes.new('p');a.from_pydata(V.tolist(),[],F);o=bpy.data.objects.new('p',a);sc.collection.objects.link(o);a.materials.append(m);a.shade_smooth();b=o.modifiers.new('w','WELD');b.merge_threshold=1e-5;a.validate()
L=[]
for f in A[1:]:
    z=np.load(f);T=z['T'];n=T.shape[1];N=np.cross(T[0,-1,n//2]-T[0,0,n//2],T[0,n//2,-1]-T[0,n//2,0]);N/=np.linalg.norm(N);X=T[0,-1,n//2]-T[0,0,n//2];X/=np.linalg.norm(X);Y=np.cross(N,X);R=np.stack([X,-N,Y])
    if not L:L.append((T,R))
    L.append((z['P'],R))
for i,(P,R) in enumerate(L):put(P,i*.6,R)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);k=len(L);t=Vector(((k-1)*.3,0,0));d=Vector((.25,-1,.45)).normalized();c.location=t+d*4;c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=.62*k;sc.camera=c
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3.4;l.data.angle=.1;l.rotation_euler=Vector((-1.3,-.6,.8)).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(l)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.32,.35,1);sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False;sc.render.resolution_x=520*k;sc.render.resolution_y=520;sc.view_settings.view_transform='Standard';sc.render.filepath=A[0];bpy.ops.render.render(write_still=True)
