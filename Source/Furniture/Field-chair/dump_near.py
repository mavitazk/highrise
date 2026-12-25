"""Writes the old and new chair and everything whose box comes within 6 cm of a chair, per unit, to checks/near.bin/.json for fit_near.py. Saves no map."""
import unreal as u,array,json,os,traceback
H='C:/Users/you/Documents/ChatGPT/Highrise/Source/Furniture/Field-chair/';K_=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/Field-chair/';os.makedirs(K_,exist_ok=True);C={}
def tri(m):
 k=m.get_path_name()
 if k not in C:
  d=u.DynamicMesh();u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,d,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
  v=u.GeometryScript_MeshQueries.get_all_vertex_positions(d,False);v=[q for q in(v if isinstance(v,tuple) else(v,)) if isinstance(q,u.GeometryScriptVectorList)][0]
  t=u.GeometryScript_MeshQueries.get_all_triangle_indices(d,False);t=[q for q in(t if isinstance(t,tuple) else(t,)) if isinstance(q,u.GeometryScriptTriangleList)][0]
  C[k]=([p.to_tuple() for p in u.GeometryScript_List.convert_vector_list_to_array(v)],[i for q in u.GeometryScript_List.convert_triangle_list_to_array(t) for i in(q.x,q.y,q.z)])
 return C[k]
try:
 aa=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors();I=[];f=open(K_+'near.bin','wb')
 def out(unit,name,P,X=None):
  V,T=P;V=[X.transform_location(u.Vector(*p)).to_tuple() for p in V] if X else V;I.append([unit,name,len(V),len(T)]);array.array('f',[x for p in V for x in p]).tofile(f);array.array('i',T).tofile(f)
 cs=[(a,c) for a in aa for c in a.get_components_by_class(u.StaticMeshComponent) if c.static_mesh and a.get_actor_label()[:5]!='View_']
 for a in aa:
  n=a.get_actor_label()
  if not n.endswith('_LIV-07'):continue
  k=n[2:5];c0=a.static_mesh_component;X=c0.get_world_transform();out(k,'OLD',tri(c0.static_mesh),X);out(k,'NEW',tri(u.load_asset('/Game/U02Study/B/SM_B_Field5')),X);o=a.get_actor_location();near=0
  for b,c in cs:
   if b==a:continue
   q,e,_=u.SystemLibrary.get_component_bounds(c)
   if abs(q.x-o.x)<e.x+72 and abs(q.y-o.y)<e.y+72 and q.z-e.z<o.z+97 and q.z+e.z>o.z-6 and c.static_mesh.get_num_triangles(0)<900000:out(k,b.get_actor_label()+('' if c==b.root_component else ':'+c.get_name()),tri(c.static_mesh),c.get_world_transform());near+=1
  print('B near',k,near)
 f.close();json.dump(I,open(K_+'near.json','w'))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
