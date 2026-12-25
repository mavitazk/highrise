"""Coffee table in Unreal. -Do=import : mesh, marble picture and M_B_SwovalTop as new assets in /Game/U02Study/B, then lists the tables on the open map.
-Do=save -From=94 -As=95 : new table in all eleven units, same place, turn and collision, saved as a NEW map."""
import unreal as u,re,os,sys,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';H=R+'Source/Furniture/Pieces/';sys.path.insert(0,R+'Source/Units/U02');A=u.EditorAssetLibrary;B='/Game/U02Study/B/';NEW='SM_B_Swoval2';OLD='SM_B_Swoval'
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.search(r'-%s=([\w.,:/-]+)'%k,cl) or [0,d])[1]
W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();UN='U02 U03 U05 U06 L01 L04 L06 L09 L10 L12 L13'.split()
acts=lambda:u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
def task(f,o=None):
 t=u.AssetImportTask()
 for k,v in dict(filename=f,destination_path=B[:-1],automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
 if o:t.set_editor_property('options',o)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
def box(x):b=x.get_bounding_box();return [round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]
def load():
 task(H+'textures/unreal/T_SwovalTop.png');t=A.load_asset(B+'T_SwovalTop')
 for k,v in dict(srgb=True,virtual_texture_streaming=False,compression_settings=u.TextureCompressionSettings.TC_BC7).items():t.set_editor_property(k,v)
 A.save_loaded_asset(t,False);print('B texture',t.blueprint_get_size_x(),t.blueprint_get_size_y())
 s=open(R+'Source/Units/U02/b_import.py').read();s=s[s.index("MPC=A.load_asset"):s.index("W=dict(tex=")];g=dict(u=u,A=A,L=u.MaterialEditingLibrary,T=u.AssetToolsHelpers.get_asset_tools(),F=B);exec(s,g)      # the project's own material maker
 top=g['mat']('M_B_SwovalTop',(1,1,1),.16,tex='T_SwovalTop',size=(62*2.54,32*2.54))
 o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
 task(H+'fbx/%s.fbx'%NEW,o);m=A.load_asset(B+NEW);old=A.load_asset(B+OLD);om={str(s.material_slot_name):s.material_interface for s in old.static_materials}
 q=[str(d.package_name) for d in u.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game',True) if str(d.asset_name)=='S_U02_White'];print('B white',q)
 pick={'M_B_SwovalTop':top,'S_U02_White':A.load_asset(sorted(q,key=lambda p:not p.startswith(B))[0]),'Steel':om['Steel']}
 for i,s in enumerate(m.static_materials):m.set_material(i,pick[str(s.material_slot_name)])
 m.set_editor_property('nanite_settings',old.get_editor_property('nanite_settings'));m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',old.get_editor_property('body_setup').get_editor_property('collision_trace_flag'));A.save_loaded_asset(m,False)
 for x in(old,m):print('B mesh',x.get_name(),x.get_num_triangles(0),'nanite',x.get_editor_property('nanite_settings').get_editor_property('enabled'),x.get_editor_property('body_setup').get_editor_property('collision_trace_flag'),box(x),[(str(s.material_slot_name),s.material_interface.get_name()) for s in x.static_materials])
def tables():return {a.get_actor_label():a.static_mesh_component for a in acts() if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() in(OLD,NEW)}
def swap():
 m=A.load_asset(B+NEW);assert m;t=tables();assert sorted(t)==sorted('F_%s_LIV-03'%k for k in UN),sorted(t)
 for n,c in t.items():
  assert c.static_mesh.get_name()==OLD;steel=c.get_material(c.get_material_index('Steel'));c.set_editor_property('override_materials',[]);c.set_static_mesh(m);i=c.get_material_index('Steel')
  if steel!=c.get_material(i):c.set_material(i,steel)
 print('B swapped',len(t))
try:
 print('B map',W().get_path_name());d=arg('Do')
 if d=='import':
  load()
  for n,c in sorted(tables().items()):print('B table',n,[x.get_name() for x in c.get_materials()],len(c.get_editor_property('override_materials')),c.get_collision_profile_name())
 if d=='save':
  t='/Game/Drafts/v'+arg('As');assert __import__('re').fullmatch('Highrise' if arg('From')=='now' else 'v%s(_.*)?'%arg('From'),W().get_path_name().split('.')[0].rsplit('/',1)[1]),W().get_path_name();assert not A.does_asset_exist(t),t+' exists';swap();assert u.EditorLoadingAndSavingUtils.save_map(W(),t);print('B saved',t)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
