"""-Unit=L04 : writes the triangles of every furniture model of the unit (old and U02's updated one, in the model's own axes), of its fixed parts (world) and its doors to checks/shapes.bin and .json for fit.py. Saves no map."""
import unreal as u,array,json,traceback,time,sys
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared');import unit as q_
K=q_.U;SH=q_.C['shell'];OWN=('Unit_%s_'%K,K+'_');O=q_.OUT+'checks/shapes';t0=time.time();C={}
def tri(m):
 if m.get_path_name() in C:return C[m.get_path_name()]
 d=u.DynamicMesh();u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,d,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
 v=u.GeometryScript_MeshQueries.get_all_vertex_positions(d,False);v=[q for q in(v if isinstance(v,tuple) else(v,)) if isinstance(q,u.GeometryScriptVectorList)][0]
 t=u.GeometryScript_MeshQueries.get_all_triangle_indices(d,False);t=[q for q in(t if isinstance(t,tuple) else(t,)) if isinstance(q,u.GeometryScriptTriangleList)][0]
 V=[p.to_tuple() for p in u.GeometryScript_List.convert_vector_list_to_array(v)];r=u.GeometryScript_List.convert_triangle_list_to_array(t);T=[k for q in r for k in(q.x,q.y,q.z)]
 C[m.get_path_name()]=(V,T);return V,T
def world(P,c):
 X=c.get_world_transform();return [X.transform_location(u.Vector(*p)).to_tuple() for p in P[0]],P[1]
def mm(P):return [round(min(p[i] for p in P[0]),1) for i in range(3)],[round(max(p[i] for p in P[0]),1) for i in range(3)]
try:
 aa=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors();by={a.get_actor_label():a for a in aa};R={};pos={};doors={}
 for n,a in by.items():
  if n.startswith('F_%s_'%K):
   R['old:'+n[6:]]=tri(a.static_mesh_component.static_mesh);o=by.get('F_U02_'+n[6:]);l=a.get_actor_location();pos[n[6:]]=[l.x,l.y,l.z,a.get_actor_rotation().yaw]
   if o:R['new:'+n[6:]]=tri(o.static_mesh_component.static_mesh);print('B new',n[6:],o.static_mesh_component.static_mesh.get_name(),mm(R['new:'+n[6:]]),'was',mm(R['old:'+n[6:]]))
   else:print('B NO U02 PIECE',n)
  elif n.startswith(OWN) and not any(k in n for k in('_Can','_Ceiling','_Drops')):
   try:doors[n]=[a.get_actor_location().x,a.get_actor_location().y,a.get_actor_rotation().yaw,float(a.get_editor_property('OpenYaw'))]
   except Exception:pass
   for i,c in enumerate(a.get_components_by_class(u.StaticMeshComponent)):
    if c.static_mesh:R['fix:%s:%d'%(n,i)]=world(tri(c.static_mesh),c)
 for k in('Textiles','OttomanThrow','DeskShelf','BedVase'):R['new:'+k]=tri(by['F_U02_'+k].static_mesh_component.static_mesh)
 print('B U02 furniture without a twin',sorted(n[6:] for n in by if n.startswith('F_U02_') and 'F_%s_'%K+n[6:] not in by))
 f=open(O+'.bin','wb');I={}
 for k,(V,T) in R.items():I[k]=[len(V),len(T)];array.array('f',[x for p in V for x in p]).tofile(f);array.array('i',T).tofile(f)
 f.close();json.dump(dict(index=I,pos=pos,doors=doors,shell=SH),open(O+'.json','w'));print('B shapes',len(R),sum(v[1]//3 for v in I.values()),'s',round(time.time()-t0,1))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
