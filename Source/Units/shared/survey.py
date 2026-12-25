"""Reads one unit as it is on the open map: actors, sizes, doors, lights, shell pieces. -Unit=L04. Changes and saves nothing. -> survey.json in the temporary folder"""
import sys;sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared');import unit as q0
import unreal as u,json,traceback
U=q0.U;O=q0.OUT+'survey.json';r=lambda v:[round(x,1) for x in v.to_tuple()]
try:
 S=u.get_editor_subsystem(u.EditorActorSubsystem);out=dict(actors=[],near=[])
 for a in S.get_all_level_actors():
  n=a.get_actor_label();o,e=a.get_actor_bounds(False);own=U in n or any(U in str(t) for t in a.tags)
  A=q0.C.get('area');near=bool(A) and A[0]<o.x<A[1] and A[2]<o.y<A[3] and o.z<400 and e.x<900 and e.y<900
  if not own and not near:continue
  d=dict(n=n,cls=a.get_class().get_name(),name=a.get_name(),loc=r(a.get_actor_location()),yaw=round(a.get_actor_rotation().yaw,1),scale=r(a.get_actor_scale3d()),lo=r(o-e),hi=r(o+e),folder=str(a.get_folder_path()),tags=[str(t) for t in a.tags],
   sm=[[c.static_mesh.get_path_name().split('.')[0] if c.static_mesh else None,[m.get_name() if m else None for m in c.get_materials()],str(c.get_collision_profile_name())] for c in a.get_components_by_class(u.StaticMeshComponent)],
   li=[[c.get_class().get_name(),round(c.intensity,1),c.get_editor_property('temperature')] for c in a.get_components_by_class(u.LocalLightComponent)])
  for k in('IsOpen','OpenYaw'):
   try:d[k]=a.get_editor_property(k)
   except Exception:pass
  (out['actors'] if own else out['near']).append(d)
 sh=[a for a in out['actors'] if any(m[0] and 'Shell' in m[0] for m in a['sm'])];print('B shells',[(a['n'],a['sm'][0][0]) for a in sh]);out['shell']=[]
 for q in sorted({m[0] for a in sh for m in a['sm']}):
  m=u.EditorAssetLibrary.load_asset(q);dm,_=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());par={};T=[];P={}
  def f(a):
   par.setdefault(a,a)
   while par[a]!=a:par[a]=par[par[a]];a=par[a]
   return a
  for i in range(dm.get_triangle_count()):
   k=dm.get_triangle_material_id(i)[0];t=dm.get_triangle_indices(i);t=t[0] if isinstance(t,tuple) else t;V=[]
   for v in(t.x,t.y,t.z):
    if v not in P:P[v]=dm.get_vertex_position(v)[0].to_tuple()
    V.append(P[v])
   K=[(k,)+tuple(round(c,1) for c in v) for v in V];T.append((k,V,K[0]));[par.__setitem__(f(b),f(K[0])) for b in K[1:]]
  g={}
  for t in T:g.setdefault(f(t[2]),[]).append(t)
  out['shell'].append(dict(mesh=q,slots=[str(x.material_slot_name) for x in m.static_materials],pieces=sorted([[k[0]]+[round(h(v[j] for t in ts for v in t[1]),1) for j in range(3) for h in(min,max)]+[len(ts)] for k,ts in g.items()])))
 json.dump(out,open(O,'w'),indent=0);print('B actors',len(out['actors']),'near',len(out['near']))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
