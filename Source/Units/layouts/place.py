"""Unreal: brings a home made from a plan file into the apartment, as a new draft. Models first: build.py and build.py ... sets (Blender), and any missing door sizes (plan.py, missing).
ue.sh Source/Units/layouts/place.py "-Home=4709,4105 -Save=116" now     several homes at once; -Clear=1 -Again=1 makes them again in a draft that has them. Without -Save it only tries, and saves nothing on the map. -Import=0 leaves the imported models as they are.
Everything gets the tags the apartment needs: Home_<name>, B_<name>, Entry_<name> for the front door, Floors_47_49 on windows that belong to some floors only. Lamps and doors are copies of L10's. No other piece may change: that is checked."""
import unreal as u,re,os,sys,json,glob,traceback
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');sys.dont_write_bytecode=True;sys.path[:0]=[H,H+'/../U03',H+'/../U02'];import plan,study_swaps as w,stages as st
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w,]+)'%k,cl) or [d])[-1];A=u.EditorAssetLibrary;D='/Game/U02Study/Doors/';TMP=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/layouts/'
def home(n):                                                 # everything below works on this home
 global N,F,Q,J,P,O
 N=n;F='/Game/U02Study/%s/'%N;Q=plan.Plan(N);J=json.load(open(H+'/%s.json'%N,encoding='utf8'));P=J['placed'];O=(J['at']['x'],J['at']['y'],json.load(open(H+'/../homes/homes.json',encoding='utf8'))['levels'][J['at']['level']]['z'])
S=u.get_editor_subsystem(u.EditorActorSubsystem);X={'M_U02_Glass':'/Game/U02Study/C/M_U02_Glass','Floor_Wood':w.B+'S_U02_Floor','Wall_Paint':w.B+'S_U02_Putty','Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'}      # older slot names; the finished units use these
MODELS=[]
def find(n):                                                 # a material by the name of its slot
 if n not in X:
  p=w.ALIAS.get(n) or next((f+n for f in(w.B,'/Game/U02Study/C/') if A.does_asset_exist(f+n)),None)
  if not p:
   q=[str(d.package_name) for d in u.AssetRegistryHelpers.get_asset_registry().get_assets(u.ARFilter(package_paths=['/Game'],recursive_paths=True,class_paths=[u.TopLevelAssetPath('/Script/Engine','Material'),u.TopLevelAssetPath('/Script/Engine','MaterialInstanceConstant')])) if str(d.asset_name)==n and 'Test' not in str(d.package_name)];assert len(q)==1,(n,q);p=q[0]
  X[n]=p
 return X[n]
def imports(files,to):
 ts=[];E=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 for f in files:
  o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=to[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
  ts.append(t)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
 for f in files:
  m=A.load_asset(to+os.path.basename(f)[:-4]);assert m,f;b=m.get_bounding_box()
  for i,s in enumerate(m.static_materials):
   n=str(s.material_slot_name);n='S_U02_Closet' if n=='S_U02_Cabinet2' and re.search('Closet|Laundry',m.get_name()) else n      # closet systems stay dark on every floor
   m.set_material(i,A.load_asset(find(n)))
  if to==F and re.search('Walls|Ceiling|Floor$|Trim|Fittings|DoorFrames|Closet|KitCab',m.get_name()):s=E.get_lod_build_settings(m,0);s.set_editor_property('max_lumen_mesh_cards',64);E.set_lod_build_settings(m,0,s)      # room for more stored light on models that run through several rooms
  m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);A.save_loaded_asset(m,False);MODELS.append(m.get_num_triangles(0))
def leaf_of(a):return next(c for c in a.get_components_by_class(u.StaticMeshComponent))
def place():
 by={a.get_actor_label():a for a in S.get_all_level_actors()};made={};old=[n for n in by if 'Home_'+N in [str(t) for t in by[n].tags]];assert not old,('already there',old[:4])
 at=lambda x,y,z=0:u.Vector(O[0]+x,O[1]+y,O[2]+z);dirs={'L10':N}
 def tags(a,t):a.set_editor_property('tags',[u.Name(k) for k in t])
 def mesh(n,path,x=0,y=0,yaw=0,z=0,extra=(),home=True):
  m=A.load_asset(path);assert m,path;a=S.spawn_actor_from_class(u.StaticMeshActor,at(x,y,z),u.Rotator(yaw=yaw));a.set_actor_label(n);a.set_folder_path('Units/%s/%s'%(J['at']['level'].title(),N));tags(a,(['B_'+N] if home else [])+['Home_'+N,*extra])
  a.static_mesh_component.set_static_mesh(m);a.static_mesh_component.set_collision_profile_name('BlockAll');made[n]=a;return a
 def copy(src,n,loc,rot):                                     # same kind, settings and tags as L10's, with this home's name in them
  o=by[src];a=S.duplicate_actor(o,o.get_world(),u.Vector());a.set_actor_label(n);a.set_folder_path(str(o.get_folder_path()).replace('Lower/L10','%s/%s'%(J['at']['level'].title(),N)).replace('L10',N));a.set_actor_location_and_rotation(loc,rot,False,True);tags(a,[str(t).replace('L10',N) for t in o.tags]);made[n]=a;return a
 for f in sorted(glob.glob(TMP+N+'/*.fbx')):
  k=os.path.basename(f)[:-4];p=k[len('SM_B_%s_'%N):]
  if p=='Windows':continue                                   # one floor only; the sets below take its place
  mesh('Unit_%s_%s'%(N,p),F+k,extra=('Floors_'+p[8:],) if p.startswith('Windows_') else ())
 for n,(p,x,y,yaw) in P['models'].items():mesh('Unit_%s_%s'%(N,n),'/Game/U02Study/'+p,x,y,yaw)
 for n,d in Q.doors().items():
  a=copy('L10_Door_Entry' if d['spec']['entry'] else 'L10_Door_Bath','%s_Door_%s'%(N,n.title()),at(d['x'],d['y']),u.Rotator(yaw=d['yaw']));a.set_editor_property('ClosedYaw',float(d['yaw']));a.set_editor_property('OpenYaw',float(d['open']));k='SM_B_Leaf2_'+d['leaf'];leaf_of(a).set_editor_property('override_materials',[])
  if leaf_of(a).static_mesh.get_name()!=k:leaf_of(a).set_editor_property('static_mesh',A.load_asset(D+k))
  a.set_editor_property('IsOpen',bool(d['starts']) or d['spec']['entry'])                    # bedrooms and dens start open, as in the furnished homes; a front door is shut by the code
  if d['pair']:tags(a,[str(t) for t in a.tags]+['Pair_%s_%s'%(N,d['pair'].replace(' ','_'))])      # two doors that move as one
  a.set_actor_location_and_rotation(at(d['x'],d['y']),u.Rotator(yaw=d['yaw']),False,True);l=leaf_of(a);v=l.get_editor_property('relative_scale3d');r=l.get_editor_property('relative_location');assert l.static_mesh.get_name()==k and abs(v.x-1)+abs(v.z-1)<.001 and abs(r.x)+abs(r.y)<.01,(n,l.static_mesh.get_name(),str(v),str(r))
  mesh('%s_Stop_%s'%(N,n.title()),D+'SM_B_DoorStop_'+d['frame'],d['x'],d['y'],d['yaw'])
 for n,(x,y,yaw) in P['slide'].items():
  a=copy('L10_Barn_WalkIn','%s_Barn_%s'%(N,n.title()),at(x,y),u.Rotator(yaw=yaw));g={}
  for k in('SlideDistance','Slide','OpenDistance','SlideDir','Direction','Distance','ClosedYaw','ClosedLoc','OpenOffset','SlideOffset','IsOpen'):
   try:g[k]=str(a.get_editor_property(k))
   except Exception:pass
  print('B slide',n,g)
 for i,(x,y,z) in enumerate(P['cans'],1):
  t=mesh('%s_CanTrim_%02d'%(N,i),'/Game/U02Study/B/SM_B_DiscLight',x,y,0,z,('CanTrim',),False);t.set_folder_path('Lighting/Unit_%s/Cans'%N);l=copy('L10_Can_01','%s_Can_%02d'%(N,i),at(x,y,z-3),u.Rotator(pitch=-90));K=u.AttachmentRule.KEEP_WORLD;l.attach_to_actor(t,'',K,K,K,False)
 for i,(x,y,yaw,n) in enumerate(P['undercab'],1):copy('L10_UnderCab_1','%s_UnderCab_%d'%(N,i),at(x,y,151),u.Rotator(pitch=-90,yaw=yaw)).light_component.set_editor_property('source_height',float(n))
 for i,(x,y,yaw,n) in enumerate(P['mirror'],1):copy('L10_Mirror_1','%s_Mirror_%d'%(N,i),at(x,y,155),u.Rotator(yaw=yaw)).light_component.set_editor_property('source_width',float(n))
 for src,x,y,*size in P.get('shade',()):                             # dims the view when a room is set brighter
  o=by[src];a=copy(src,'View_Shade_'+N+('' if 'View_Shade_'+N not in made else '_2'),at(x,y,o.get_actor_location().z-31 if o.get_actor_location().z<3000 else o.get_actor_location().z-3046),o.get_actor_rotation());tags(a,['B_'+N,'Home_'+N]);a.set_folder_path('Units/%s/%s'%(J['at']['level'].title(),N))
  if size:a.set_actor_scale3d(u.Vector(*size[0],1))
 return made
try:
 W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B on',W().get_path_name());x=st.snap(S.get_all_level_actors());every={}
 if arg('Clear')=='1':                                        # makes a home again that this draft already has
  gone=[a for a in S.get_all_level_actors() if {str(t) for t in a.tags}&{k+n for n in arg('Home').split(',') for k in('Home_','B_')} or str(a.get_folder_path()) in ['Lighting/Unit_%s/Cans'%n for n in arg('Home').split(',')]];print('B taken out',len(gone));[S.destroy_actor(a) for a in gone];x=st.snap(S.get_all_level_actors())
 for n in arg('Home').split(','):
  home(n);fx=sorted(f for f in glob.glob(TMP+N+'/*.fbx') if not f.endswith('_Windows.fbx'))
  if arg('Import','1')=='1':
   imports([f.replace('\\','/') for f in fx],F);more=[d for d in Q.doors().values()];fr=sorted({H+'/../doors/fbx/SM_B_DoorStop_%s.fbx'%d['frame'] for d in more if not A.does_asset_exist(D+'SM_B_DoorStop_'+d['frame'])}|{H+'/../doors/fbx/SM_B_Leaf2_%s.fbx'%d['leaf'] for d in more if not A.does_asset_exist(D+'SM_B_Leaf2_'+d['leaf'])})
   if fr:imports(fr,D)
  m=place();every.update(m);print('B',N,'has',len(m),'pieces, models',len(MODELS),'triangles',sum(MODELS));MODELS.clear()
 print('B materials that are not from U02:',{k:v for k,v in X.items() if not v.startswith(w.B)})
 y=st.snap(S.get_all_level_actors())
 bad=[v[0] for k,v in x.items() if y.get(k)!=v];more=sorted(v[0] for k,v in y.items() if k not in x);assert not bad and more==sorted(every),(bad[:9],len(more),len(every));print('B added',len(every),'others exactly as before',len(x))
 if arg('Save'):
  T='/Game/Drafts/v%d'%int(arg('Save'));assert not A.does_asset_exist(T) or arg('Again')=='1',T;assert u.EditorLoadingAndSavingUtils.save_map(W(),T);print('B saved',T)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
