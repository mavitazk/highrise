"""-Do=import : the split door frames as assets in /Game/U02Study/Frames, checked against the old models. -Do=save -From=101 -As=102 : one actor per doorway, same transform, saved as a new map."""
import unreal as u,re,json,sys,traceback
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/';T_='/Game/U02Study/Frames/';A=u.EditorAssetLibrary;S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem);E=u.get_editor_subsystem(u.EditorActorSubsystem)
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.search(r'-%s=([\w.,:/-]+)'%k,cl) or [0,d])[1];Z=json.load(open(D+'frames.json'))
def olds():                                                 # actor -> names of its split models
 R={}
 for a in E.get_all_level_actors():
  if not isinstance(a,u.StaticMeshActor) or not a.static_mesh_component.static_mesh:continue
  l=a.get_actor_label();q=re.match(r'SM_DoorFrames_(Lower|Upper)_v2$',a.static_mesh_component.static_mesh.get_name());k='SM_DoorFrame_%s_'%q.group(1) if q else 'SM_%s_'%l if re.match(r'^(Unit_\w+?|U\d\d|L\d\d)_(Trim|DoorFrames)$|^Unit_U0[25]_Fittings$',l) else None
  if k:R[a]=sorted(n for n in Z if n.startswith(k));assert R[a],l
 assert len(R)==25,len(R);return R
box=lambda m:(lambda b:[b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z])(m.get_bounding_box())
def imp():
 opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 for q,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():opt.static_mesh_import_data.set_editor_property(q,v)
 L=[];R=olds()
 for n in sorted(sum(R.values(),[])):
  t=u.AssetImportTask()
  for q,v in dict(filename=D+'fbx/%s.fbx'%n,destination_path=T_[:-1],automated=True,replace_existing=True,save=False,options=opt).items():t.set_editor_property(q,v)
  L.append(t)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(L);worst=0;total=0
 for a,N in R.items():
  o=a.static_mesh_component.static_mesh;fl=o.get_editor_property('body_setup').get_editor_property('collision_trace_flag');M={str(q.material_slot_name):o.get_material(i) for i,q in enumerate(o.static_materials)};tri=0;B=[]
  for n in N:
   m=A.load_asset(T_+n);assert m,n
   for i,q in enumerate(m.static_materials):m.set_material(i,M[str(q.material_slot_name)] if len(M)>1 else o.get_material(0))
   m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',fl);b=S.get_lod_build_settings(m,0);b.set_editor_property('max_lumen_mesh_cards',64);S.set_lod_build_settings(m,0,b);A.save_loaded_asset(m,False);tri+=m.get_num_triangles(0);B.append(box(m))
  g=[min(b[i] for b in B) for i in range(3)]+[max(b[i] for b in B) for i in range(3,6)];e=max(abs(x-y) for x,y in zip(g,box(o)));worst=max(worst,e);total+=len(N);assert tri==o.get_num_triangles(0),(a.get_actor_label(),tri);print('B new',a.get_actor_label(),len(N),'tris',tri,'box',round(e,3))
 print('B all',total,'pieces, worst box difference cm',round(worst,3))
def split():
 k=0
 for a,N in olds().items():
  c=a.static_mesh_component;ov=c.get_editor_property('override_materials');M={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(c.static_mesh.static_materials)};one=c.get_material(0) if len(M)==1 else None;prof=c.get_collision_profile_name();mob=c.get_editor_property('mobility');ce=c.get_collision_enabled()
  for i,n in enumerate(N):
   m=A.load_asset(T_+n)
   if i==0:b=a;c.set_editor_property('override_materials',[]);c.set_static_mesh(m)      # the old actor keeps its name and becomes the first piece
   else:
    b=E.spawn_actor_from_object(m,a.get_actor_location(),a.get_actor_rotation());b.set_actor_label(a.get_actor_label()+'_%02d'%(i+1));b.set_folder_path(a.get_folder_path());b.set_editor_property('tags',a.tags);q=b.static_mesh_component;q.set_collision_profile_name(prof);q.set_collision_enabled(ce);q.set_editor_property('mobility',mob);k+=1
   q=b.static_mesh_component
   for j,s_ in enumerate(m.static_materials):
    w=one or M[str(s_.material_slot_name)]
    if q.get_material(j)!=w:q.set_material(j,w)
 print('B split, new actors',k)
PAT=re.compile(r'^(?!Unit_U02_Shell$)(Unit_\w+?|U\d\d|L\d\d)_(Shell|Vents|Fittings)$')        # not U02's shell: with more stored light the walls bounce more, and the approved living room got 4.7 % brighter
def cards(n=64):                                             # big one-piece models get room for more stored light: copies, so the older maps keep theirs
 done={}
 for a in E.get_all_level_actors():
  if not isinstance(a,u.StaticMeshActor) or not PAT.match(a.get_actor_label()):continue
  c=a.static_mesh_component;m=c.static_mesh;k=m.get_name()
  if k.endswith('_c%d'%n) or k in Z:continue
  if k not in done:
   p='/Game/U02Study/Cards/%s_c%d'%(k,n);q=A.load_asset(p) if A.does_asset_exist(p) else A.duplicate_asset(m.get_path_name().split('.')[0],p)
   b=S.get_lod_build_settings(q,0);b.set_editor_property('max_lumen_mesh_cards',n);S.set_lod_build_settings(q,0,b);A.save_loaded_asset(q,False);assert q.get_num_triangles(0)==m.get_num_triangles(0) and S.get_lod_build_settings(q,0).get_editor_property('max_lumen_mesh_cards')==n;done[k]=q
  M=[c.get_material(i) for i in range(c.get_num_materials())];c.set_static_mesh(done[k]);assert M==[c.get_material(i) for i in range(c.get_num_materials())],k
  print('B cards',a.get_actor_label(),k)
def skin(do=False):                                          # one small bedroom wall that the shell stores no light for (see wall_skin.py)
 n='SM_U02_BedWallSkin'
 if do:
  opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for q,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():opt.static_mesh_import_data.set_editor_property(q,v)
  t=u.AssetImportTask()
  for q,v in dict(filename=D+'fbx/%s.fbx'%n,destination_path=T_[:-1],automated=True,replace_existing=True,save=False,options=opt).items():t.set_editor_property(q,v)
  u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);m=A.load_asset(T_+n);[m.set_material(i,A.load_asset('/Game/U02Study/B/S_U02_Putty')) for i in range(len(m.static_materials))];A.save_loaded_asset(m,False);print('B skin',m.get_num_triangles(0),[round(x,2) for x in box(m)]);return
 h=next(a for a in E.get_all_level_actors() if a.get_actor_label()=='Unit_U02_Shell');b=E.spawn_actor_from_object(A.load_asset(T_+n),h.get_actor_location(),h.get_actor_rotation());b.set_actor_label('Unit_U02_BedWallSkin');b.set_folder_path(h.get_folder_path());b.set_editor_property('tags',h.tags)
 c=b.static_mesh_component;c.set_collision_profile_name('NoCollision');c.set_editor_property('cast_shadow',False);print('B skin placed')
def save():
 le=u.get_editor_subsystem(u.LevelEditorSubsystem);P='/Game/Drafts/v';assert not A.does_asset_exist(P+arg('As')) or arg('Again')
 split()
 cards();skin()
 for v in [a for a in E.get_all_level_actors() if isinstance(a,u.PostProcessVolume) and a.get_actor_label()=='PostProcessVolume']:   # no smear on turns, and eyes that adjust in about a second
  pp=v.get_editor_property('settings')
  for q,x in dict(motion_blur_amount=0.,auto_exposure_speed_up=3.,auto_exposure_speed_down=2.).items():pp.set_editor_property('override_'+q,True);pp.set_editor_property(q,x)
  v.set_editor_property('settings',pp)
 n_=[a for a in E.get_all_level_actors() if isinstance(a,u.PostProcessVolume)]
 for v in n_:pp=v.get_editor_property('settings');print('B volume',v.get_actor_label(),'blur',pp.override_motion_blur_amount,pp.motion_blur_amount,'speed',pp.override_auto_exposure_speed_up,pp.auto_exposure_speed_up,pp.override_auto_exposure_speed_down,pp.auto_exposure_speed_down,'priority',v.priority,'unbound',v.unbound,'method',pp.override_auto_exposure_method,pp.auto_exposure_method,pp.auto_exposure_min_brightness,pp.auto_exposure_max_brightness)
 w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();ok=u.EditorLoadingAndSavingUtils.save_map(w,P+arg('As'));print('B saved',arg('As'),ok);assert ok,'map not saved'
try:dict(**{'import':imp,'save':save,'skin':lambda:skin(True)})[arg('Do')]();print('B done')
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
