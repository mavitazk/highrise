"""Unreal: builds SM_L10_Shell_v1..v3 from the original L10 shell by taking out what the new parts replace. Saves no map; the original stays."""
import unreal as u,re,traceback
A=u.EditorAssetLibrary;OK=u.GeometryScriptOutcomePins.SUCCESS;F='/Game/U02Study/L10/';src=A.load_asset('/Game/Building/SM_Unit_L10_Shell_v5')
W=8
def kind(m,b,n):                                            # stage that takes this piece out; 99 stays (the unit in the mechanical closet, floor, walls, outer piers)
 x0,x1,y0,y1,z0,z1=b
 if m==10:return 99
 if m==13:return 1 if y0>-2341 and y1<-2271 else 99
 if m in(11,12):return 1
 if m==W:return 1 if x0>3814 and x1<3842 and (z1<60 or z0>240) else 99
 if y0>-2240:return 2
 return 99 if x0>3340 else 3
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
 pier=[t[0] for t in tri if t[1]==W and all(v[0]>3811.6 and -2341<v[1]<-2271.6 for v in t[2])];kill.update(pier)
 box=[t[0] for t in tri if ver>1 and t[1]==W and all(v[2]>200 and 2935.9<v[0]<3246 and -2232<v[1]<-1966.5 for v in t[2])];kill.update(box)   # old boxed-in strip over the cabinets, part of the wall piece
 for i in sorted(kill,reverse=True):dm.delete_triangle_from_mesh(i)
 name='SM_L10_Shell_v%d'%ver;path=F+name;t=A.load_asset(path) if A.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(name,F[:-1],src)
 o=u.GeometryScriptCopyMeshToAssetOptions()
 for k,v in dict(emit_transaction=False,enable_recompute_tangents=True,enable_remove_degenerates=True).items():o.set_editor_property(k,v)
 _,r=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,t,o,u.GeometryScriptMeshWriteLOD());assert r==OK
 assert t.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==src.get_editor_property('body_setup').get_editor_property('collision_trace_flag')
 assert A.save_loaded_asset(t,False);print('B shell',name,'pieces out by stage',log,'pier faces',len(pier),'strip over the cabinets',len(box),'triangles',n0,'->',dm.get_triangle_count(),'sections',t.get_num_sections(0),[str(m.material_slot_name) for m in t.static_materials])
try:[build(v) for v in(1,2,3)]
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
