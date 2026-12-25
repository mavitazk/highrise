"""Wall faces of a unit's old shell, read from the mesh: every upright face with its place, range and height. -Unit=L04 -> <unit>/checks/walls.json. Changes nothing."""
import unreal as u,sys,json,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
try:
 import unit as q
 m=u.load_asset(q.C['old_shell']);n=[str(s.material_slot_name) for s in m.static_materials];F={}
 dm,_=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
 for i in range(dm.get_triangle_count()):
  if n[dm.get_triangle_material_id(i)[0]]!='Wall_Paint':continue
  t=dm.get_triangle_indices(i);t=t[0] if isinstance(t,tuple) else t;V=[dm.get_vertex_position(v)[0].to_tuple() for v in(t.x,t.y,t.z)]
  for a in(0,1):
   c=[round(v[a],1) for v in V]
   if max(c)-min(c)<.11:
    b=[v[1-a] for v in V];z=[v[2] for v in V];F.setdefault(('xy'[a],c[0]),[]).append((round(min(b),1),round(max(b),1),round(min(z)),round(max(z))))
 out={'%s=%s'%k:sorted(set(v)) for k,v in sorted(F.items())};json.dump(out,open(q.OUT+'checks/walls.json','w'))
 for k,v in out.items():print('B wall',k,v[:9])
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
