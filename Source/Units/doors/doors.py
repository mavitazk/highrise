"""Hangs the new door leaves (plan.json, door_models.py) in every unit, frees the folding doors from their frames, turns the backwards bookshelves around and calms the lights under the kitchen cabinets.
-Import=1 loads the models. -Save=109 -From=now saves a NEW draft. Only doors, their stops, the listed shelves with their lamps, and the under-cabinet lights change; everything else is checked to be exactly as before."""
import unreal as u,os,sys,json,re,math,glob,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';H=R+'Source/Units/doors/';sys.path.insert(0,R+'Source/Units/U02');import study_swaps as w
A=u.EditorAssetLibrary;F='/Game/U02Study/Doors/';cl=u.SystemLibrary.get_command_line();P=json.load(open(H+'plan.json'))
arg=lambda k:(re.search('-'+k+r'=([\w,]+)',cl) or [0,''])[1]
SHELF=['F_%s_BR1-06'%x for x in('L01','L09','L12','L13','U05')]+['F_%s_OFF-05'%x for x in('L01','L09','L13','U05')]
def imports():
 ts=[]
 for f in sorted(glob.glob(H+'fbx/*.fbx')):
  o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=F[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
  ts.append(t)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
 for t in ts:
  m=A.load_asset(F+os.path.basename(t.filename)[:-4])
  for i,s in enumerate(m.static_materials):
   n=str(s.material_slot_name);p=w.ALIAS.get(n,w.B+n);q=A.load_asset(p);assert q,(m.get_name(),n,p);m.set_material(i,q)
  m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);A.save_loaded_asset(m,False)
 m=A.load_asset(F+'SM_B_Leaf2_White_868_R');b=m.get_bounding_box();print('B imported',len(ts),'leaf box',[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],m.get_num_triangles(0))
def box(a):
 o,e=u.SystemLibrary.get_component_bounds(a.static_mesh_component)[:2];return [o.x-e.x,o.y-e.y,o.x+e.x,o.y+e.y]
def apply():
 S=u.get_editor_subsystem(u.EditorActorSubsystem);by={a.get_actor_label():a for a in S.get_all_level_actors()};ch=set();new=[];lit=[];fold=[]
 for n,p in P['doors'].items():
  a=by[n];ch.add(n);a.set_actor_location(u.Vector(p['x'],p['y'],p['z']),False,True)
  leaf=lambda:next(c for c in a.get_components_by_class(u.StaticMeshComponent))       # every change rebuilds the door, so look its leaf up again each time
  leaf().set_editor_property('override_materials',[]);leaf().set_editor_property('relative_scale3d',u.Vector(1,1,1))
  for _ in range(3):
   if leaf().static_mesh.get_name()!=p['leaf']:leaf().set_editor_property('static_mesh',A.load_asset(F+p['leaf']))
   v=leaf().get_editor_property('relative_scale3d')
   if abs(v.x-1)+abs(v.z-1)>.001:leaf().set_editor_property('relative_scale3d',u.Vector(1,1,1))
  v=leaf().get_editor_property('relative_scale3d');assert abs(v.x-1)+abs(v.y-1)+abs(v.z-1)<.001,(n,v)
  c=next(c for c in a.get_components_by_class(u.StaticMeshComponent));l=c.get_editor_property('relative_location');assert c.static_mesh.get_name()==p['leaf'] and abs(l.x)+abs(l.y)+abs(l.z)<.01 and abs(a.get_actor_location().x-p['x'])<.01,(n,c.static_mesh.get_name(),str(l),str(a.get_actor_location()),p)
  k=n.replace('_Door','_Stop',1);s=S.spawn_actor_from_class(u.StaticMeshActor,u.Vector(p['x'],p['y'],p['z']),u.Rotator(yaw=p['yaw']));s.set_actor_label(k);s.set_folder_path(a.get_folder_path())
  sh=by.get('%s_DoorFrames'%n[:3]) or by.get('Unit_%s_DoorFrames'%n[:3]) or a;s.set_editor_property('tags',list(sh.tags));s.static_mesh_component.set_static_mesh(A.load_asset(F+p['frame']));s.static_mesh_component.set_collision_profile_name('BlockAll');new.append(k)
 for n,a in by.items():                                   # folding doors: hung a little inside the opening and a little narrower, so their thickness no longer turns into the frame (those in L06 and L12 have a 2 cm lining; L12's is a single pair, so its far edge needs room too)
  if a.get_class().get_name()!='BP_Bifold_C':continue
  y=math.radians(float(a.get_editor_property('ClosedYaw')));l=a.get_actor_location();lined=n[0]=='L';g=4.6 if lined else 2.4;e=2.3 if n=='L12_Laundry_Bifold' else 0;w2=2*.46*99.5;a.set_actor_location(u.Vector(l.x+g*math.cos(y),l.y+g*math.sin(y),l.z),False,True);a.set_actor_scale3d(u.Vector((w2-g-e)/w2,1,.99));ch.add(n);fold.append(n)
 print('B folding',len(fold),fold)
 for n in SHELF:
  a=by[n];b0=box(a);kids=[x for x in a.get_attached_actors()];L=[x for x in(by.get('L_'+n[2:]),) if x and x not in kids];cx,cy=(b0[0]+b0[2])/2,(b0[1]+b0[3])/2
  for x in[a]+L:
   l=x.get_actor_location();r=x.get_actor_rotation();x.set_actor_location_and_rotation(u.Vector(2*cx-l.x,2*cy-l.y,l.z),u.Rotator(roll=r.roll,pitch=r.pitch,yaw=r.yaw+180),False,True)
  ch|={x.get_actor_label() for x in[a]+L+kids};b1=box(a);print('B shelf',n,'moved box by',round(max(abs(p-q) for p,q in zip(b0,b1)),2),'lamps',[x.get_actor_label() for x in L+kids])
 for n,a in by.items():
  if 'UnderCab' in n and isinstance(a,u.Light):a.light_component.set_editor_property(*UC);ch.add(n);assert a.light_component.get_editor_property(UC[0])==UC[1];lit.append(n)
 print('B strips',len(lit),lit);return ch,new
UC=('affect_reflection',False)   # the long, thin, very bright strips made a round glow that jumped in the windows at night; the light they give in the kitchen stays
if __name__=='__main__':
 try:
  if arg('Import'):imports()
  if arg('Save'):
   sys.path.insert(0,R+'Source/Units/U03');import stages as b
   W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();assert W().get_name()=='Highrise',W().get_name();T='/Game/Drafts/v%d'%int(arg('Save'));assert not A.does_asset_exist(T),T
   S=u.get_editor_subsystem(u.EditorActorSubsystem);x=b.snap(S.get_all_level_actors());ch,new=apply();y=b.snap(S.get_all_level_actors())
   d={v[0] for k,v in x.items() if y.get(k)!=v};bad=sorted(d-ch);more=sorted(v[0] for k,v in y.items() if k not in x);assert not bad and more==sorted(new),(bad[:9],len(more),len(new))
   print('B changed',len(d),'added',len(new),'others exactly as before',len(x)-len(d));assert u.EditorLoadingAndSavingUtils.save_map(W(),T);print('B saved',T)
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
