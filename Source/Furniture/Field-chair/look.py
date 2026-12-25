# Renders the chair from the maker's own camera positions (called by field_chair.py -- folder views)
from mathutils import Matrix,Vector
S_=bpy.context.scene;S_.render.engine='CYCLES';S_.cycles.samples=24;S_.cycles.use_denoising=True;S_.view_settings.view_transform='Standard'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices();[setattr(d,'use',True) for d in pr.devices];S_.cycles.device='GPU'
except Exception as e:print('cpu',e)
w=bpy.data.worlds.new('w');S_.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
for m,c,r in(('Shell',(.40,.375,.355),.95),('Cushion',(.40,.375,.355),.95),('Steel',(.03,.036,.04),.42),('S_U02_BlackPlastic',(.012,.012,.012),.6)):
    q=o.data.materials[MATS.index(m)];q.use_nodes=True;t=q.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    if r==.95 and 'weave' in ARG:
        u=t.nodes.new('ShaderNodeTexImage');u.image=bpy.data.images.load(D+'/../../Units/U02/textures/'+'T_Weave.png');mp=t.nodes.new('ShaderNodeMapping');uvn=t.nodes.new('ShaderNodeUVMap');mp.inputs['Scale'].default_value=(1/.14,1/.122,1);t.links.new(uvn.outputs[0],mp.inputs[0]);t.links.new(mp.outputs[0],u.inputs[0]);mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='MULTIPLY';mx.inputs[1].default_value=[2*k for k in c];t.links.new(u.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],b.inputs['Base Color'])
def area(p,e,s):l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;k=bpy.data.objects.new('a',l);S_.collection.objects.link(k);k.location=p;k.rotation_euler=(-Vector(p)+Vector((0,0,.4))).to_track_quat('-Z','Y').to_euler()
if 'rake' in ARG:w.node_tree.nodes['Background'].inputs[1].default_value=.08;area((-1.9,-.3,1.5),30,.15)
else:area((-1.6,-1.8,2.6),38,1.6);area((2.2,1.2,2.4),16,1.6)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001));pl=bpy.context.object;pm=bpy.data.materials.new('f');pl.data.materials.append(pm);pm.use_nodes=True;pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.9,.9,1)
cv=json.load(open(D+'/views.json'));cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);S_.collection.objects.link(co);S_.camera=co;cd.sensor_width=36;cd.clip_end=100;S_.render.resolution_x=S_.render.resolution_y=1900 if 'big' in ARG else 1100
VW=dict(cv,front=[0,0,900,20,0,19,17.8],side=[-math.pi/2,0,900,20,0,19,17.8],yours=[.22,.72,62,1.15,0,20,18],yours2=[-.75,.8,62,1.15,0,20,18],under=[.6,-.5,900,20,0,19,17.8],back=[2.6,.25,900,20,0,19,17.8])
if 'under' in ARG:pl.hide_render=True
for n in[a for a in ARG[1:] if a in VW]:
    c=VW[n];az,el=c[0],c[1];f=np.array([-math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),-math.sin(el)]);r=np.array([math.cos(az),math.sin(az),0]);d=np.cross(f,r);p=(np.array(c[4:7])-f*c[2]-np.array([0,OY,0]))*I;co.matrix_world=Matrix(((r[0],-d[0],-f[0],p[0]),(r[1],-d[1],-f[1],p[1]),(r[2],-d[2],-f[2],p[2]),(0,0,0,1)));cd.lens=36*c[3];S_.render.filepath=ARG[0]+'/m_'+n+('_rake' if 'rake' in ARG else '')+('_bare' if 'bare' in ARG else '')+'.png';bpy.ops.render.render(write_still=True)

own=[a for a in ARG[1:] if a.isdigit()]                      # the owner's own photos: 8868, 8871, 8870, 8866
if own:
    from mathutils import Vector as V3
    C=json.load(open(D+'/own_cams.json'));S_.render.resolution_x,S_.render.resolution_y=900,1200
    for n in own:
        q=C[n];a=V3(q[:3]);R=Matrix.Rotation(a.length,3,a.normalized());p=-(R.transposed()@V3(q[3:6]));p=(p-V3((0,OY,0)))*I
        co.matrix_world=Matrix(((R[0][0],-R[1][0],-R[2][0],p[0]),(R[0][1],-R[1][1],-R[2][1],p[1]),(R[0][2],-R[1][2],-R[2][2],p[2]),(0,0,0,1)));cd.lens=36*C['f']/2400;S_.render.filepath=ARG[0]+'/m_'+n+('_rake' if 'rake' in ARG else '')+('_bare' if 'bare' in ARG else '')+'.png';bpy.ops.render.render(write_still=True)
