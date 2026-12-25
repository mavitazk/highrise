"""Write every unit's wall trim and own door frames to FBX. Saves nothing in Unreal."""
import unreal as u,re,os
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/trim/';os.makedirs(D,exist_ok=True);S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem);n=0
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.StaticMeshActor) and re.match(r'^(Unit_\w+?|U\d\d|L\d\d)_(Trim|DoorFrames|Fittings)$',a.get_actor_label()):
  c=a.static_mesh_component;m=c.static_mesh;t=u.AssetExportTask();o=u.FbxExportOption();o.collision=False;o.level_of_detail=False
  for k,v in dict(object=m,filename=D+a.get_actor_label()+'.fbx',automated=True,prompt=False,replace_identical=True,options=o).items():t.set_editor_property(k,v)
  ok=u.Exporter.run_asset_export_task(t);n+=1;s=a.get_actor_scale3d();print('B out',a.get_actor_label(),m.get_name(),ok,m.get_num_triangles(0),[c.get_material(i).get_name() for i in range(c.get_num_materials())],'simple',S.get_simple_collision_count(m),str(m.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))[-24:],c.get_collision_enabled(),'nanite',m.get_editor_property('nanite_settings').get_editor_property('enabled'),'scale',(s.x,s.y,s.z),'parent',a.get_attach_parent_actor(),a.tags,'shadow',c.cast_shadow,'children',len(a.get_attached_actors()))
print('B done',n)
