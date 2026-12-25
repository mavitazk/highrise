"""Unreal: gives furnished units their other window sets, as a new draft. Models first: models.py (Blender).
ue.sh Source/Units/windows/place.py "-Units=L09,L04 -Save=115" now     without -Save it only tries
The approved windows and shell of a unit are not touched: they get a tag with the floors they are right on (Floors_41_43_47_49). For the other floors there is a copy of the shell without its old concrete piers, and one window set per arrangement. Everything else must stay exactly as it was: that is checked."""
import unreal as u,re,os,sys,json,glob,traceback
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');sys.dont_write_bytecode=True;sys.path[:0]=[H,H+'/../U03',H+'/../U02'];import sets as ST,stages as st
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w,]+)'%k,cl) or [d])[-1];A=u.EditorAssetLibrary;S=u.get_editor_subsystem(u.EditorActorSubsystem);F='/Game/U02Study/Windows/';FBX=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/windows/fbx/'
pick=lambda r,t:[q for q in(r if isinstance(r,tuple) else(r,)) if isinstance(q,t)][0];smc=lambda a:a.get_component_by_class(u.StaticMeshComponent)
def imports(files):
 ts=[]
 for f in files:
  o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=F[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
  ts.append(t)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
def opened(a,mesh,cut):                                      # copy of a shell without the triangles that `cut` picks; the rest keeps its normals, texture places and materials
 n=mesh.get_name();p=F+n+'_NoPiers';c=smc(a)
 m=A.load_asset(p) if A.does_asset_exist(p) else A.duplicate_asset(mesh.get_path_name().split('.')[0],p);X=c.get_world_transform();g=u.GeometryScript_MeshQueries;R=u.GeometryScriptMeshReadLOD();n0=mesh.get_num_triangles(0)
 d,_=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(mesh,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),R)
 V=[X.transform_location(q).to_tuple() for q in u.GeometryScript_List.convert_vector_list_to_array(pick(g.get_all_vertex_positions(d,False),u.GeometryScriptVectorList))]
 T=[(q.x,q.y,q.z) for q in u.GeometryScript_List.convert_triangle_list_to_array(pick(g.get_all_triangle_indices(d,False),u.GeometryScriptTriangleList))];z=30.5 if V[0][2]<2000 else 3045.5
 P=[[V[k] for k in t] for t in T];slot=[str(s.material_slot_name) for s in mesh.static_materials];out,where=cut(P,z) if cut is piers else cut(P,[slot[d.get_triangle_material_id(i)[0]] for i in range(len(T))],z);L=u.GeometryScript_List.convert_array_to_index_list(out,u.GeometryScriptIndexType.TRIANGLE);u.GeometryScript_MeshEdits.delete_triangles_from_mesh(d,pick(L,u.GeometryScriptIndexList) if isinstance(L,tuple) else L)
 o=u.GeometryScriptCopyMeshToAssetOptions();o.set_editor_property('enable_recompute_normals',False);o.set_editor_property('enable_recompute_tangents',False);o.set_editor_property('replace_materials',False);o.set_editor_property('emit_transaction',False)
 u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(d,m,o,u.GeometryScriptMeshWriteLOD());m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag'));A.save_loaded_asset(m,False)
 assert [str(s.material_slot_name) for s in m.static_materials]==[str(s.material_slot_name) for s in mesh.static_materials],n
 print('B shell',m.get_name(),n0,'->',m.get_num_triangles(0),'cut',len(out),'at',[(('west','east','south','north')[k],round(a),round(b)) for k,a,b in where]);return m,len(out)
def piers(tris,z):
 """Numbers of the triangles of the old piers: boxes outside the glass, as tall as the windows, that stick out more than 6 cm. Behind some lies a slab of 3 to 4 cm on the glass line, a little wider; it goes too, but only where a pier stood, so the ends of inside walls stay."""
 out=lambda p:(-p[0],p[0]-3845,p[1],-3840-p[1]);tall=[i for i,P in enumerate(tris) if min(p[2] for p in P)-z<240 and max(p[2] for p in P)-z>62];cut=set();where=[]
 for i in tall:
  P=tris[i];m=[sum(out(p)[k] for p in P)/3 for k in range(4)];k=max(range(4),key=lambda q:m[q])
  if m[k]>.5 and max(out(p)[k] for p in P)>6:cut.add(i);a=[p[1 if k<2 else 0] for p in P];where.append((k,min(a),max(a)))
 spans=[]
 for k in range(4):                                           # join the pieces of one pier
  for a,b in sorted((a,b) for q,a,b in where if q==k):
   if spans and spans[-1][0]==k and a<spans[-1][2]+1:spans[-1][2]=max(b,spans[-1][2])
   else:spans.append([k,a,b])
 for i in tall:
  P=tris[i]
  for k,a,b in spans:
   if all(-5<out(p)[k]<1 for p in P) and all(a-4<p[1 if k<2 else 0]<b+4 for p in P):cut.add(i)
 return sorted(cut),spans
def windowsU02(tris,mats,z):
 """U02: its windows are loose parts inside the shell. Everything of glass, frame, dark edge or steel that lies wholly in the window wall goes, and the piers that stood behind its panels."""
 par={}
 def f(a):
  while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
  return a
 K=[[tuple(round(v,2) for v in p) for p in P] for P in tris]
 for k in K:
  for a in k[1:]:par[f(k[0])]=f(a)
 G={};cut=[];where=[]
 for i,k in enumerate(K):G.setdefault(f(k[0]),[]).append(i)
 for g in G.values():
  P=[p for i in g for p in K[i]];M={mats[i] for i in g};b=[h(p[j] for p in P) for j in(0,1,2) for h in(min,max)]
  if M<={'Glass','Window_Frame','Metal_Black','Appliance_Steel'} and b[4]-z>50 and b[5]-z<262 and all(p[0]<2.7 or p[1]>-4.1 for p in P):cut+=g
  elif M=={'Concrete'} and len(g)==12 and (-b[0]>33 or b[3]>12):cut+=g;where.append((0,b[2],b[3]) if -b[0]>33 else (2,b[0],b[1]))
 return sorted(cut),where
def unit(U,by,made,changed):
 G=ST.sets(U);has=[fl for fl,k in G if k is None];assert len(has)==1;has='Floors_'+'_'.join(map(str,has[0]));rest='Floors_'+'_'.join(map(str,sorted(f for fl,k in G if k is not None for f in fl)))
 sh=by['Unit_%s_Shell'%U];win=by.get('Unit_%s_Windows'%U) or sh;like=by['Unit_%s_Ledge'%U] if win==sh else win      # U02 has its windows in its shell; the ledge stands where window models belong
 assert not [1 for a in{win,sh} for t in a.tags if str(t).startswith('Floors_')],'done already'
 def copy(o,n,m,t):
  a=S.duplicate_actor(o,o.get_world(),u.Vector());a.set_actor_label(n);a.set_folder_path(o.get_folder_path());a.set_actor_location_and_rotation(o.get_actor_location(),o.get_actor_rotation(),False,True);c=smc(a)
  if m:
   mats={str(s.material_slot_name):smc(o).get_material(i) for i,s in enumerate(smc(o).static_mesh.static_materials)};mats.setdefault('Concrete',concrete)
   if win==sh and o!=sh:mats.update({q.get_name():q for q in smc(sh).get_materials() if q})
   c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
   for i,s in enumerate(m.static_materials):
    q=mats[str(s.material_slot_name)]
    if q:c.set_material(i,q)
  a.set_editor_property('tags',[x for x in o.tags]+[u.Name(t)]);made.append(n)
 sm=smc(sh);names=[str(s.material_slot_name) for s in sm.static_mesh.static_materials];concrete=next((sm.get_material(i) for i in range(len(names)) if sm.get_material(i) and sm.get_material(i).get_name()=='Concrete'),None);assert concrete,(U,names)
 m,_=opened(sh,sm.static_mesh,windowsU02 if win==sh else piers);copy(sh,'Unit_%s_Shell_NoPiers'%U,m,rest)
 for fl,k in G:
  if k is None:continue
  t='_'.join(map(str,fl));m=A.load_asset(F+'SM_B_%s_Windows_%s'%(U,t));assert m;m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);A.save_loaded_asset(m,False);copy(like,'Unit_%s_Windows_%s'%(U,t),m,'Floors_'+t)
 for a in {win,sh}:a.set_editor_property('tags',list(a.tags)+[u.Name(has)]);changed.append(a.get_actor_label())
 print('B unit',U,has,rest,[k for k in made if U in k])
try:
 UN=arg('Units').split(',');imports([f.replace('\\','/') for U in UN for f in glob.glob(FBX+'SM_B_%s_Windows_*.fbx'%U)]);W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B on',W().get_path_name())
 by={a.get_actor_label():a for a in S.get_all_level_actors()};x=st.snap(S.get_all_level_actors());made=[];changed=[]
 for U in UN:unit(U,by,made,changed)
 y=st.snap(S.get_all_level_actors());bad=[v[0] for k,v in x.items() if y.get(k)!=v];more=sorted(v[0] for k,v in y.items() if k not in x);assert set(bad)<=set(changed) and more==sorted(made),(bad[:9],len(more),len(made));print('B added',len(made),'tagged',changed,'others exactly as before',len(x)-len(changed))
 if arg('Save'):
  T='/Game/Drafts/v%d'%int(arg('Save'));assert not A.does_asset_exist(T) or arg('Again')=='1',T;assert u.EditorLoadingAndSavingUtils.save_map(W(),T);print('B saved',T)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
