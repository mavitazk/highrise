# shot.py -- fbx prefix views... : a model from the photos' own cameras
import os,bpy,sys,json,math,numpy as np
from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:];CAM=json.load(open('ref/cams.json'));I=.0254;R_='C:/Users/you/Documents/ChatGPT/Highrise/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type=='OPTIX') for d in p.devices];sc.cycles.device='GPU'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.93,.96,1,1);bg.inputs[1].default_value=.75
bpy.ops.import_scene.fbx(filepath=A[0]);o=[o for o in sc.objects if o.type=='MESH'][0];o.data.transform(o.matrix_world);o.matrix_world=Matrix();me=o.data;V0=np.array([v.co for v in me.vertices]);names=[m.name.split('.')[0] for m in me.materials];soft=set()
for q in me.polygons:
    if names[q.material_index]=='M_B_Boucle':soft.update(q.vertices)
isb=np.array([i not in soft for i in range(len(V0))])&(V0[:,2]<11.25*I)
S=dict(Marble=((1,1,1),.16,'Source/Units/U02/textures/T_Carrara.png',(.75,.56)),M_B_SwovalTop=((1,1,1),.16,'Source/Furniture/Pieces/textures/T_SwovalTop.png',(62*I,32*I)),M_B_Boucle=((.5,.455,.385),1,os.environ.get('WEAVE','Source/Furniture/Pieces/textures/T_BoucleFine.png'),(.24,.24)) if A[1] not in('old','newold') and not A[1].startswith('loop') else ((.5,.455,.385),1,'Source/Furniture/Pieces/textures/T_BoucleLoops.png',(.24,.24)) if A[1].startswith('loop') else ((.5,.455,.385),1,'Source/Units/U02/textures/T_Boucle.png',(.30,.30)),Steel=((.016,.016,.017),.45,None,0),M_B_Steel=((.016,.016,.017),.45,None,0),S_U02_White=((.75,.75,.73),.5,None,0),S_U02_BlackPlastic=((.014,.014,.015),.5,None,0))
if A[1]=='newold':S['M_B_SwovalTop']=S['Marble']
for i,n in enumerate(names):
    c,ro,tx,sz=S[n];m=bpy.data.materials.new('x_'+n);me.materials[i]=m;m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=ro;b.inputs['Base Color'].default_value=(*c,1)
    if tx:
        im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(R_+tx);uv=t.nodes.new('ShaderNodeTexCoord' if n=='M_B_Boucle' else 'ShaderNodeUVMap');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/sz[0],1/sz[1],1);mp.inputs['Location'].default_value=(0,1-1/sz[1] if n=='M_B_SwovalTop' and A[1]!='newold' else 0,0);t.links.new(uv.outputs['Object' if n=='M_B_Boucle' else 0],mp.inputs[0]);t.links.new(mp.outputs[0],im.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*[k*(1.15 if n=='M_B_Boucle' else 1) for k in c],1);t.links.new(im.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
        if n=='M_B_Boucle' and A[1].startswith('loop'):
            uu=t.nodes.new('ShaderNodeUVMap');t.links.new(uu.outputs[0],mp.inputs[0]);ni=t.nodes.new('ShaderNodeTexImage');ni.image=bpy.data.images.load(R_+'Source/Furniture/Pieces/textures/T_BoucleLoops_NGL.png');ni.image.colorspace_settings.name='Non-Color';t.links.new(mp.outputs[0],ni.inputs[0]);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=float(os.environ.get('NS','1'));t.links.new(ni.outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs['Normal'])
        elif n=='M_B_Boucle':
            im.projection='BOX';im.projection_blend=.3;mp.inputs['Scale'].default_value=(1/sz[0],)*3;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.45;bu.inputs['Distance'].default_value=.0025 if A[1] in('old','newold') else float(os.environ.get('BUMP','.0014'));t.links.new(im.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.0005));fl=bpy.context.object;m=bpy.data.materials.new('f');fl.data.materials.append(m);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.385,.345,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(sun);sun.data.angle=.12;sun.data.energy=2.6;sun.data.color=(1,.95,.88);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
def rot(X,a):c,s=math.cos(a),math.sin(a);return np.c_[X[:,0]*c-X[:,1]*s,X[:,0]*s+X[:,1]*c,X[:,2]]
for n in A[2:]:
    q=CAM[n];X=np.where(isb[:,None],rot(V0,q['turn']),rot(V0,q['seat']));me.vertices.foreach_set('co',X.ravel());me.update();R=np.array(q['R']);eye=-R.T@np.array(q['t'])*I;M=Matrix.Identity(4)
    for k in range(3):M[k][0]=R[0][k];M[k][1]=-R[1][k];M[k][2]=-R[2][k];M[k][3]=eye[k]
    cam.matrix_world=M;cam.data.sensor_width=36;cam.data.lens=q['lens'];cam.data.shift_x,cam.data.shift_y=q['sh'];cam.data.clip_end=100;sc.render.resolution_x,sc.render.resolution_y=[int(v*float(os.environ.get('RES','1'))) for v in q['res']];f=R[2];a=math.atan2(f[1],f[0])+math.radians(55);d=Vector((math.cos(a)*.8,math.sin(a)*.8,-1.0));
    if os.environ.get('LOW'):a=math.atan2(f[1],f[0])+math.radians(float(os.environ['LOW']));d=Vector((math.cos(a),math.sin(a),-.5));sun.data.energy=5.5;sun.data.color=(1,.88,.68);sun.data.angle=.01;bg.inputs[1].default_value=.35
    sun.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.render.filepath=os.getcwd().replace(chr(92),'/')+f'/ref/{A[1]}_{n}.png';bpy.ops.render.render(write_still=True)
