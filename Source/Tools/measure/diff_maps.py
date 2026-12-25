"""Lists everything that differs between two maps: pieces added, gone, moved, other model or other material. Saves nothing. -From=104 -As=now"""
import unreal as u,re,traceback,collections
cl=u.SystemLibrary.get_command_line();arg=lambda k:re.search('-'+k+r'=(\w+)',cl).group(1)
def where(n):return '/Game/Highrise' if n=='now' else next(str(d.package_name) for f in('/Game/Drafts','/Game/History') for d in u.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(f) if re.fullmatch('v%s(_.*)?'%n,str(d.asset_name)))
def read(n):
 assert u.EditorLoadingAndSavingUtils.load_map(where(n));r={}
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  t=a.get_actor_transform();v=[tuple(round(x,2) for x in(*t.translation.to_tuple(),*t.rotation.rotator().to_tuple(),*t.scale3d.to_tuple())),a.is_hidden_ed() if hasattr(a,'is_hidden_ed') else 0];m=[]
  for c in a.get_components_by_class(u.StaticMeshComponent):
   m.append((c.get_name(),c.static_mesh.get_name() if c.static_mesh else None,tuple(c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials()))))
  r[a.get_name()]=(a.get_actor_label(),v,sorted(m,key=str))
 return r
try:
 A,B=read(arg('From')),read(arg('As'));print('B pieces',len(A),len(B),'added',[B[k][0] for k in B if k not in A],'gone',[A[k][0] for k in A if k not in B])
 K=[k for k in A if k in B];print('B moved',[(A[k][0],A[k][1],B[k][1]) for k in K if A[k][1]!=B[k][1]]);C=collections.Counter()
 for k in K:
  a={x[0]:x for x in A[k][2]};b={x[0]:x for x in B[k][2]}
  for q in a.keys()|b.keys():
   x,y=a.get(q),b.get(q)
   if x==y:continue
   if not x or not y or x[1]!=y[1]:C['model %s > %s'%(x and x[1],y and y[1])]+=1
   else:
    for m,n in zip(x[2],y[2]):
     if m!=n:C['material on %s: %s > %s'%(x[1],m,n)]+=1
 for k,v in sorted(C.items()):print('B change',v,k)
 print('B done')
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
