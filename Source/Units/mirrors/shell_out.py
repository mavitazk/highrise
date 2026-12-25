"""Write U02's shell to FBX (nothing saved in Unreal)."""
import unreal as u
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/'
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if a.get_actor_label()=='Unit_U02_Shell':
  c=a.static_mesh_component;t=u.AssetExportTask();o=u.FbxExportOption();o.collision=False;o.level_of_detail=False
  for k,v in dict(object=c.static_mesh,filename=D+'shell_U02.fbx',automated=True,prompt=False,replace_identical=True,options=o).items():t.set_editor_property(k,v)
  print('B out',u.Exporter.run_asset_export_task(t),a.get_actor_location(),a.tags,c.get_collision_profile_name(),[(str(q.material_slot_name),c.get_material(i).get_path_name()) for i,q in enumerate(c.static_mesh.static_materials)])
