"""Exterior changes to the loaded editor map, shared by capture.py (preview) and save.py. apply(json path) -> labels added.
"shade:NAME": {"unit":"B_L10","x":3882,"y":[y0,y1],"z":[z0,z1],"like":"Unit_L10_Windows"} : a plane outside the windows that darkens the view; u02_daylight.py sets how much.
"cloud:City_LowCloud": {"like":"City_SpaceNeedle"} : the box around the building on which the low clouds are drawn (M_Ext_Cloud); hidden until the weather is picked.
"Actor label": {"mats":{"slot":"/Game/.."},"mesh":"/Game/.."} : change a city piece."""
import unreal as u,json
A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;P='/Game/U02Study/Ext/'
def shade_material():
 p=P+'M_View_Shade'
 if A.does_asset_exist(p):return A.load_asset(p)
 m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_View_Shade',P[:-1],u.Material,u.MaterialFactoryNew())
 for k,v in dict(blend_mode=u.BlendMode.BLEND_MODULATE,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF,use_translucency_vertex_fog=False).items():m.set_editor_property(k,v)
 e=L.create_material_expression(m,u.MaterialExpressionScalarParameter,-300,0);e.set_editor_property('parameter_name','Through');e.set_editor_property('default_value',1.)
 assert L.connect_material_property(e,'',u.MaterialProperty.MP_EMISSIVE_COLOR);L.recompile_material(m);A.save_loaded_asset(m,False);print('B shade material made');return m
def apply(path):
 S=u.get_editor_subsystem(u.EditorActorSubsystem);by={a.get_actor_label():a for a in S.get_all_level_actors()};added=[]
 for k,v in json.load(open(path,encoding='utf-8')).items():
  if k.startswith('shade:'):
   k=k[6:];src=by[v['like']];y0,y1=v['y'];z0,z1=v['z']
   if k in by:continue
   xs=v['x'] if isinstance(v['x'],list) else None      # a list of two x and one y: a plane along the other facade
   a=S.spawn_actor_from_class(u.StaticMeshActor,u.Vector(sum(xs)/2 if xs else v['x'],(y0+y1)/2,(z0+z1)/2),u.Rotator(roll=90) if xs else u.Rotator(pitch=90));a.set_actor_label(k)
   c=a.static_mesh_component;c.set_mobility(src.static_mesh_component.get_editor_property('mobility'));c.set_static_mesh(A.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,shade_material())
   a.set_actor_scale3d(u.Vector((xs[1]-xs[0])/100,(z1-z0)/100,1) if xs else u.Vector((z1-z0)/100,(y1-y0)/100,1));a.set_folder_path(src.get_folder_path());a.set_editor_property('tags',list(src.tags))
   c.set_collision_profile_name('NoCollision')
   for n,x in dict(cast_shadow=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False,visible_in_ray_tracing=False,translucency_sort_priority=-10).items():c.set_editor_property(n,x)
   m,e=a.get_actor_bounds(False);print('B shade',k,[round(q) for q in (m.x,m.y,m.z,e.x,e.y,e.z)],[str(t) for t in a.tags],str(a.get_folder_path()));added.append(k);continue
  if k.startswith('cloud:'):
   k=k[6:]
   if k in by:continue
   src=by[v['like']];a=S.duplicate_actor(src,src.get_world(),u.Vector(0,0,0));a.set_actor_label(k);a.set_folder_path(src.get_folder_path());p=src.get_attach_parent_actor();c=a.static_mesh_component
   c.set_editor_property('override_materials',[]);c.set_static_mesh(A.load_asset('/Engine/BasicShapes/Cube'));m=A.load_asset(P+'M_Ext_Cloud');assert m;c.set_material(0,m)
   a.set_editor_property('tags',[])      # the floor buttons put every piece tagged City at 0, 0; this one stands around the building, so it hangs on a city piece instead
   a.set_actor_location(src.get_actor_location()+u.Vector(1912,-1912,0),False,True);a.attach_to_actor(src,'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False);a.set_actor_rotation(u.Rotator(),True);a.set_actor_scale3d(u.Vector(39.76,39.86,600));c.set_collision_profile_name('NoCollision')      # x -76 to 3900, y -3905 to 81: just outside the tinted planes. M_Ext_Cloud knows the 19.12 m offset
   for n,x in dict(cast_shadow=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False,visible_in_ray_tracing=False,translucency_sort_priority=-20).items():c.set_editor_property(n,x)
   a.set_actor_hidden_in_game(True);q,e=a.get_actor_bounds(False);print('B cloud',k,[round(x) for x in(q.x,q.y,q.z,e.x,e.y,e.z)],a.get_attach_parent_actor().get_actor_label());added.append(k);continue
  if k.startswith('new:'):          # a further city piece: a copy of an existing one, so it keeps the tags, folder and floor movement
   k=k[4:]
   if k not in by:
    src=by[v['like']];a=S.duplicate_actor(src,src.get_world(),u.Vector(0,0,0));a.set_actor_label(k);a.set_folder_path(src.get_folder_path());p=src.get_attach_parent_actor();a.set_actor_location(src.get_actor_location(),False,True)
    if p and not a.get_attach_parent_actor():a.attach_to_actor(p,'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False)
    by[k]=a;added.append(k);a.static_mesh_component.set_collision_profile_name('NoCollision');print('B new',k,[str(t) for t in a.tags],p.get_actor_label() if p else None)
  a=by[k];assert k.startswith('City_'),k;c=a.static_mesh_component
  if 'mesh' in v:m=A.load_asset(v['mesh']);assert m,v;c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
  if 'shadow' in v:c.set_editor_property('cast_shadow',v['shadow'])
  names=[str(s.material_slot_name) for s in c.static_mesh.static_materials]
  for s,p in v.get('mats',{}).items():
   m=A.load_asset(p);assert m and s in names,(k,s,p,names);c.set_material(names.index(s),m)
 return added
