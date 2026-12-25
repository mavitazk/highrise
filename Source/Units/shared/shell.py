"""-Only=7 builds just that version and leaves the others alone. Builds SM_<unit>_Shell_v1.. from the unit's old shell by taking out what the new parts replace. Saves no map; the original stays.
<unit>.json "out": {"1":[piece numbers as in checks/pieces.json], ...} stage by stage; "cut": {"1":[[x0,x1,y0,y1,z0,z1],...]} wall faces that lie wholly inside a box go too (room coordinates)."""
import unreal as u,sys,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
A=u.EditorAssetLibrary;OK=u.GeometryScriptOutcomePins.SUCCESS
try:
 import unit as q,pieces as P
 src=A.load_asset(q.C['old_shell']);F=q.C['assets'];names=[str(s.material_slot_name) for s in src.static_materials];dx,dy=q.C.get('at',[0,0]);wall=names.index('Wall_Paint')
 for ver in sorted({int(k) for k in list(q.C['out'])+list(q.C.get('cut',{}))}):
  if q.arg('Only') and ver!=int(q.arg('Only')):continue
  dm=P.read(src);tri,G=P.groups(dm);kill=set()
  for k,ix in q.C['out'].items():
   if int(k)<=ver:[kill.update(t[0] for t in G[i]) for i in ix]
  n1=len(kill)
  for k,bx in q.C.get('cut',{}).items():
   if int(k)<=ver:
    for b in bx:kill.update(t[0] for t in tri if t[1]==wall and all(b[0]<=v[0]+dx<=b[1] and b[2]<=v[1]+dy<=b[3] and b[4]<=v[2]<=b[5] for v in t[2]))
  n0=dm.get_triangle_count()
  for i in sorted(kill,reverse=True):dm.delete_triangle_from_mesh(i)
  name='SM_%s_Shell_v%d'%(q.U,ver);path=F+name;t=A.load_asset(path) if A.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().duplicate_asset(name,F[:-1],src)
  o=u.GeometryScriptCopyMeshToAssetOptions()
  for k,v in dict(emit_transaction=False,enable_recompute_tangents=True,enable_remove_degenerates=True).items():o.set_editor_property(k,v)
  _,r=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,t,o,u.GeometryScriptMeshWriteLOD());assert r==OK
  assert t.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==src.get_editor_property('body_setup').get_editor_property('collision_trace_flag')
  assert A.save_loaded_asset(t,False);print('B shell',name,'triangles',n0,'->',dm.get_triangle_count(),'pieces',n1,'wall faces',len(kill)-n1,'slots',len(t.static_materials))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
