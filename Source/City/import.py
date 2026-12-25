"""Step 5: imports fbx/ and the ground maps into /Game/U02Study/Ext and builds the materials there. Touches no map. -MatsOnly | -Pick=Low | -MeshOnly (no textures or materials)"""
import unreal as u,os,glob,re,traceback
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/City';F='/Game/U02Study/Ext/';A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools();P=u.MaterialProperty;cl=u.SystemLibrary.get_command_line()
VER=(re.search(r'-Ver=(\w+)',cl) or [0,''])[1];pk=re.search(r'-Pick=(\w+)',cl)
def meshes():
 ts=[];fb=[f for f in sorted(glob.glob(D+'/fbx/SM_*.fbx')) if not pk or pk.group(1) in f]
 for f in fb:
  o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=F[:-1],destination_name=os.path.basename(f)[:-4]+VER,automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
  ts.append(t)
 T.import_asset_tasks(ts);E=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 for f in fb:
  m=A.load_asset(F+os.path.basename(f)[:-4]+VER);s=E.get_lod_build_settings(m,0);s.set_editor_property('use_full_precision_u_vs',True);E.set_lod_build_settings(m,0,s);b=m.get_bounding_box();print('C mesh',m.get_name(),m.get_num_triangles(0),'uv',E.get_num_uv_channels(m,0),'nanite',m.get_editor_property('nanite_settings').enabled,[round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]);A.save_loaded_asset(m,False)
def textures():
 ts=[]
 for f in glob.glob(D+'/work/T_Ext_*.png'):
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=F[:-1],automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
  ts.append(t)
 T.import_asset_tasks(ts)
 for f in glob.glob(D+'/work/T_Ext_*.png'):
  t=A.load_asset(F+os.path.basename(f)[:-4]);t.set_editor_property('srgb',False);t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP if 'Traffic' in f else u.TextureCompressionSettings.TC_BC7);t.set_editor_property('address_x',u.TextureAddress.TA_CLAMP);t.set_editor_property('address_y',u.TextureAddress.TA_CLAMP);t.set_editor_property('never_stream',True);A.save_loaded_asset(t,False);print('C texture',t.get_name(),t.blueprint_get_size_x())
night=ext=None
def collection():
 p=F+'MPC_Ext'
 if A.does_asset_exist(p):return A.load_asset(p)
 c=T.create_asset('MPC_Ext',F[:-1],u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew());q=[]
 for n,v in(('Glow',1.),('Wet',0.),('Snow',0.),('Spare',0.)):
  s=u.CollectionScalarParameter();s.set_editor_property('parameter_name',n);s.set_editor_property('default_value',v);q.append(s)
 c.set_editor_property('scalar_parameters',q);A.save_loaded_asset(c,False);return c
F3,F1=u.CustomMaterialOutputType.CMOT_FLOAT3,u.CustomMaterialOutputType.CMOT_FLOAT1
def mat(name,color,rough,emis=None,normal=None,spec=None,metal=None,params={}):
 p=F+name
 if A.does_asset_exist(p):m=A.load_asset(p);L.delete_all_material_expressions(m)
 else:m=T.create_asset(name,F[:-1],u.Material,u.MaterialFactoryNew())
 X=u;tx=lambda n:(X.MaterialExpressionTextureObject,dict(texture=A.load_asset(F+n),sampler_type=X.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR))
 src={'WP':(X.MaterialExpressionWorldPosition,{}),'OP':(X.MaterialExpressionActorPositionWS,{}),'N':(X.MaterialExpressionVertexNormalWS,{}),'UV':(X.MaterialExpressionTextureCoordinate,{}),'UB':(X.MaterialExpressionTextureCoordinate,dict(coordinate_index=1)),'CP':(X.MaterialExpressionCameraPositionWS,{}),'Time':(X.MaterialExpressionTime,{}),'Sun':(X.MaterialExpressionSkyAtmosphereLightIlluminance,{}),'Night':(X.MaterialExpressionCollectionParameter,dict(collection=night,parameter_name='Night')),'Wet':(X.MaterialExpressionCollectionParameter,dict(collection=ext,parameter_name='Wet')),'Glow':(X.MaterialExpressionCollectionParameter,dict(collection=ext,parameter_name='Glow')),'Wet':(X.MaterialExpressionCollectionParameter,dict(collection=ext,parameter_name='Wet')),'Near':tx('T_Ext_Near'),'Far':tx('T_Ext_Far'),'Traf':tx('T_Ext_Traffic')}
 for k,v in params.items():src[k]=(X.MaterialExpressionScalarParameter,dict(parameter_name=k,default_value=v))
 E={}
 def node(k):
  if k not in E:
   e=L.create_material_expression(m,src[k][0]);[e.set_editor_property(a,b) for a,b in src[k][1].items()];E[k]=e
  return E[k]
 def custom(code,t,prop):
  ins=[k for k in src if re.search(r'\b'+k+r'\b',code)];c=L.create_material_expression(m,u.MaterialExpressionCustom);c.set_editor_property('output_type',t);q=[]
  for k in ins:i=u.CustomInput();i.set_editor_property('input_name',k);q.append(i)
  c.set_editor_property('inputs',q);c.set_editor_property('code',code)
  for k in ins:assert L.connect_material_expressions(node(k),'',c,k),(name,k)
  assert L.connect_material_property(c,'',prop),(name,prop)
 custom(color,F3,P.MP_BASE_COLOR);custom(rough,F1,P.MP_ROUGHNESS)
 if emis:custom(emis,F3,P.MP_EMISSIVE_COLOR)
 if normal:m.set_editor_property('tangent_space_normal',False);custom(normal,F3,P.MP_NORMAL)
 if spec:custom(spec,F1,P.MP_SPECULAR)
 if metal:custom(metal,F1,P.MP_METALLIC)
 m.set_editor_property('used_with_nanite',True);L.recompile_material(m);A.save_loaded_asset(m,False);print('C mat',name,'ps',L.get_statistics(m).num_pixel_shader_instructions)
HEAD=open(D+'/shaders/head.hlsl').read()
def shade():       # the tinted plane outside the windows, with rain on it
 m=A.load_asset(F+'M_View_Shade');L.delete_all_material_expressions(m);code=HEAD.replace('float3 P=(WP-OP)/100.;','')+part('shade')['emis'];E={}
 for k,(c,q) in dict(WP=(u.MaterialExpressionWorldPosition,{}),CP=(u.MaterialExpressionCameraPositionWS,{}),Time=(u.MaterialExpressionTime,{}),Wet=(u.MaterialExpressionCollectionParameter,dict(collection=ext,parameter_name='Wet')),Through=(u.MaterialExpressionScalarParameter,dict(parameter_name='Through',default_value=1.))).items():
  E[k]=L.create_material_expression(m,c);[E[k].set_editor_property(a,b) for a,b in q.items()]
 c=L.create_material_expression(m,u.MaterialExpressionCustom);c.set_editor_property('output_type',F3);q=[]
 for k in E:i=u.CustomInput();i.set_editor_property('input_name',k);q.append(i)
 c.set_editor_property('inputs',q);c.set_editor_property('code',code.replace('return max(0.,','return max((float3)0.,'))
 for k in E:assert L.connect_material_expressions(E[k],'',c,k),k
 assert L.connect_material_property(c,'',P.MP_EMISSIVE_COLOR);L.recompile_material(m);A.save_loaded_asset(m,False);print('C shade ps',L.get_statistics(m).num_pixel_shader_instructions)
def part(f):
 s=open(D+'/shaders/'+f+'.hlsl').read();o={};k=None
 for l in s.splitlines():
  if l.startswith('//@'):k=l[3:].strip();o[k]=''
  elif k:o[k]+=l+'\n'
 return o
try:
 night=next(e.get_editor_property('collection') for e in u.ObjectIterator(u.MaterialExpressionCollectionParameter) if e.get_outer()==A.load_asset('/Game/City/M_City_Matte'))
 ext=collection()
 if '-MeshOnly' in cl:meshes();print('B meshes only');raise SystemExit
 if '-MatsOnly' not in cl:
  if '-NoMesh' not in cl:meshes()
  textures()
 G=dict(Win=1.,Street=1.,Amb=1.,Peak=1.)
 for n,f in(('M_Ext_City','city'),('M_Ext_Ground','ground'),('M_Ext_Water','water'),('M_Ext_Far','far'),('M_Ext_Needle','needle')):
  if '-Mat=' in cl and re.search(r'-Mat=(\w+)',cl).group(1)!=f:continue
  s=part(f);b=HEAD+s.get('base','');mat(n+VER,b+s['color'],b+s['rough'],b+s['emis'] if 'emis' in s else None,HEAD+s['normal'] if 'normal' in s else None,b+s['spec'] if 'spec' in s else None,b+s['metal'] if 'metal' in s else None,G)
 if '-Shade' in cl:shade()
 print('B imported')
except SystemExit:pass
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
