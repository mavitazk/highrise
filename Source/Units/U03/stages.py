"""What each stage changes on the map, on top of the stage before it. apply(n) touches only U03 pieces and checks that every other actor is left exactly as it was."""
import unreal as u,sys,json
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/U02');import study_swaps as w
A=u.EditorAssetLibrary;F='/Game/U02Study/U03/';B=w.B;Z=3046.
own=lambda n:n.startswith(('U03_','Unit_U03_','F_U03_','L_U03_'))
def state(a):
 t=a.get_actor_transform();r=lambda v,n:[round(x,n) for x in v.to_tuple()]
 return [a.get_actor_label(),r(t.translation,2),[round(x,4) for x in(t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w)],r(t.scale3d,3),[[c.static_mesh.get_name() if c.static_mesh else None,[m.get_name() if m else None for m in c.get_materials()]] for c in a.get_components_by_class(u.StaticMeshComponent)],[[c.intensity,c.get_editor_property('temperature'),str(c.get_editor_property('light_color')),c.get_editor_property('attenuation_radius')] for c in a.get_components_by_class(u.LocalLightComponent)],str(a.get_editor_property('hidden')),[str(t) for t in a.tags]]
def snap(aa):return {a.get_path_name().split('.')[-1]:state(a) for a in aa}
class Map:
 def __init__(s):s.S=u.get_editor_subsystem(u.EditorActorSubsystem);s.by={a.get_actor_label():a for a in s.S.get_all_level_actors()};s.made=[];s.gone=[]
 def get(s,n):assert own(n),n;return s.by[n]
 def paint(s,c,mats):
  names=[str(q.material_slot_name) for q in c.static_mesh.static_materials]
  for k,p in mats.items():m=A.load_asset(p);assert m and k in names,(k,p,names);c.set_material(names.index(k),m)
 def mesh(s,n,path,mats=None,loc=None,yaw=0,solid=True,tags=None,like='U03_Shell',shadow=None):   # new or existing fixed part; meshes in /U03 carry their own materials
  m=A.load_asset(path);assert m,path
  if n in s.by:a=s.get(n)
  else:
   a=s.S.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,Z),u.Rotator());a.set_actor_label(n);L=s.get(like);a.set_folder_path(L.get_folder_path());a.set_editor_property('tags',tags if tags is not None else list(L.tags));a.static_mesh_component.set_collision_profile_name('BlockAll' if solid else 'NoCollision');s.by[n]=a;s.made.append(n)
  c=a.static_mesh_component;pr=str(c.get_collision_profile_name());c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
  if c.get_editor_property('use_default_collision'):c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(pr)
  if mats=='auto':w.paint(c,'auto')
  elif mats:s.paint(c,mats)
  if loc:a.set_actor_location_and_rotation(u.Vector(loc[0],loc[1],Z+(loc[2] if len(loc)>2 else 0)),u.Rotator(yaw=yaw),False,True)
  if shadow is not None:c.set_editor_property('cast_shadow',shadow)
  return a
 def drop(s,n):assert s.S.destroy_actor(s.get(n)),n;s.by.pop(n);s.gone.append(n)
 def leaf(s,n,name,scale=None):
  for q in s.get(n).get_components_by_class(u.StaticMeshComponent):
   q.set_editor_property('override_materials',[]);q.set_editor_property('static_mesh',A.load_asset(B+name));w.paint(q,'auto')
   if scale:v=q.get_editor_property('relative_scale3d');q.set_editor_property('relative_scale3d',u.Vector(scale,v.y,v.z))
 def shift(s,n,dx=0,dy=0,z=None):
  a=s.get(n);l=a.get_actor_location();a.set_actor_location(u.Vector(l.x+dx,l.y+dy,l.z if z is None else Z+z),False,True)
 def copy(s,src,n,loc,yaw,openyaw):
  o=s.get(src);a=s.S.duplicate_actor(o,o.get_world(),u.Vector());a.set_actor_label(n);a.set_folder_path(o.get_folder_path());a.set_actor_location_and_rotation(u.Vector(loc[0],loc[1],Z),u.Rotator(yaw=yaw),False,True);a.set_editor_property('OpenYaw',openyaw);s.by[n]=a;s.made.append(n);return a
def s1(M):                                                  # v10: windows, ledge, ceilings, doors, floor and wall colours
 Q=lambda k:B+'S_U02_'+k
 M.mesh('U03_Shell',F+'SM_U03_Shell_v4',{'Floor_Wood':Q('Floor'),'Wall_Paint':Q('Putty')})
 M.mesh('Unit_U03_Windows',F+'SM_B_U03_Windows');M.mesh('Unit_U03_Ledge',F+'SM_B_U03_Ledge');M.mesh('Unit_U03_Drops',F+'SM_B_U03_Drops');M.mesh('U03_DoorFrames',F+'SM_B_U03_DoorFrames')
 M.mesh('Unit_U03_Ceiling','/Game/Building/SM_Unit_U03_Ceiling_v2',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for n in('Bed','Bath','Powder','Mech','Laundry'):M.leaf('U03_Door_'+n,'SM_B_LeafWhite')
 M.leaf('U03_Door_Entry','SM_B_LeafEntry');M.leaf('U03_Barn_Closet','SM_B_LeafSlide')
 for n,y,yaw,src in(('N',-1420.3,90,'Mech'),('S',-1236.6,-90,'Laundry')):M.copy('U03_Door_'+src,'U03_Door_Coat_'+n,(713.95,y),yaw,0.);M.leaf('U03_Door_Coat_'+n,'SM_B_LeafWhite',.917)
 M.drop('U03_Coat_BifoldA');M.drop('U03_Coat_BifoldB')
 for k,z in(('14',274),('17',257),('20',257),('22',257),('23',257)):M.shift('U03_CanTrim_'+k,z=z);M.shift('U03_Can_'+k,z=z-2.5)
 for n in('F_U03_DIN-04','F_U03_LIV-12'):M.shift(n,dx=12)    # clear of the deeper ledge, with the owner's go
def s2(M):                                                  # v11: kitchen, island, built-in shelf
 M.mesh('U03_Shell',F+'SM_U03_Shell_v5',{'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'})
 for n in('KitCab','Fridge','Island','BuiltIn'):M.mesh('Unit_U03_'+n,F+'SM_B_U03_'+n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):M.mesh('Unit_U03_'+n,B+m,'auto',(22.2,-1454.6),90)
 M.mesh('Unit_U03_Faucet',B+'SM_B_Faucet2','auto',(592.,-1670.7),180)
def s3(M):                                                  # v12: bathrooms, laundry
 M.mesh('U03_Shell',F+'SM_U03_Shell_v6',{'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'})
 for n in('BathVanity','PowderVanity','Shower','Tub','TubFiller','Mirrors','BathFloors','BathSmall','Laundry','Mech'):M.mesh('Unit_U03_'+n,F+'SM_B_U03_'+n)
 M.mesh('U03_MirrorStrips',F+'SM_B_U03_MirrorStrips')
 M.mesh('Unit_U03_BathToilet',B+'SM_B_Bath1_Toilet3','auto',(-92.8,-1003.9),0);M.mesh('Unit_U03_PowderToilet',B+'SM_B_Bath1_Toilet3','auto',(-43.6,-2089.6),90)
 a=M.get('U03_Mirror_1');l=a.get_actor_location();a.set_actor_location(u.Vector(l.x,-1967.,l.z),False,True)   # it sat inside the wall
def s4(M):                                                  # v13: baseboards, closets, last shell leftovers
 M.mesh('U03_Shell',F+'SM_U03_Shell_v7',{'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'})
 for n in('Trim','Closet'):M.mesh('Unit_U03_'+n,F+'SM_B_U03_'+n)
def s5(M):                                                  # v14: disc lights, a light over the tub, wall and ceiling fittings
 for d in('U03_Can_','U03_CanTrim_'):
  o=M.get(d+'20');a=M.S.duplicate_actor(o,o.get_world(),u.Vector());n=d+'21';a.set_actor_label(n);a.set_folder_path(o.get_folder_path());a.set_actor_location(u.Vector(659,-1712,o.get_actor_location().z),False,True);M.by[n]=a;M.made.append(n)
 for n in[k for k in M.by if k.startswith('U03_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 for d in('U03_Can_','U03_CanTrim_'):
  for k in('01','02'):M.shift(d+k,dy=25)
 M.mesh('Unit_U03_Fittings',F+'SM_B_U03_Fittings')
def s6(M):                                                  # v15: the owner's review of v14
 M.mesh('Unit_U03_TubFiller',F+'SM_B_U03_TubFiller2')
 for n in('BarnTrack','EntryHead'):M.mesh('Unit_U03_'+n,F+'SM_B_U03_'+n)
# U02's updated furniture in U03. Position and turn stay as the owner set them, except where the updated model is bigger than the old one: (dx, dy, turn or None)
FIT={'BR1-02':(8,0,None),'BR1-05':(0,0,-90.),'BR1-06':(0,4,None),'DIN-04':(-8,11,None),'ENT-01':(0,2,None),'LIV-06':(2,-2,None),'LIV-11':(0,2,0.)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',-84.)}         # soft pieces that lie on the sofa and the ottoman
def s7(M):                                                  # v16
 S=M.S;smc=lambda a:a.static_mesh_component
 def dress(a,o):                                            # mesh, materials and shadow setting of the U02 piece; collision profile stays
  c=smc(a);q=smc(o);pr=str(c.get_collision_profile_name());ch=c.get_editor_property('lighting_channels')
  c.set_editor_property('override_materials',[]);c.set_static_mesh(q.static_mesh);[c.set_material(i,q.get_material(i)) for i in range(q.get_num_materials())];c.set_editor_property('cast_shadow',q.get_editor_property('cast_shadow'))
  if c.get_editor_property('use_default_collision'):c.set_editor_property('use_default_collision',False)
  c.set_collision_profile_name(pr)
 ids=sorted(n[6:] for n in M.by if n.startswith('F_U03_') and 'F_U02_'+n[6:] in M.by);assert len(ids)==36,len(ids)
 for k in ids:
  a=M.get('F_U03_'+k);o=M.by['F_U02_'+k];sh=smc(o).get_editor_property('cast_shadow')
  if smc(a).static_mesh!=smc(o).static_mesh:dress(a,o)
  elif smc(a).get_editor_property('cast_shadow')!=sh:smc(a).set_editor_property('cast_shadow',sh)   # same model already: do not rewrite it. Doing so made U02 load without its lamp shadows
  for i in range(smc(o).get_num_materials()):
   if smc(a).get_material(i)!=smc(o).get_material(i):print('B material',k,i);smc(a).set_material(i,smc(o).get_material(i))
  if k in FIT:x,y,r=FIT[k];l=a.get_actor_location();a.set_actor_location_and_rotation(u.Vector(l.x+x,l.y+y,l.z),u.Rotator(yaw=a.get_actor_rotation().yaw if r is None else r),False,True)
 for k,(on,r) in ON.items():
  b=M.get('F_U03_'+on);n='F_U03_'+k;a=S.spawn_actor_from_class(u.StaticMeshActor,b.get_actor_location(),u.Rotator(yaw=b.get_actor_rotation().yaw+r));a.set_actor_label(n);a.set_folder_path(b.get_folder_path());a.set_editor_property('tags',list(b.tags))
  smc(a).set_collision_profile_name('NoCollision');dress(a,M.by['F_U02_'+k]);M.by[n]=a;M.made.append(n)
 KW=u.AttachmentRule.KEEP_WORLD;DW=u.DetachmentRule.KEEP_WORLD
 for n in sorted(M.by):                                     # lamps: same place on the lamp as in U02
  if not n.startswith('L_U02_'):continue
  o=M.by[n];b=o.get_attach_parent_actor();k=n[6:]
  if n=='L_U02_LIV-13_Point':b=M.by['F_U02_LIV-13']
  if not b or 'F_U03_'+b.get_actor_label()[6:] not in M.by:continue
  f=M.get('F_U03_'+b.get_actor_label()[6:]);T=b.get_actor_transform();F_=f.get_actor_transform();loc=F_.transform_location(T.inverse_transform_location(o.get_actor_location()));yaw=f.get_actor_rotation().yaw-b.get_actor_rotation().yaw
  R=u.MathLibrary.compose_rotators(o.get_actor_rotation(),u.Rotator(yaw=yaw));m='L_U03_'+k;q=o.get_component_by_class(u.LightComponent)
  if m not in M.by:
   s=M.get('L_U03_LIV-13' if k=='LIV-13_Point' else 'L_U03_BR1-04');a=S.duplicate_actor(o if k=='LIV-13_Point' else s,o.get_world(),u.Vector());a.set_actor_label(m);a.set_folder_path(s.get_folder_path());a.detach_from_actor(DW,DW,DW)
   a.set_editor_property('tags',['B_U03' if str(t)=='B_U02' else t for t in o.tags]);c=a.get_component_by_class(u.LightComponent);c.set_editor_property('mobility',u.ComponentMobility.MOVABLE)
   for p in('intensity','attenuation_radius','source_radius','temperature','use_temperature','light_color')+(('inner_cone_angle','outer_cone_angle') if isinstance(q,u.SpotLightComponent) and isinstance(c,u.SpotLightComponent) else ()):c.set_editor_property(p,q.get_editor_property(p))
   c.set_editor_property('lighting_channels',u.LightingChannels(True,False,False));M.by[m]=a;M.made.append(m);new=True
  else:a=M.get(m);new=False
  a.set_actor_location_and_rotation(loc,R,False,True)
  if new:a.attach_to_actor(f,'',KW,KW,KW,False)
 a=M.get('L_U03_LIV-13');a.get_component_by_class(u.LightComponent).set_editor_property('visible',False);a.set_editor_property('tags',['B_U03','CullLight'])   # the orb glows all round, as in U02
def s8(M):M.mesh('Unit_U03_KitCab',F+'SM_B_U03_KitCab2')     # v17: the sink cabinet no longer fills the basin
STAGES=[s1,s2,s3,s4,s5,s6,s7,s8]
#MORE
def apply(n,first=1):
 S=u.get_editor_subsystem(u.EditorActorSubsystem);b=snap(S.get_all_level_actors());M=Map()
 for f in STAGES[first-1:n]:f(M)
 a=snap(S.get_all_level_actors());ch=sorted({v[0] for k,v in b.items() if a.get(k)!=v});assert all(own(x) for x in ch),[x for x in ch if not own(x)]
 extra=[v[0] for k,v in a.items() if k not in b];assert sorted(extra)==sorted(M.made),(extra,M.made)
 fur=[x for x in ch if x.startswith(('F_U03','L_U03'))];print('B others unchanged',sum(not own(v[0]) for v in b.values()),'| changed',len(ch),'| furniture and lamps changed',fur,'| added',M.made,'| removed',M.gone);return M
