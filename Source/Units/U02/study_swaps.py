"""Shared by study_capture.py and study_save.py. Applies a swaps JSON to the loaded editor map.
{"F_U02_LIV-07":{"mesh":"/Game/...","mats":{"Slot name":"/Game/..."}}, "new:F_U02_X":{"at":"F_U02_Y",...}}
"mats":"auto" takes each slot's material of the same name. "move":[x,y,yaw] is accepted only for bedroom, office and hall pieces (owner's go).
"light":{lum,radius,loc} changes a lamp. "leaf":{"Leaf":mesh} changes a door panel. "collide":true makes a new fixed part solid. "newlamp:L_U02_X":{"from":lamp,"on":piece,"at":[x,y,z],"dir":[..]} adds a lamp light in the piece's own axes. "not_lit_by" stops a light reaching that piece. "xy":[x,y] moves a ceiling light trim (its light uses "light")."""
import unreal as u,json
A=u.EditorAssetLibrary;B='/Game/U02Study/B/'
MOVABLE=('F_U02_BR1-','F_U02_OFF-','F_U02_ENT-','F_U02_LIV-12','F_U02_LIV-13')
ALIAS={'Cover_White':B+'M_B_CoverWhite','Cover_Ink':B+'M_B_CoverInk','Cover_Ochre':B+'M_B_CoverOchre','Pages':B+'M_B_Pages','Bone':B+'M_B_Bone','F_Mirror':'/Game/Furniture/F_Mirror','S_U02_ShowerGlass':'/Game/Unit/Shower_Glass','Velvet':B+'M_B_Velvet','Ivory':B+'M_B_Ivory','Ink':B+'M_B_CoverInk','Throw':B+'M_B_Throw','PillowGrey':B+'M_B_PillowGrey','Boucle':B+'M_B_Boucle','L_CanLens':'/Game/Lighting/CanTrim/L_CanLens','L_OrbGlow':'/Game/Furniture/Lamps/L_OrbGlow','L_CanTrim':'/Game/Lighting/CanTrim/L_CanTrim','Rug':B+'M_B_Rug','Fringe':B+'M_B_Fringe','Shell':B+'M_B_FieldShell','Cushion':B+'M_B_FieldCushion','Steel':B+'M_B_Steel','Frame':B+'M_B_Frame','Seat':B+'M_B_SeatTaupe','Porcelain':B+'M_B_Porcelain','Pampas':B+'M_B_Pampas'}
def paint(c,mats):
 names=[str(s.material_slot_name) for s in c.static_mesh.static_materials]
 if mats=='auto':mats={n:ALIAS.get(n,B+n) for n in names}
 for s,p in mats.items():
  m=A.load_asset(p);assert m,p
  assert s in names,(s,names)
  c.set_material(names.index(s),m)
REMOVABLE=('F_U02_OfficeDecor',)
def snapshot(aa):
 return {a.get_actor_label():[list(v.to_tuple()) for v in (a.get_actor_location(),a.get_actor_transform().rotation,a.get_actor_scale3d())] for a in aa if a.get_actor_label().startswith('F_U02_')}
def apply(path):
 S=u.get_editor_subsystem(u.EditorActorSubsystem);aa=S.get_all_level_actors();moved={};by={a.get_actor_label():a for a in aa};before=snapshot(aa);added=[]
 for k,v in json.load(open(path,encoding='utf-8')).items():
  if k.startswith('newlamp:'):        # a lamp light copied from an existing one, so the panel switches and hides it the same way
   k=k[8:];src=by[v['from']];on=by[v['on']];assert k.startswith('L_U02_') and k not in by,k
   a=S.duplicate_actor(src,src.get_world(),u.Vector(0,0,0));a.set_actor_label(k);a.set_folder_path(src.get_folder_path());a.set_editor_property('tags',[t_ for t_ in src.tags if str(t_)!='LampOrb']+([] if 'LampBulb' in [str(t_) for t_ in src.tags] else ['LampBulb']))
   a.detach_from_actor(u.DetachmentRule.KEEP_WORLD,u.DetachmentRule.KEEP_WORLD,u.DetachmentRule.KEEP_WORLD);q=a.get_component_by_class(u.LightComponent);q.set_editor_property('mobility',u.ComponentMobility.MOVABLE)
   T_=on.get_actor_transform();loc=T_.transform_location(u.Vector(*v['at']));d_=T_.transform_direction(u.Vector(*v['dir'])) if 'dir' in v else None
   a.set_actor_location_and_rotation(loc,d_.rotator() if d_ else u.Rotator(),False,True);a.attach_to_actor(on,'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False)
   for n_ in('intensity','attenuation_radius','source_radius','inner_cone_angle','outer_cone_angle','temperature'):
    if n_ in v:q.set_editor_property(n_,v[n_])
   if 'dim' in v:q.set_light_color(u.LinearColor(v['dim'],v['dim'],v['dim'],1),True)     # the dimmer overwrites intensity, not colour
   by[k]=a;print('B lamp',k,[round(c_,1) for c_ in loc.to_tuple()],[str(t_) for t_ in a.tags]);continue
  if k.startswith('new:'):
   k=k[4:];src=by[v['at']]
   if k in by:a=by[k]
   else:
    a=S.spawn_actor_from_class(u.StaticMeshActor,src.get_actor_location(),src.get_actor_rotation());a.set_actor_label(k)
    a.set_folder_path(src.get_folder_path());a.set_editor_property('tags',list(src.tags));a.static_mesh_component.set_collision_profile_name('BlockAll' if v.get('collide') else 'NoCollision');added.append(k)
    if 'loc' in v:a.set_actor_location_and_rotation(u.Vector(*v['loc'][:3]),u.Rotator(yaw=v['loc'][3]),False,True)
  else:a=by[k]
  if v.get('remove'):                 # only decor pieces added by this project may go
   assert k in REMOVABLE,k;assert S.destroy_actor(a),k;before.pop(k,None);by.pop(k);print('B removed',k);continue
  if 'light' in v:                    # one lamp: brightness (lumens), reach (cm), place
   t=v['light'];q=a.get_component_by_class(u.LightComponent);assert q and k.startswith(('L_U02_','U02_Can_','U02_Vanity')),k
   if 'lum' in t:q.set_editor_property('intensity',t['lum'])
   if 'radius' in t:q.set_editor_property('attenuation_radius',t['radius'])
   if 'loc' in t:a.set_actor_location(u.Vector(*t['loc']),False,True)
   if 'source' in t:q.set_editor_property('source_radius',t['source'])
   if 'dim' in t:q.set_light_color(u.LinearColor(*t['dim'],1),True)     # tint and dimming: the dimmer overwrites intensity only
   continue
  if 'not_lit_by' in v:               # a piece that a lamp behind the wall shines on: it moves to light channel 1, and every other light that can reach it serves both channels
   a.static_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(False,True,False));m,e=a.get_actor_bounds(False);n_=[]
   for o in S.get_all_level_actors():
    if o.get_actor_label().startswith(v['not_lit_by']):n_.append(o.get_actor_label());continue
    for q in o.get_components_by_class(u.LightComponent):
     if isinstance(q,u.LocalLightComponent):
      l=q.get_world_location();r=q.get_editor_property('attenuation_radius')
      if any(abs(g-h)>w_+r for g,h,w_ in((m.x,l.x,e.x),(m.y,l.y,e.y),(m.z,l.z,e.z))):continue
     q.set_editor_property('lighting_channels',u.LightingChannels(True,True,False));print('B both channels',o.get_actor_label(),q.get_name())
   assert n_,v
  if 'leaf' in v:                     # door panel meshes; hinge, size and opening behaviour stay in the blueprint
   for n,p in v['leaf'].items():
    q=next(x for x in a.get_components_by_class(u.StaticMeshComponent) if x.get_name()==n);m=A.load_asset(p);assert m,p
    q.set_editor_property('override_materials',[]);q.set_editor_property('static_mesh',m);paint(q,'auto')
   continue
  if 'xy' in v:                       # ceiling light trims, placed from the photos
   assert k.startswith('U02_CanTrim_'),k;l=a.get_actor_location();a.set_actor_location(u.Vector(*v['xy'],l.z),False,True)
  if 'z' in v:                        # light fittings that follow a changed ceiling; never furniture
   assert not k.startswith('F_');l=a.get_actor_location();a.set_actor_location(u.Vector(l.x,l.y,v['z']),False,True);continue
  if 'sky' in v:                      # clear-sky look stored on the SunSky actor of this map only
   t=v['sky'];L=u.MaterialEditingLibrary;q=t['material']
   mi=A.load_asset(q) if A.does_asset_exist(q) else u.AssetToolsHelpers.get_asset_tools().create_asset(q.rsplit('/',1)[1],q.rsplit('/',1)[0],u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
   L.set_material_instance_parent(mi,A.load_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'))
   for n,x in t['s'].items():assert L.set_material_instance_scalar_parameter_value(mi,n,x) or L.get_material_instance_scalar_parameter_value(mi,n)-x<1e-4,n
   L.update_material_instance(mi);A.save_loaded_asset(mi,False)
   # each edit rebuilds the SunSky components, so fetch the component again every time
   for cls,key,x in[(u.VolumetricCloudComponent,'material',mi),(u.VolumetricCloudComponent,'layer_bottom_altitude',t['layer'][0]),(u.VolumetricCloudComponent,'layer_height',t['layer'][1]),(u.SkyAtmosphereComponent,'mie_scattering_scale',t['mie'])]*2:a.get_component_by_class(cls).set_editor_property(key,x)
   got=[a.get_component_by_class(u.VolumetricCloudComponent).get_editor_property(k) for k in('layer_bottom_altitude','layer_height')]+[a.get_component_by_class(u.SkyAtmosphereComponent).get_editor_property('mie_scattering_scale')];print('B sky',got);assert all(abs(p-q)<1e-3 for p,q in zip(got,t['layer']+[t['mie']])),got
   continue
  c=a.static_mesh_component
  if k=='City_FarLand' and 'at' in v:c.set_editor_property('cast_shadow',False);c.set_mobility(u.ComponentMobility.MOVABLE);assert a.attach_to_actor(by[v['at']],'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False)   # follows the floor selector
  profile=str(c.get_collision_profile_name())
  if v.get('mesh'):
   m=A.load_asset(v['mesh']);assert m,v['mesh']
   c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
   if c.get_editor_property('use_default_collision'):c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(profile)   # some pieces inherit it from the old mesh
  paint(c,v.get('mats',{}))
  if 'shadow' in v:c.set_editor_property('cast_shadow',v['shadow'])      # thin lamp shades: soft light, no dotted shadow
  if 'move' in v:
   assert k.startswith(MOVABLE),k
   x,y,r=v['move'];a.set_actor_location_and_rotation(u.Vector(x,y,a.get_actor_location().z),u.Rotator(yaw=r),False,True);moved[k]=1
  assert str(c.get_collision_profile_name())==profile,(k,profile,str(c.get_collision_profile_name()))
 after=snapshot(S.get_all_level_actors());same=lambda d:{k:(d[k][2] if k in moved else d[k]) for k in before};assert same(after)==same(before);print('B moved',sorted(moved))
 assert sorted(set(after)-set(before))==sorted(n for n in added if n.startswith('F_U02_'))
 return added
