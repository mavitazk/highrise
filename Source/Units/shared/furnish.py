"""U02's updated furniture in another unit, for use in a unit's stages.py: furnish(M,unit,FIT,ON,lamp). Same work as stage 8 of L10. the owner's places are kept, except FIT = {piece:(dx,dy,turn or None)} where the updated model is bigger. ON = {soft or loose piece:(piece it belongs to,turn[,(x,y) in that piece's own axes])}."""
import unreal as u
def furnish(M,U,FIT,ON,lamp,count=36,skip=('L_U02_LIV-13',)):
 S=M.S;smc=lambda a:a.static_mesh_component;KW=u.AttachmentRule.KEEP_WORLD;P='F_%s_'%U
 def dress(a,o):                                            # mesh, materials and shadow setting of the U02 piece; the collision profile stays
  c=smc(a);q=smc(o);pr=str(c.get_collision_profile_name())
  c.set_editor_property('override_materials',[]);c.set_static_mesh(q.static_mesh);[c.set_material(i,q.get_material(i)) for i in range(q.get_num_materials())];c.set_editor_property('cast_shadow',q.get_editor_property('cast_shadow'))
  if c.get_editor_property('use_default_collision'):c.set_editor_property('use_default_collision',False)
  c.set_collision_profile_name(pr)
 ids=sorted(n[len(P):] for n in M.by if n.startswith(P) and 'F_U02_'+n[len(P):] in M.by);assert len(ids)==count,len(ids);kept=[]
 for k in ids:
  a=M.get(P+k);o=M.by['F_U02_'+k];sh=smc(o).get_editor_property('cast_shadow')
  if smc(a).static_mesh!=smc(o).static_mesh:dress(a,o)
  else:                                                     # same model already: never rewrite it, see U03/lamp-shadows.md
   kept.append(k)
   if smc(a).get_editor_property('cast_shadow')!=sh:smc(a).set_editor_property('cast_shadow',sh)
   for i in range(smc(o).get_num_materials()):
    if smc(a).get_material(i)!=smc(o).get_material(i):smc(a).set_material(i,smc(o).get_material(i))
  if k in FIT:x,y,r=FIT[k];l=a.get_actor_location();a.set_actor_location_and_rotation(u.Vector(l.x+x,l.y+y,l.z),u.Rotator(yaw=a.get_actor_rotation().yaw if r is None else r),False,True)
 for k,(on,r,*o) in ON.items():
  b=M.get(P+on);n=P+k;x,y=o[0] if o else (0,0);a=S.spawn_actor_from_class(u.StaticMeshActor,b.get_actor_transform().transform_location(u.Vector(x,y,0)),u.Rotator(yaw=b.get_actor_rotation().yaw+r));a.set_actor_label(n);a.set_folder_path(b.get_folder_path());a.set_editor_property('tags',list(b.tags))
  smc(a).set_collision_profile_name('NoCollision' if not o else str(smc(b).get_collision_profile_name()));dress(a,M.by['F_U02_'+k]);M.by[n]=a;M.made.append(n)
 for n in sorted(M.by):                                     # lamps: same place on the lamp as in U02
  if not n.startswith('L_U02_') or n in skip:continue       # LIV-13 is switched off in U02; the orb glows all round
  o=M.by[n];b=o.get_attach_parent_actor() or M.by['F_U02_LIV-13'];k=n[6:];f=M.by.get(P+b.get_actor_label()[6:])
  if not f:continue
  T=b.get_actor_transform();loc=f.get_actor_transform().transform_location(T.inverse_transform_location(o.get_actor_location()));R=u.MathLibrary.compose_rotators(o.get_actor_rotation(),u.Rotator(yaw=f.get_actor_rotation().yaw-b.get_actor_rotation().yaw));m='L_%s_'%U+k;new=m not in M.by
  if new:
   s=M.get(lamp);a=S.duplicate_actor(s,s.get_world(),u.Vector());a.set_actor_label(m);a.set_folder_path(s.get_folder_path());a.detach_from_actor(*[u.DetachmentRule.KEEP_WORLD]*3);a.set_editor_property('tags',['B_'+U if str(t)=='B_U02' else t for t in o.tags]);c=a.get_component_by_class(u.LightComponent);q=o.get_component_by_class(u.LightComponent);c.set_editor_property('mobility',u.ComponentMobility.MOVABLE)
   for p in('intensity','attenuation_radius','source_radius','temperature','use_temperature','light_color','inner_cone_angle','outer_cone_angle'):c.set_editor_property(p,q.get_editor_property(p))
   c.set_editor_property('lighting_channels',u.LightingChannels(True,False,False));M.by[m]=a;M.made.append(m)
  else:a=M.get(m)
  a.set_actor_location_and_rotation(loc,R,False,True)
  if new:a.attach_to_actor(f,'',KW,KW,KW,False)
 print('B furniture',len(ids),'already the same model',kept)
