"""Unreal: builds SM_U03_Shell_v4..v7 from the original U03 shell by taking out what the new parts replace. Saves no map; the original stays."""
import unreal as u,re,traceback
A=u.EditorAssetLibrary;OK=u.GeometryScriptOutcomePins.SUCCESS;F='/Game/U02Study/U03/';src=A.load_asset('/Game/Building/SM_Unit_U03_Shell_v3')
W,C1=7,13
def kind(m,b,n):                                            # first shell version without this piece; 99 stays
 x0,x1,y0,y1,z0,z1=b
 if m in(10,13):return 99
 if m in(11,12):return 4
 if m==W:return 4 if x1<-28 else 5 if x0>582 and x1<619 and z0>240 else 99
 if x1<619.5 and y0>-1452 and y1<-1074 and not(x0>616 and y1-y0>200):return 5
 if x0>374 and x1<551 and y0>-1684 and y1<-1638:return 5
 if 562<x0 and y1<-1640 or 645<x0 and y0>-1200 or x0>849 and y0>-1304 and y1<-1230:return 6
 return 7
def build(ver):
 dm,r=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(src,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());assert r==OK
 par={};tri=[];P={}
 def f(a):
  par.setdefault(a,a)
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 n0=dm.get_triangle_count()
 for i in range(n0):
  m=dm.get_triangle_material_id(i)[0];q=dm.get_triangle_indices(i);q=q[0] if isinstance(q,tuple) else q;V=[]
  for v in(q.x,q.y,q.z):
   if v not in P:P[v]=dm.get_vertex_position(v)[0].to_tuple()
   V.append(P[v])
  k=[(m,)+tuple(round(c,1) for c in v) for v in V];tri.append((i,m,V,k[0]))
  for b in k[1:]:par[f(b)]=f(k[0])
 g={}
 for t in tri:g.setdefault(f(t[3]),[]).append(t)
 kill=set();log={}
 for key,ts in g.items():
  vs=[v for t in ts for v in t[2]];b=[h(v[j] for v in vs) for j in range(3) for h in(min,max)];k=kind(key[0],b,len(ts))
  if k<=ver:kill.update(t[0] for t in ts);log[k]=log.get(k,0)+1
 pier=[t[0] for t in tri if t[1]==W and all(-28.4<v[0]<-16.7 and -1097.6<v[1]<-1074.1 for v in t[2])];kill.update(pier)
 for i in sorted(kill,reverse=True):dm.delete_triangle_from_mesh(i)
 name='SM_U03_Shell_v%d'%ver;path=F+name;t=A.load_asset(path) if A.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(name,F[:-1],src)
 o=u.GeometryScriptCopyMeshToAssetOptions()
 for k,v in dict(emit_transaction=False,enable_recompute_tangents=True,enable_remove_degenerates=True).items():o.set_editor_property(k,v)
 _,r=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,t,o,u.GeometryScriptMeshWriteLOD());assert r==OK
 assert t.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==src.get_editor_property('body_setup').get_editor_property('collision_trace_flag')
 assert A.save_loaded_asset(t,False);print('B shell',name,'pieces out by stage',log,'pier faces',len(pier),'triangles',n0,'->',dm.get_triangle_count(),'sections',t.get_num_sections(0),[str(m.material_slot_name) for m in t.static_materials])
try:[build(v) for v in(4,5,6,7)]
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
