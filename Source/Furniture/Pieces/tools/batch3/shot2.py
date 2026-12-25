# shot2.py -- fbx tag view... : model from the solved cameras (hcam). env RES, LOW, BUMP=1 for the bump fabrics; COL=orange
import os,bpy,sys,json,math,numpy as np
from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:];I=.0254;R_='C:/Users/you/Documents/ChatGPT/Highrise/';T=json.load(open(R_+'Source/Units/U02/study-materials.json'))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SMP','64'));sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();[setattr(d,'use',d.type=='OPTIX') for d in p.devices];sc.cycles.device='GPU'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.93,.96,1,1);bg.inputs[1].default_value=.75
bpy.ops.import_scene.fbx(filepath=A[0]);o=[o for o in sc.objects if o.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);o.matrix_world=Matrix()
FAB=json.load(open('fab.json')) if os.path.exists('fab.json') else {}
for i,m0 in enumerate(list(me.materials)):
    n=m0.name.split('.')[0];n={'Libby Charcoal':'M_B_Charcoal','Blackened steel':'M_B_Steel','Ink':'M_B_CoverInk','Ash':'M_B_Ash','Gloss':'M_B_Gloss','Stone':'M_B_DarkStone','Steel':'M_B_Steel'}.get(n,n);q=dict(T.get(n,{}));q=dict(dict(tex='T_Weave',size=(14,12.2),gain=2.),**q) if q.pop('weave',0) else q;q.update(FAB.get(n,{}) if os.environ.get('BUMP') else {});print('MAT',n,q)
    m=bpy.data.materials.new('x_'+n);me.materials[i]=m;m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];c=q.get('color',q.get('c',[.5,.5,.5]))[:3];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=q.get('rough',.9) if not isinstance(q.get('rough',.9),str) else .9;tx=q.get('tex')
    if tx:
        f=next((f for f in (R_+'Source/Furniture/Pieces/textures/'+tx+'.png',R_+'Source/Units/U02/textures/'+tx+'.png') if os.path.exists(f)),None)
        if not f:print('NOTEX',tx);continue
        sz=q.get('size',30);sz=sz if isinstance(sz,(list,tuple)) else (sz,sz);uv=t.nodes.new('ShaderNodeUVMap');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(100/sz[0],100/sz[1],1);t.links.new(uv.outputs[0],mp.inputs[0])
        im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f);g=q.get('gain',1/ max(.05,np.array(im.image.pixels[:]).reshape(-1,4)[:,:3].mean()));mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*[k*g for k in c],1);t.links.new(mp.outputs[0],im.inputs[0]);t.links.new(im.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
        if q.get('bump'):
            ni=t.nodes.new('ShaderNodeTexImage');ni.image=bpy.data.images.load(R_+'Source/Furniture/Pieces/textures/'+q['bump'].replace('_N','_NGL')+'.png');ni.image.colorspace_settings.name='Non-Color';t.links.new(mp.outputs[0],ni.inputs[0]);nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q.get('bstr',1.);t.links.new(ni.outputs[0],nm.inputs['Color']);t.links.new(nm.outputs[0],b.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.0005));fl=bpy.context.object;m=bpy.data.materials.new('f');fl.data.materials.append(m);m.use_nodes=True;F=(.42,.385,.345,1) if not os.environ.get('WHITE') else (.8,.8,.8,1);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=F;m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(sun);sun.data.angle=.12;sun.data.energy=2.6;sun.data.color=(1,.95,.88);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
for n in A[2:]:
    q=json.load(open(f'ref/hcam_{n}.json'))
    if isinstance(q,dict):R=np.array(q['R']);eye=np.array(q['eye'])*I;lens=q['lens'];sh=q.get('sh',(0,0));res=q['res']
    else:
        D,H,k,cx,cy,pt,yaw=q;f=k*D;c,s=math.cos(yaw),math.sin(yaw);Rz=np.array([[c,-s,0],[s,c,0],[0,0,1]]);cp,sp=math.cos(pt),math.sin(pt);right=np.array([1,0,0]);fwd=np.array([0,cp,-sp]);up=np.array([0,sp,cp]);R=np.array([right,-up,fwd])@Rz;eye=Rz.T@np.array([0,-D,H])*I
        z=21-H;v0=(D*sp+z*cp)/(D*cp-z*sp);ox,oy=cx,cy+f*v0;lens=36*f/384;sh=((192-ox)/384,-(192-oy)/384);res=(1100,1100)
    M=Matrix.Identity(4)
    for k in range(3):M[k][0]=R[0][k];M[k][1]=-R[1][k];M[k][2]=-R[2][k];M[k][3]=eye[k]
    cam.matrix_world=M;cam.data.sensor_width=36;cam.data.lens=lens;cam.data.shift_x,cam.data.shift_y=sh;cam.data.clip_end=100;sc.render.resolution_x,sc.render.resolution_y=[int(v*float(os.environ.get('RES','1'))) for v in res];f=R[2];a=math.atan2(f[1],f[0])+math.radians(float(os.environ.get('AZ','55')));d=Vector((math.cos(a)*.8,math.sin(a)*.8,-float(os.environ.get('EL','1.0'))))
    if os.environ.get('LOW'):a=math.atan2(f[1],f[0])+math.radians(float(os.environ['LOW']));d=Vector((math.cos(a),math.sin(a),-.5));sun.data.energy=5.5;sun.data.color=(1,.88,.68);sun.data.angle=.01;bg.inputs[1].default_value=.35
    sun.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.render.filepath=os.getcwd().replace(chr(92),'/')+f'/ref/{A[1]}_{n}.png';bpy.ops.render.render(write_still=True)
