"""Write the two shared door frame models to FBX and print where they stand. Saves nothing in Unreal."""
import unreal as u
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/'
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name().startswith('SM_DoorFrames'):
  c=a.static_mesh_component;m=c.static_mesh;b=m.get_bounding_box();print('B frame',a.get_actor_label(),m.get_path_name(),a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d(),m.get_num_triangles(0),'nanite',m.get_editor_property('nanite_settings').get_editor_property('enabled'),b.min,b.max,[(str(s.material_slot_name),c.get_material(i).get_path_name()) for i,s in enumerate(m.static_materials)],'coll',c.get_collision_enabled(),m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'),'attach',a.get_attach_parent_actor(),'tags',a.tags,'folder',a.get_folder_path(),'vis',a.get_editor_property('hidden'),'mob',c.get_editor_property('mobility'))
  t=u.AssetExportTask();o=u.FbxExportOption();o.collision=False;o.level_of_detail=False
  for k,v in dict(object=m,filename=D+m.get_name()+'.fbx',automated=True,prompt=False,replace_identical=True,options=o).items():t.set_editor_property(k,v)
  print('B out',u.Exporter.run_asset_export_task(t))
