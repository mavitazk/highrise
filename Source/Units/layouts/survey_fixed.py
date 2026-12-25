"""Unreal, changes nothing: lists the fixed pieces, doors and lamps of a finished unit (no furniture), to copy their kind and settings into a new home. -> %TEMP%/highrise/layouts/<unit>-fixed.json
ue.sh Source/Units/layouts/survey_fixed.py "-Home=L10" now"""
import unreal as u,re,os,json,traceback
try:
 H=re.search(r'-Home=(\w+)',u.SystemLibrary.get_command_line()).group(1);D=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/layouts/';R={}
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  n=a.get_actor_label();T=[str(t) for t in a.tags]
  if 'Home_'+H not in T or n.startswith('F_'):continue
  l,r,s=a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d();q=dict(cls=a.get_class().get_name(),at=[round(v,2) for v in(l.x,l.y,l.z)],rot=[round(v,2) for v in(r.roll,r.pitch,r.yaw)],scale=[round(v,3) for v in(s.x,s.y,s.z)],tags=T,folder=str(a.get_folder_path()),hidden=bool(a.get_editor_property('hidden')));p=a.get_attach_parent_actor();q['on']=p.get_actor_label() if p else None
  c=a.get_component_by_class(u.StaticMeshComponent)
  if c and c.static_mesh:b=c.static_mesh.get_bounding_box();q.update(mesh=c.static_mesh.get_path_name().split('.')[0],box=[round(v,1) for v in(b.min.x,b.max.x,b.min.y,b.max.y,b.min.z,b.max.z)],mats=[m.get_path_name().split('.')[0] if m else None for m in c.get_materials()],coll=str(c.get_collision_profile_name()),shadow=c.get_editor_property('cast_shadow'))
  c=a.get_component_by_class(u.LightComponent)
  if c:
   q['light']={}
   for k in('intensity','light_color','temperature','use_temperature','attenuation_radius','source_radius','source_width','source_height','inner_cone_angle','outer_cone_angle','cast_shadows','affect_reflection'):
    try:v=c.get_editor_property(k);q['light'][k]=v if isinstance(v,(int,float,bool)) else str(v)
    except Exception:pass
  R[n]=q
 json.dump(R,open(D+H+'-fixed.json','w'),indent=1);print('B fixed',H,len(R))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
