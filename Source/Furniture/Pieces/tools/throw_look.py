import bpy,sys,numpy as np,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import os;H=os.path.dirname(os.path.abspath(__file__))+'/../fbx/';a=sys.argv[sys.argv.index('--')+1:];tx,out=a[0],a[1]
bpy.ops.wm.read_factory_settings(use_empty=True);R={}
for f in('SM_B_Paramount2',tx):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=H+f+'.fbx');R[f]=[o for o in set(bpy.data.objects)-b if o.type=='MESH'][0]
s,t=R['SM_B_Paramount2'],R[tx];bpy.context.view_layer.update();M=t.matrix_world
me=t.data;I=[i for i,m in enumerate(me.materials) if m.name.split('.')[0]=='M_B_Throw2'];P=[p for p in me.polygons if p.material_index in I];vs=sorted({v for p in P for v in p.vertices});V=np.array([M@me.vertices[v].co for v in vs]);print('B throw faces',len(P),'verts',len(vs),'box',V.min(0).round(3),V.max(0).round(3))
E=np.array([(M@me.vertices[p.vertices[k]].co-M@me.vertices[p.vertices[k-1]].co).length for p in P for k in range(len(p.vertices))]);print('B edge mm',(np.percentile(E,[1,50,90,99,100])*1000).round(1))
bm=bmesh.new();bm.from_mesh(s.data);bm.transform(s.matrix_world);T=BVHTree.FromBMesh(bm);d=[]
for v in V:
    c,n,i,q=T.find_nearest(Vector(v));d.append((Vector(v)-c).dot(n))
d=np.array(d);print('B inside sofa',(d<0).sum(),'deeper 3 mm',(d<-.003).sum(),'pos',V[d<-.003].mean(0) if (d<-.003).any() else '')
m1=bpy.data.materials.new('a');m1.diffuse_color=(.25,.25,.28,1);m2=bpy.data.materials.new('b');m2.diffuse_color=(.75,.6,.45,1);s.data.materials.clear();s.data.materials.append(m1)
for i in range(len(me.materials)):me.materials[i]=m2
S=bpy.context.scene;S.render.engine='BLENDER_WORKBENCH';S.display.shading.color_type='MATERIAL';S.display.shading.show_cavity=True;S.render.resolution_x,S.render.resolution_y=1200,800
c=V.mean(0);x0,x1=V[:,0].min(),V[:,0].max();cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;top=Vector(((x0+x1)/2,V[:,1].max()-.05,V[:,2].max()-.12));cam.location=top+Vector((.1,1.0,.55));cam.rotation_euler=(top-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.angle=.75;S.render.filepath=out;bpy.ops.render.render(write_still=True)
