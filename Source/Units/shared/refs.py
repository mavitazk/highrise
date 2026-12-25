"""Does everything in the project find the models it needs, and what does no version use? Changes nothing."""
import unreal as u
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True);o=u.AssetRegistryDependencyOptions(True,True,False,False,False)
P={str(d.package_name):str(d.asset_class_path.asset_name) for d in r.get_assets_by_path('/Game',True)};D={p:[str(x) for x in r.get_dependencies(p,o) or [] if str(x).startswith('/Game/')] for p in P};used=set()
for m in sorted(p for p,c in P.items() if c=='World'):
 seen={m};todo=[m]
 while todo:
  for d in D.get(todo.pop(),[]):
   if d not in seen:seen.add(d);todo.append(d)
 used|=seen;print('B version',m,'needs',len(seen)-1,'pieces')
print('B missing',{x:p for p,v in D.items() for x in v if x not in P});free=sorted(p for p in P if p not in used);print('B used by no version',len(free),'(some are loaded by name while playing: check before removing)');[print('B free',f) for f in free]
