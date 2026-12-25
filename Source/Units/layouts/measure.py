"""Unreal, changes nothing: writes the walls, floors, windows, ceilings and doors of a finished unit to %TEMP%/highrise/layouts/<unit>.bin and .json, for compare.py. Where they really stand in the tower.
ue.sh Source/Units/layouts/measure.py "-Home=L10" now"""
import unreal as u,array,json,re,os,traceback
try:
 H=re.search(r'-Home=(\w+)',u.SystemLibrary.get_command_line()).group(1);D=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/layouts/';os.makedirs(D,exist_ok=True);C={}
 def tri(m):
  k=m.get_path_name()
  if k not in C:
   d,_=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());g=u.GeometryScript_MeshQueries
   pick=lambda r,t:[q for q in(r if isinstance(r,tuple) else(r,)) if isinstance(q,t)][0]
   V=[p.to_tuple() for p in u.GeometryScript_List.convert_vector_list_to_array(pick(g.get_all_vertex_positions(d,False),u.GeometryScriptVectorList))]
   T=[(q.x,q.y,q.z) for q in u.GeometryScript_List.convert_triangle_list_to_array(pick(g.get_all_triangle_indices(d,False),u.GeometryScriptTriangleList))]
   C[k]=(V,T,[d.get_triangle_material_id(i)[0] for i in range(len(T))],[str(s.material_slot_name) for s in m.static_materials])
  return C[k]
 f=open(D+H+'.bin','wb');I=[]
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  n=a.get_actor_label()
  if 'Home_'+H not in [str(t) for t in a.tags] or n.startswith('F_'):continue
  for i,c in enumerate(a.get_components_by_class(u.StaticMeshComponent)):
   if not c.static_mesh:continue
   V,T,M,S=tri(c.static_mesh);X=c.get_world_transform();W=[X.transform_location(u.Vector(*p)).to_tuple() for p in V]
   array.array('f',[v for p in W for v in p]).tofile(f);array.array('i',[k for t in T for k in t]).tofile(f);array.array('i',M).tofile(f)
   I.append([n,i,c.static_mesh.get_name(),len(V),len(T),S,[str(m.get_name()) if m else '' for m in c.get_materials()]]);print('B',n,i,c.static_mesh.get_name(),len(T),[round(h(p[j] for p in W),1) for j in range(3) for h in(min,max)] if W else '',S if 'Shell' in n else '')
 f.close();json.dump(I,open(D+H+'.json','w'));print('B pieces',len(I))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
