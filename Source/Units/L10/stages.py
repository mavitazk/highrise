"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only L10 pieces and checks that every other actor is left exactly as it was."""
import sys,importlib.util
_s=importlib.util.spec_from_file_location('u03_stages','C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
B=base.B;F='/Game/U02Study/L10/';base.Z=31.;base.own=lambda n:n.startswith(('L10_','Unit_L10_','F_L10_','L_L10_'))
SH={'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'}
def put(M,n,*a,**k):M.mesh('Unit_L10_'+n,F+'SM_B_L10_'+n,*a,like='Unit_L10_Shell',**k)
def shared(M,n,m,loc,yaw):M.mesh('Unit_L10_'+n,B+m,'auto',loc,yaw,like='Unit_L10_Shell')
def shell(M,v):M.mesh('Unit_L10_Shell',F+'SM_L10_Shell_v%d'%v,SH)
def s1(M):                                                  # v18: windows, ledge, ceilings, doors, barn track, floor and wall colours
 shell(M,1)
 for n in('Windows','Ledge','Drops','BarnTrack'):put(M,n)
 M.mesh('L10_DoorFrames',F+'SM_B_L10_DoorFrames',like='Unit_L10_Shell');M.mesh('Unit_L10_Ceiling','/Game/Building/SM_Unit_L10_Ceiling_v1',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for n in('Bath','WalkIn','WD','Coat','Bed'):M.leaf('L10_Door_'+n,'SM_B_LeafWhite')
 M.leaf('L10_Door_Entry','SM_B_LeafEntry');M.leaf('L10_Barn_WalkIn','SM_B_LeafSlide')
 for k,z in(('12',274),('16',257),('17',257)):M.shift('L10_CanTrim_'+k,z=z);M.shift('L10_Can_'+k,z=z-2.5)
def s2(M):                                                  # v19: kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(3313.,-2563.),180)
 shared(M,'Faucet','SM_B_Faucet2',(3532.4,-1996.),-90)
 for k in'123':M.shift('L10_UnderCab_'+k,z=151.)             # up to the new cabinets
def s3(M):                                                  # v20: bathroom, laundry
 shell(M,3)
 for n in('BathVanity','Mirrors','Shower','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('L10_MirrorStrips',F+'SM_B_L10_MirrorStrips',like='Unit_L10_Shell');shared(M,'BathToilet','SM_B_Bath1_Toilet3',(1982.8,-1696.8),0)
 a=M.get('L10_Mirror_1');l=a.get_actor_location();a.set_actor_location(u.Vector(3065.3,-2659.6,l.z),False,True)       # centred on the mirror, just in front of its face
def s4(M):                                                  # v21: baseboards, closets; the pine shelf goes to the staging shelf (the owner's yes)
 put(M,'Trim');put(M,'Closet');a=M.get('F_L10_BA1-02');l=a.get_actor_location();a.set_actor_location(u.Vector(*PINE,l.z),False,True)
def s5(M):                                                  # v22: disc lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('L10_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 put(M,'Fittings');[M.drop(d+'07') for d in('L10_Can_','L10_CanTrim_')]           # the video shows one light between the detector and the window, not two
 for d in('L10_CanTrim_','L10_Can_'):a=M.get(d+'17');l=a.get_actor_location();a.set_actor_location(u.Vector(3245.,-2606.,l.z),False,True)   # walk-in closet light, from the video
PINE=(3912.,-2205.)
SINKS={'Unit_U02_Bath1_Vanity':'SM_B_Bath1_Vanity3','Unit_U02_Bath2_Vanity':'SM_B_Bath2_Vanity3','Unit_U03_BathVanity':'SM_B_U03_BathVanity2','Unit_U03_PowderVanity':'SM_B_U03_PowderVanity2','Unit_L10_BathVanity':'SM_B_L10_BathVanity2'}
def s6(M):                                                  # v23: the owner's review: thin stone lip and white porcelain in all bathroom sinks (U02, U03, L10)
 for n,m in SINKS.items():M.mesh(n,F+m)
HOOKS={'Unit_L10_BathVanity':'SM_B_L10_BathVanity3','Unit_L10_BathSmall':'SM_B_L10_BathSmall2','Unit_U03_BathSmall':'SM_B_U03_BathSmall2','F_U02_BathDecor':'SM_B_BathDecor4'}
def s7(M):                                                  # v24: the owner's review: L10 counter whole and up to the wall; towel hook reshaped in L10, U03 and U02
 for n,m in HOOKS.items():M.mesh(n,F+m)
# U02's updated furniture (v25): what had to move because the updated model is bigger, (dx, dy, turn or None). fit_furniture.py reads these two lines
FIT8={'BR1-02':(0,-18,None),'LIV-01':(-7,-5,None),'LIV-06':(-4,0,None),'LIV-11':(0,0,157.),'BR1-05':(0,0,90.),'OFF-05':(0,-11,None),'OFF-06':(-2,0,None)}
ON8={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',220.)}         # soft pieces that lie on the sofa and the ottoman
def s8(M):                                                  # v25: U02's updated furniture. the owner's places kept, except FIT8. Room decor of U02 left out, as in U03
 S=M.S;smc=lambda a:a.static_mesh_component;KW=u.AttachmentRule.KEEP_WORLD
 def dress(a,o):                                            # mesh, materials and shadow setting of the U02 piece; the collision profile stays
  c=smc(a);q=smc(o);pr=str(c.get_collision_profile_name())
  c.set_editor_property('override_materials',[]);c.set_static_mesh(q.static_mesh);[c.set_material(i,q.get_material(i)) for i in range(q.get_num_materials())];c.set_editor_property('cast_shadow',q.get_editor_property('cast_shadow'))
  if c.get_editor_property('use_default_collision'):c.set_editor_property('use_default_collision',False)
  c.set_collision_profile_name(pr)
 ids=sorted(n[6:] for n in M.by if n.startswith('F_L10_') and 'F_U02_'+n[6:] in M.by);assert len(ids)==36,len(ids)
 for k in ids:
  a=M.get('F_L10_'+k);o=M.by['F_U02_'+k];sh=smc(o).get_editor_property('cast_shadow')
  if smc(a).static_mesh!=smc(o).static_mesh:dress(a,o)
  else:                                                     # same model already: never rewrite it, see U03/lamp-shadows.md
   if smc(a).get_editor_property('cast_shadow')!=sh:smc(a).set_editor_property('cast_shadow',sh)
   for i in range(smc(o).get_num_materials()):
    if smc(a).get_material(i)!=smc(o).get_material(i):smc(a).set_material(i,smc(o).get_material(i))
  if k in FIT8:x,y,r=FIT8[k];l=a.get_actor_location();a.set_actor_location_and_rotation(u.Vector(l.x+x,l.y+y,l.z),u.Rotator(yaw=a.get_actor_rotation().yaw if r is None else r),False,True)
 for k,(on,r) in ON8.items():
  b=M.get('F_L10_'+on);n='F_L10_'+k;a=S.spawn_actor_from_class(u.StaticMeshActor,b.get_actor_location(),u.Rotator(yaw=b.get_actor_rotation().yaw+r));a.set_actor_label(n);a.set_folder_path(b.get_folder_path());a.set_editor_property('tags',list(b.tags))
  smc(a).set_collision_profile_name('NoCollision');dress(a,M.by['F_U02_'+k]);M.by[n]=a;M.made.append(n)
 for n in sorted(M.by):                                     # lamps: same place on the lamp as in U02
  if not n.startswith('L_U02_') or n=='L_U02_LIV-13':continue     # that one is switched off in U02; the orb glows all round
  o=M.by[n];b=o.get_attach_parent_actor() or M.by['F_U02_LIV-13'];k=n[6:];f=M.by.get('F_L10_'+b.get_actor_label()[6:])
  if not f:continue
  T=b.get_actor_transform();loc=f.get_actor_transform().transform_location(T.inverse_transform_location(o.get_actor_location()));R=u.MathLibrary.compose_rotators(o.get_actor_rotation(),u.Rotator(yaw=f.get_actor_rotation().yaw-b.get_actor_rotation().yaw));m='L_L10_'+k;new=m not in M.by
  if new:
   s=M.get('L_L10_BR1-04');a=S.duplicate_actor(s,s.get_world(),u.Vector());a.set_actor_label(m);a.set_folder_path(s.get_folder_path());a.detach_from_actor(*[u.DetachmentRule.KEEP_WORLD]*3);a.set_editor_property('tags',['B_L10' if str(t)=='B_U02' else t for t in o.tags]);c=a.get_component_by_class(u.LightComponent);q=o.get_component_by_class(u.LightComponent);c.set_editor_property('mobility',u.ComponentMobility.MOVABLE)
   for p in('intensity','attenuation_radius','source_radius','temperature','use_temperature','light_color','inner_cone_angle','outer_cone_angle'):c.set_editor_property(p,q.get_editor_property(p))
   c.set_editor_property('lighting_channels',u.LightingChannels(True,False,False));M.by[m]=a;M.made.append(m)
  else:a=M.get(m)
  a.set_actor_location_and_rotation(loc,R,False,True)
  if new:a.attach_to_actor(f,'',KW,KW,KW,False)
DESKS=['F_U02_OFF-01','F_U03_OFF-01','F_L10_OFF-01']
def s9(M):                                                  # v26: the owner: a blank wall beside the barn door (it is a mechanical panel, not a door), and the under-desk shelf as its own piece on all three desks
 M.mesh('L10_DoorFrames',F+'SM_B_L10_DoorFrames2');M.mesh('Unit_L10_Trim',F+'SM_B_L10_Trim2')
 for n in DESKS:
  a=M.get(n);c=a.static_mesh_component;assert c.static_mesh.get_name()=='SM_B_Desk2',n
  old={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(c.static_mesh.static_materials)};k=n[:6]+'DeskShelf'
  b=M.S.duplicate_actor(a,a.get_world(),u.Vector());b.set_actor_label(k);b.set_folder_path(a.get_folder_path());b.set_editor_property('tags',list(a.tags));b.set_actor_location_and_rotation(a.get_actor_transform().transform_location(u.Vector(-15.5,-22.9,0)),a.get_actor_rotation(),False,True);M.by[k]=b;M.made.append(k)
  for x,m in((c,'SM_B_Desk3'),(b.static_mesh_component,'SM_B_DeskShelf')):
   m=u.EditorAssetLibrary.load_asset(F+m);x.set_editor_property('override_materials',[]);x.set_static_mesh(m);[x.set_material(i,old[str(q.material_slot_name)]) for i,q in enumerate(m.static_materials)]
def s10(M):                                                 # v27, on top of the v26 the owner arranged by hand: the floor vase as its own piece in all three bedrooms. Nothing moves
 for n in NIGHT:
  a=M.get(n);c=a.static_mesh_component;assert c.static_mesh.get_name()=='SM_B_Nightstand3',n
  old={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(c.static_mesh.static_materials)};k=n[:6]+'BedVase'
  b=M.S.duplicate_actor(a,a.get_world(),u.Vector());b.set_actor_label(k);b.set_folder_path(a.get_folder_path());b.set_editor_property('tags',list(a.tags));b.set_actor_location_and_rotation(a.get_actor_transform().transform_location(u.Vector(35,-9,0)),a.get_actor_rotation(),False,True);M.by[k]=b;M.made.append(k)
  for x,m in((c,'SM_B_Nightstand4'),(b.static_mesh_component,'SM_B_FloorVase')):
   m=u.EditorAssetLibrary.load_asset(F+m);x.set_editor_property('override_materials',[]);x.set_static_mesh(m);[x.set_material(i,old[str(q.material_slot_name)]) for i,q in enumerate(m.static_materials)]
def s11(M):                                                 # v28: the real desk legs (near the ends, set back) and the real chair in all three units; the owner's bookshelf 6 cm off the wall; L10 and U03 desk shelves slid out beside the leg
 for n in DESKS:
  d=M.get(n).static_mesh_component;assert d.static_mesh.get_name()=='SM_B_Desk3',n;c=M.get(n[:-1]+'2').static_mesh_component;assert c.static_mesh.get_name()=='SM_B_TaskChair2',n
  old={str(q.material_slot_name):x.get_material(i) for x in(c,d) for i,q in enumerate(x.static_mesh.static_materials)}
  for x,m in((d,'SM_B_Desk4'),(c,'SM_B_TaskChair3')):
   m=u.EditorAssetLibrary.load_asset(F+m);x.set_editor_property('override_materials',[]);x.set_static_mesh(m);[x.set_material(i,old[str(q.material_slot_name)]) for i,q in enumerate(m.static_materials)]
 for n,x,y in(('F_L10_BR1-06',0,-6),('F_L10_DeskShelf',SLIDE,0),('F_U03_DeskShelf',-SLIDE,0),('F_U03_OFF-02',0,3)):a=M.get(n);a.set_actor_location(a.get_actor_location()+u.Vector(x,y,0),False,True)
SLIDE=14.
NIGHT=['F_U02_BR1-05','F_U03_BR1-05','F_L10_BR1-05']
base.STAGES=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11]
#MORE
def apply(n,first=1):
 if n==6:base.own=lambda k:k in SINKS                       # this stage may touch the five vanities and nothing else
 if n==7:base.own=lambda k:k in SINKS or k in HOOKS        # and this one only these four pieces
 if n==9:own=base.own;base.own=lambda k:own(k) or k in DESKS or k in('F_U02_DeskShelf','F_U03_DeskShelf')   # U02 and U03: only the desk and its shelf
 if n==10:base.own=lambda k:k in NIGHT or k in('F_U02_BedVase','F_U03_BedVase','F_L10_BedVase')   # only the nightstands and their vases
 if n==11:base.own=lambda k:k in DESKS or k in[d[:-1]+'2' for d in DESKS] or k in('F_L10_BR1-06','L_L10_BR1-06','F_L10_DeskShelf','F_U03_DeskShelf')   # the desks and chairs, one bookshelf with its lamp, two desk shelves
 base.apply(n,first)
