"""Looks for parts that are built inside out: closed pieces whose faces point inward. Reads only.
Do not trust it alone: it called the four magazine files of SM_B_BedShelf2 inside out, and they are right. Look at a picture first.
-Out=file.json: {mesh path: {n: pieces, bad: [[piece, triangles, volume, box]], cavity: [...], open: n}}. -Only=regex on the mesh name."""
import unreal as u,re,json,time
cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.findall('-'+k+r'=([^\s"]+)',cl);return m[-1] if m else d
A=u.GeometryScript_AssetUtils;D=u.GeometryScript_MeshDecomposition;Q=u.GeometryScript_MeshQueries;N=u.GeometryScript_Normals
def dyn(m):
 d=u.DynamicMesh();r=A.copy_mesh_from_static_mesh(m,d,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD());return d
def parts(d):
 r=D.split_mesh_by_components(d,u.DynamicMeshPool());r=r if isinstance(r,(list,tuple)) else [r]
 return next(list(x) for x in r if isinstance(x,u.Array) or isinstance(x,list))
def box(p):b=Q.get_mesh_bounding_box(p);return b.min,b.max
def judge(P):
 """(inside out, cavities, open) as lists of piece numbers"""
 V=[];B=[]
 for p in P:
  va=Q.get_mesh_volume_area(p);va=[x for x in va if isinstance(x,float)] if isinstance(va,(tuple,list)) else [va];V.append((va[-1],Q.get_is_closed_mesh(p)));B.append(box(p))
 bad=[];cav=[];op=[]
 for i,(v,c) in enumerate(V):
  if not c:op.append(i);continue
  if v>-1e-4:continue
  a,b=B[i];inside=any(j!=i and V[j][0]>0 and B[j][0].x<=a.x+.01 and B[j][0].y<=a.y+.01 and B[j][0].z<=a.z+.01 and B[j][1].x>=b.x-.01 and B[j][1].y>=b.y-.01 and B[j][1].z>=b.z-.01 and V[j][1] for j in range(len(P)))
  (cav if inside else bad).append(i)
 return bad,cav,op,V,B
if __name__=='__main__' and arg('Out'):
 aa=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors();use={}
 for a in aa:
  for c in a.get_components_by_class(u.StaticMeshComponent):
   m=c.static_mesh
   if m and not a.get_actor_label().startswith(('City_','Ext_','View_')):use.setdefault(m.get_path_name(),[m,[]])[1].append(a.get_actor_label())
 R={};t0=time.monotonic();print('B meshes',len(use))
 for k,(m,l) in sorted(use.items(),key=lambda x:x[1][0].get_num_triangles(0)):
  if arg('Only') and not re.search(arg('Only'),k):continue
  if m.get_num_triangles(0)>int(arg('Max','400000')) or time.monotonic()-t0>float(arg('Time','400')):print('B skipped',k,m.get_num_triangles(0));continue
  try:
   t=time.monotonic();P=parts(dyn(m));bad,cav,op,V,B=judge(P);f=lambda L:[[i,Q.get_num_triangle_i_ds(P[i]) if hasattr(Q,'get_num_triangle_i_ds') else P[i].get_triangle_count(),round(V[i][0],1),[round(x,1) for x in (*B[i][0].to_tuple(),*B[i][1].to_tuple())]] for i in L]
   R[k]=dict(n=len(P),tris=m.get_num_triangles(0),bad=f(bad),cavity=f(cav),open=len(op),actors=l[:4],uses=len(l),sec=round(time.monotonic()-t,2))
   if bad:print('B',m.get_name(),'pieces',len(P),'inside out',len(bad),'triangles',sum(x[1] for x in R[k]['bad']),'cavities',len(cav),'open',len(op),l[:2],len(l))
  except Exception as e:print('B fail',k,str(e)[:200])
 json.dump(R,open(arg('Out'),'w'),indent=1);print('B done',len(R),'slowest',sorted(((v['sec'],k[-30:]) for k,v in R.items()),reverse=True)[:5])
