"""Imports B meshes and textures and (re)builds the U02 materials in /Game/U02Study/B. Touches no map or existing asset outside that folder."""
import unreal as u,os,glob
D=os.path.dirname(os.path.abspath(__file__));F='/Game/U02Study/B/'
assert os.path.samefile(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()),os.path.join(D,'Study'))
A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools();cl=u.SystemLibrary.get_command_line();mats_only='-MatsOnly' in cl
def task(f,dst,opt=None):
 t=u.AssetImportTask()
 for k,v in dict(filename=f,destination_path=dst,automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
 if opt:t.set_editor_property('options',opt)
 return t
tx=sorted(glob.glob(D+'/textures/T_*.png'));fb=sorted(glob.glob(D+'/fbx-b/SM_B_*.fbx'))
import re;pick=re.search(r'-Pick=([\w,]+)',cl);pick=pick.group(1).split(',') if pick else None
if mats_only:tx=fb=[]
if pick:tx=[f for f in tx if any(p in f for p in pick)];fb=[f for f in fb if any(p in f for p in pick)]
T.import_asset_tasks([task(f,F[:-1]) for f in tx])
for f in tx:
 t=A.load_asset(F+os.path.basename(f)[:-4]);t.set_editor_property('srgb',True);t.set_editor_property('virtual_texture_streaming',False);t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7);A.save_loaded_asset(t,False)
ts=[]
for f in fb:
 o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
 ts.append(task(f,F[:-1],o))
T.import_asset_tasks(ts)
for f in fb:
 m=A.load_asset(F+os.path.basename(f)[:-4]);b=m.get_bounding_box();print('B mesh',m.get_name(),m.get_num_triangles(0),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],[str(s.material_slot_name) for s in m.static_materials]);A.save_loaded_asset(m,False)
MPC=A.load_asset('/Game/Furniture/MPC_Furniture');P=u.MaterialProperty
WUV='float3 n=abs(N);float2 p=n.z>max(n.x,n.y)?WP.xy:(n.x>n.y?WP.yz:WP.xz);return p/float2(%s,-%s);'
def mat(name,color,rough,metal=0.,tex=None,size=(100,100),space='uv',gain=1.,strength=1.,plain=True,spec=.5,swap=False,rvar=0.,code=None,light=None,bump=None,bstr=1.):
 """light={color,gain,strength}: the look on odd floors, blended in by Light in /Game/U02Study/Theme/MPC_Theme (0 at rest, set by u02_daylight.py).
 color multiplies the texture (absolute linear albedo) unless gain normalises it, as for the grey weave (gain 2)."""
 p=F+name
 if A.does_asset_exist(p):m=A.load_asset(p);L.delete_all_material_expressions(m)
 else:m=T.create_asset(name,F[:-1],u.Material,u.MaterialFactoryNew())
 N=lambda c,**k:[e:=L.create_material_expression(m,c),[e.set_editor_property(a,b) for a,b in k.items()]][0]
 const=lambda v:N(u.MaterialExpressionConstant,r=v);C=L.connect_material_expressions
 def mul(a,b):e=N(u.MaterialExpressionMultiply);C(a[0],a[1],e,'A');C(b[0],b[1],e,'B');return(e,'')
 def lerp(a,b,t):e=N(u.MaterialExpressionLinearInterpolate);C(a[0],a[1],e,'A');C(b[0],b[1],e,'B');C(t[0],t[1],e,'Alpha');return(e,'')
 base=(N(u.MaterialExpressionVectorParameter,parameter_name='Param',default_value=u.LinearColor(*color,1)),'');r=(const(rough),'')
 if tex:
  t=N(u.MaterialExpressionTextureSampleParameter2D,parameter_name='Tex',texture=A.load_asset(F+tex),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR,sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
  c=N(u.MaterialExpressionCustom,output_type=u.CustomMaterialOutputType.CMOT_FLOAT2);i=[]
  if space=='uv':
   src=[('UV',N(u.MaterialExpressionTextureCoordinate))];s='UV.yx' if swap else 'UV';c.set_editor_property('code',f'return {s}*float2({100/size[0]},{100/size[1]});')
  else:src=[('WP',N(u.MaterialExpressionWorldPosition)),('N',N(u.MaterialExpressionVertexNormalWS))];c.set_editor_property('code',code or WUV%size)
  for n,_ in src:q=u.CustomInput();q.set_editor_property('input_name',n);i.append(q)
  c.set_editor_property('inputs',i)
  for n,e in src:assert C(e,'',c,n),(name,n)
  C(c,'',t,'UVs')
  if bump and space=='world':                                # the same for pieces without a mapping of their own: laid on from the side they face
   m.set_editor_property('tangent_space_normal',False);b=N(u.MaterialExpressionTextureSampleParameter2D,parameter_name='Bump',texture=A.load_asset(F+bump),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL,sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);C(c,'',b,'UVs')
   e=N(u.MaterialExpressionCustom,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3);e.set_editor_property('code','float3 n=abs(N);float2 q=B.xy*S/max(B.z,.2);float3 d=n.z>max(n.x,n.y)?float3(q.x,-q.y,0):(n.x>n.y?float3(0,q.x,-q.y):float3(q.x,0,-q.y));return normalize(N+d-N*dot(N,d));');i=[]
   for z in('N','B','S'):q=u.CustomInput();q.set_editor_property('input_name',z);i.append(q)
   e.set_editor_property('inputs',i);C(N(u.MaterialExpressionVertexNormalWS),'',e,'N');C(b,'RGB',e,'B')
   if plain:o=N(u.MaterialExpressionOneMinus);C(N(u.MaterialExpressionCollectionParameter,collection=MPC,parameter_name='Plain'),'',o,'');k=mul((o,''),(const(bstr),''))
   else:k=(const(bstr),'')
   C(k[0],k[1],e,'S');assert L.connect_material_property(e,'',P.MP_NORMAL)
  elif bump:                                                 # normal map on the model's own mapping; flat in Plain
   assert space=='uv' and not swap,name;b=N(u.MaterialExpressionTextureSampleParameter2D,parameter_name='Bump',texture=A.load_asset(F+bump),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL,sampler_source=u.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS);C(c,'',b,'UVs');up=(N(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(0,0,1,1)),'')
   k=lerp(up,(b,'RGB'),(const(bstr),''));k=lerp(k,up,(N(u.MaterialExpressionCollectionParameter,collection=MPC,parameter_name='Plain'),'')) if plain else k;assert L.connect_material_property(k[0],k[1],P.MP_NORMAL)
  g=mul((t,'RGB'),(const(gain),''))
  if strength<1:g=lerp((const(1.),''),g,(const(strength),''))
  base=mul(base,g)
  if light:
   h=lerp((const(1.),''),mul((t,'RGB'),(const(light.get('gain',1.)),'')),(const(light.get('strength',1.)),''));h=mul((N(u.MaterialExpressionVectorParameter,parameter_name='ParamLight',default_value=u.LinearColor(*light['color'],1)),''),h)
   base=lerp(base,h,(N(u.MaterialExpressionCollectionParameter,collection=A.load_asset('/Game/U02Study/Theme/MPC_Theme'),parameter_name='Light'),''))
  if rvar:e=N(u.MaterialExpressionAdd);C(*r,e,'A');k=mul((t,'G'),(const(rvar),''));C(*k,e,'B');r=(e,'')
 mt=(const(metal),'')
 if plain:
  pl=(N(u.MaterialExpressionCollectionParameter,collection=MPC,parameter_name='Plain'),'');base=lerp(base,(const(.88),''),pl);r=lerp(r,(const(.7),''),pl);mt=lerp(mt,(const(0.),''),pl)
 for e,q in((base,P.MP_BASE_COLOR),(r,P.MP_ROUGHNESS),(mt,P.MP_METALLIC),((const(spec),''),P.MP_SPECULAR)):assert L.connect_material_property(e[0],e[1],q)
 L.recompile_material(m);A.save_loaded_asset(m,False);return m
W=dict(tex='T_Weave',size=(14,12.2),gain=2.)
import json;Z=json.load(open(D+'/study-materials.json'))
one=re.search(r'-Mats=([\w,]+)',cl);one=one.group(1).split(',') if one else None      # -Mats=a,b rebuilds only those
for n,k in ({} if '-NoMats' in cl else Z).items():
 if one and n not in one:continue
 k=dict(k)
 if k.pop('weave',0):k={**W,**k}
 if 'size' in k:k['size']=tuple(k['size'])
 mat(n,**k)
print('B materials',len(Z))
