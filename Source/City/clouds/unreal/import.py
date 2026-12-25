"""Imports the cloud textures and builds M_Ext_Cloud in /Game/U02Study/Ext. New files only; touches no map and no other material. -MatOnly rebuilds just the material."""
import unreal as u,re,traceback
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/City/';F='/Game/U02Study/Ext/';A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;K=u.AssetToolsHelpers.get_asset_tools();P=u.MaterialProperty;cl=u.SystemLibrary.get_command_line()
def files():
 ts=[]
 for n in('T_Ext_CloudField.exr','T_Ext_CloudTowers.exr','T_Ext_CloudNoise.tga'):
  t=u.AssetImportTask()
  for k,v in dict(filename=D+'work/clouds/'+n,destination_path=F[:-1],automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
  ts.append(t)
 K.import_asset_tasks(ts);C=u.TextureCompressionSettings;G=u.TextureMipGenSettings
 for n,wrap,c,mips in(('Field',True,C.TC_HDR,G.TMGS_SIMPLE_AVERAGE),('Towers',False,C.TC_HDR,G.TMGS_NO_MIPMAPS),('Noise',True,C.TC_VECTOR_DISPLACEMENTMAP,G.TMGS_NO_MIPMAPS)):
  t=A.load_asset(F+'T_Ext_Cloud'+n);a=u.TextureAddress.TA_WRAP if wrap else u.TextureAddress.TA_CLAMP
  for k,v in dict(srgb=False,compression_settings=c,mip_gen_settings=mips,address_x=a,address_y=a,never_stream=True).items():t.set_editor_property(k,v)
  A.save_loaded_asset(t,False);print('B texture',n,t.blueprint_get_size_x(),t.blueprint_get_size_y())
 p=F+'VT_Ext_CloudNoise';v=A.load_asset(p) if A.does_asset_exist(p) else K.create_asset('VT_Ext_CloudNoise',F[:-1],u.VolumeTexture,u.VolumeTextureFactory())
 v.set_editor_property('source2d_texture',A.load_asset(F+'T_Ext_CloudNoise'))
 for k,x in dict(source2d_tile_size_x=128,source2d_tile_size_y=128,srgb=False,compression_settings=C.TC_VECTOR_DISPLACEMENTMAP,mip_gen_settings=G.TMGS_SIMPLE_AVERAGE,never_stream=True).items():v.set_editor_property(k,x)
 A.save_loaded_asset(v,False);print('B volume',v.blueprint_get_memory_size() if hasattr(v,'blueprint_get_memory_size') else '',[x for x in dir(v) if 'size' in x])
def material():
 col=lambda n:next(e.get_editor_property('collection') for e in u.ObjectIterator(u.MaterialExpressionCollectionParameter) if e.get_outer()==n)
 night=col(A.load_asset('/Game/City/M_City_Matte'));ext=A.load_asset(F+'MPC_Ext');p=F+'M_Ext_Cloud'
 if A.does_asset_exist(p):m=A.load_asset(p);L.delete_all_material_expressions(m)
 else:m=K.create_asset('M_Ext_Cloud',F[:-1],u.Material,u.MaterialFactoryNew())
 for k,v in dict(blend_mode=u.BlendMode.BLEND_ALPHA_COMPOSITE,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF,use_translucency_vertex_fog=False).items():m.set_editor_property(k,v)
 X=u;tx=lambda n:(X.MaterialExpressionTextureObject,dict(texture=A.load_asset(F+n),sampler_type=X.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR));mp=lambda c,n:(X.MaterialExpressionCollectionParameter,dict(collection=c,parameter_name=n))
 src={'WP':(X.MaterialExpressionWorldPosition,{}),'OP':(X.MaterialExpressionActorPositionWS,{}),'CP':(X.MaterialExpressionCameraPositionWS,{}),'SD':(X.MaterialExpressionSceneDepth,{}),'PD':(X.MaterialExpressionPixelDepth,{}),'Time':(X.MaterialExpressionTime,{}),'Sun':(X.MaterialExpressionSkyAtmosphereLightIlluminance,{}),
  'Night':mp(night,'Night'),'Glow':mp(ext,'Glow'),'Field':tx('T_Ext_CloudField'),'Tow':tx('T_Ext_CloudTowers'),'Noise':tx('VT_Ext_CloudNoise')}
 for k,v in dict(OffX=19.12,OffY=-19.12,Shift=395.,Lift=0.,Amount=1.,Amb=1.,SunK=1.,City=3.5,Ice=.4,Bank=1.,Step=2.5,Steps=400.).items():src[k]=(X.MaterialExpressionScalarParameter,dict(parameter_name=k,default_value=v))
 c=L.create_material_expression(m,u.MaterialExpressionCustom);c.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT4);q=[]
 for k in src:i=u.CustomInput();i.set_editor_property('input_name',k);q.append(i)
 c.set_editor_property('inputs',q);c.set_editor_property('code',open(D+'shaders/cloud.hlsl').read())
 for k,(t,a) in src.items():
  e=L.create_material_expression(m,t);[e.set_editor_property(x,y) for x,y in a.items()];assert L.connect_material_expressions(e,'',c,k),k
 for ch,prop in(('rgb',P.MP_EMISSIVE_COLOR),('a',P.MP_OPACITY)):
  e=L.create_material_expression(m,u.MaterialExpressionComponentMask);[e.set_editor_property(x,x in ch) for x in 'rgba'];assert L.connect_material_expressions(c,'',e,'');assert L.connect_material_property(e,'',prop),prop
 L.recompile_material(m);A.save_loaded_asset(m,False);print('B cloud material ps',L.get_statistics(m).num_pixel_shader_instructions)
try:
 if '-MatOnly' not in cl:files()
 material()
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
