import unreal as u
S=u.get_editor_subsystem(u.EditorActorSubsystem)
for a in S.get_all_level_actors():
 if 'City' in [str(t) for t in a.tags] or a.get_actor_label().startswith('City'):
  for c in a.get_components_by_class(u.StaticMeshComponent):
   m=c.static_mesh;b=m.get_bounding_box();print('B',a.get_actor_label(),m.get_path_name(),[(str(s.material_slot_name),c.get_material(i).get_name()) for i,s in enumerate(m.static_materials)],[round(x) for x in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],a.get_actor_location().to_tuple(),a.get_actor_scale3d().to_tuple(),str(c.collision_profile_name) if hasattr(c,'collision_profile_name') else '')
