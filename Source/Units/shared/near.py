"""What lies on a line of sight: -Unit=L01 -Rays=2140/-60/200/2140/900/200,... (unit height is added) prints every visible mesh the line crosses, by reading its triangles' bounds. Saves nothing."""
import unreal as u,sys,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
try:
 import unit as q
 S=u.get_editor_subsystem(u.EditorActorSubsystem)
 for r in q.arg('Rays').split(','):
  a=[float(v) for v in r.split('/')];z=q.C['z'];p,e=u.Vector(a[0],a[1],a[2]+z),u.Vector(a[3],a[4],a[5]+z);print('B ray',r)
  for x in S.get_all_level_actors():
   for c in x.get_components_by_class(u.StaticMeshComponent):
    if not c.static_mesh:continue
    o,b,_=u.SystemLibrary.get_component_bounds(c)
    if all(min(p1,p2)<=m+h and max(p1,p2)>=m-h for p1,p2,m,h in((p.x,e.x,o.x,b.x),(p.y,e.y,o.y,b.y),(p.z,e.z,o.z,b.z))):print('B  ',x.get_actor_label(),c.get_name(),c.static_mesh.get_name(),[round(v) for v in(o.x-b.x,o.x+b.x,o.y-b.y,o.y+b.y,o.z-b.z,o.z+b.z)],type(c).__name__)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
