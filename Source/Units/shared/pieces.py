"""Every connected piece of a unit's old shell that is not wall or floor paint: slot, range, triangles. -Unit=L04 -> <unit>/checks/pieces.json. Changes nothing."""
import unreal as u,sys,json,traceback,os
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
def groups(dm):
 par={};tri=[];P={}
 def f(a):
  par.setdefault(a,a)
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 for i in range(dm.get_triangle_count()):
  m=dm.get_triangle_material_id(i)[0];q=dm.get_triangle_indices(i);q=q[0] if isinstance(q,tuple) else q;V=[]
  for v in(q.x,q.y,q.z):
   if v not in P:P[v]=dm.get_vertex_position(v)[0].to_tuple()
   V.append(P[v])
  k=[(m,)+tuple(round(c,1) for c in v) for v in V];tri.append((i,m,V,k[0]))
  for b in k[1:]:par[f(b)]=f(k[0])
 g={}
 for t in tri:g.setdefault(f(t[3]),[]).append(t)
 return tri,sorted(g.values(),key=lambda ts:ts[0][0])
def bounds(ts):vs=[v for t in ts for v in t[2]];return [h(v[j] for v in vs) for j in range(3) for h in(min,max)]
def read(src):dm,r=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());return dm
if __name__=='__main__':
 try:
  import unit as q
  src=u.load_asset(q.C['old_shell']);names=[str(s.material_slot_name) for s in src.static_materials];_,G=groups(read(src));out=[[names[ts[0][1]],[round(v,1) for v in bounds(ts)],len(ts)] for ts in G]
  os.makedirs(q.OUT+'checks',exist_ok=True);json.dump(out,open(q.OUT+'checks/pieces.json','w'))
  print('B slots',names)
  for i,(n,b,k) in enumerate(out):print('B piece',i,n,b,k)
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
