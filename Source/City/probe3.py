import unreal as u
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 l=a.get_actor_label()
 if a.get_actor_bounds(False)[0].z>2900 and a.get_actor_bounds(False)[0].x+a.get_actor_bounds(False)[1].x<1400 and (a.get_actor_bounds(False)[1].x>350 or a.get_actor_bounds(False)[1].y>350) and a.get_actor_bounds(False)[1].x<3000:
  m,e=a.get_actor_bounds(False);print('B',l,[str(t) for t in a.tags],[round(q) for q in(m.x-e.x,m.x+e.x,m.y-e.y,m.y+e.y,m.z-e.z,m.z+e.z)],str(a.get_folder_path()))
