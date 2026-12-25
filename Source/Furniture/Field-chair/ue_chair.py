"""Field Lounge Chair in Unreal. -Do=import : fbx/SM_B_Field5.fbx to /Game/U02Study/B/ (new asset only), then lists every chair on the open map.
-Do=save -From=91 -As=92 : puts the new chair in all eleven units, same place, turn and collision, and saves the NEW map."""
import unreal as u,re,json,os,sys,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';H=R+'Source/Furniture/Field-chair/';sys.path.insert(0,R+'Source/Units/U02');A=u.EditorAssetLibrary;B='/Game/U02Study/B/';NEW='SM_B_Field5';OLD='SM_B_Field4'
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.search(r'-%s=([\w.,:/-]+)'%k,cl) or [0,d])[1]
W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
UN='U02 U03 U05 U06 L01 L04 L06 L09 L10 L12 L13'.split()
def acts():return u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
def load():
 import study_swaps as w
 o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
 t=u.AssetImportTask()
 for k,v in dict(filename=H+'fbx/%s.fbx'%NEW,destination_path=B[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);m=A.load_asset(B+NEW);old=A.load_asset(B+OLD)
 om={str(s.material_slot_name):s.material_interface for s in old.static_materials};plastic=next(p for p in(B+'S_U02_BlackPlastic',w.ALIAS.get('S_U02_BlackPlastic','')) if p and A.does_asset_exist(p)) if any(p and A.does_asset_exist(p) for p in(B+'S_U02_BlackPlastic',w.ALIAS.get('S_U02_BlackPlastic',''))) else None
 if not plastic:
  q=[str(d.package_name) for d in u.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game',True) if str(d.asset_name)=='S_U02_BlackPlastic'];print('B plastic',q);plastic=q[0]
 for i,s in enumerate(m.static_materials):
  k=str(s.material_slot_name);m.set_material(i,om.get(k) or A.load_asset(plastic))
 n=old.get_editor_property('nanite_settings');m.set_editor_property('nanite_settings',n)
 m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',old.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))
 A.save_loaded_asset(m,False)
 for x in(old,m):
  b=x.get_bounding_box();print('B mesh',x.get_name(),'triangles',x.get_num_triangles(0),'lods',x.get_num_lods(),'nanite',x.get_editor_property('nanite_settings').get_editor_property('enabled'),x.get_editor_property('body_setup').get_editor_property('collision_trace_flag'),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],[(str(s.material_slot_name),s.material_interface.get_name()) for s in x.static_materials])
def survey():
 for a in acts():
  c=a.get_component_by_class(u.StaticMeshComponent) if isinstance(a,u.StaticMeshActor) else None
  if c and c.static_mesh and ('Field' in c.static_mesh.get_name() or 'LIV-07' in a.get_actor_label()):
   l,r,s=a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d();print('B chair',a.get_actor_label(),c.static_mesh.get_name(),[round(v,1) for v in(l.x,l.y,l.z,r.yaw,r.pitch,s.x,s.y,s.z)],str(c.get_collision_profile_name()),c.get_collision_enabled(),[c.get_material(i).get_name() for i in range(c.get_num_materials())],len(c.get_editor_property('override_materials')))
def swap():
 m=A.load_asset(B+NEW);assert m;n=0;by={a.get_actor_label():a for a in acts()}
 for k in UN:
  c=by['F_%s_LIV-07'%k].static_mesh_component;assert c.static_mesh.get_name()==OLD,(k,c.static_mesh.get_name());old={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(c.static_mesh.static_materials)}
  c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
  for i,q in enumerate(m.static_materials):
   o=old.get(str(q.material_slot_name))
   if o and o!=m.get_material(i):c.set_material(i,o)
  n+=1
 print('B swapped',n)
if __name__=='__main__':
 try:
  print('B map',W().get_path_name());d=arg('Do')
  if d=='import':load();survey()
  if d=='survey':survey()
  if d=='save':
   t='/Game/Drafts/v'+arg('As');assert __import__('re').fullmatch('Highrise' if arg('From')=='now' else 'v%s(_.*)?'%arg('From'),W().get_path_name().split('.')[0].rsplit('/',1)[1]),W().get_path_name();assert not A.does_asset_exist(t),t+' exists';swap();assert u.EditorLoadingAndSavingUtils.save_map(W(),t);print('B saved',t)
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
