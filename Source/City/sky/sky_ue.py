"""Stage G: smaller, more varied clouds for Clear weather. Makes /Game/U02Study/F/MI_U02_CloudClear2 (a copy, the old one stays) and puts it on the sky of the open map.
-From=107 -As=108 saves a NEW map; without -As nothing is saved. The overcast sky is in u02_daylight.py (OVERCAST2)."""
import unreal as u,re,traceback
F='/Game/U02Study/F/';A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.]+)'%k,cl) or [d])[-1]
NEW=dict(Layout_CloudGlobalScale=90.,Cloud_GlobalCoverage=-.25,Cloud_GlobalDensity=.035)
try:
 W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B map',W.get_path_name())
 n=F+'MI_U02_CloudClear2'
 m=A.load_asset(n) if A.does_asset_exist(n) else A.duplicate_asset(F+'MI_U02_CloudClear',n)
 for k,v in NEW.items():L.set_material_instance_scalar_parameter_value(m,k,v)
 L.update_material_instance(m);A.save_loaded_asset(m,False);print('B sky',{k:round(L.get_material_instance_scalar_parameter_value(m,k),3) for k in NEW})
 E=u.get_editor_subsystem(u.EditorActorSubsystem);s=[a for a in E.get_all_level_actors() if a.get_component_by_class(u.VolumetricCloudComponent)];assert len(s)==1,s
 c=s[0].get_component_by_class(u.VolumetricCloudComponent);print('B before',c.get_editor_property('material').get_name());c.set_editor_property('material',m);print('B after',s[0].get_component_by_class(u.VolumetricCloudComponent).get_editor_property('material').get_name())
 if arg('As'):
  t='/Game/Drafts/v'+arg('As');assert __import__('re').fullmatch('Highrise' if arg('From')=='now' else 'v%s(_.*)?'%arg('From'),W.get_path_name().split('.')[0].rsplit('/',1)[1]) and not A.does_asset_exist(t);assert u.EditorLoadingAndSavingUtils.save_map(W,t)
  w=u.EditorLoadingAndSavingUtils.load_map(t);s=[a for a in E.get_all_level_actors() if a.get_component_by_class(u.VolumetricCloudComponent)][0];r=s.get_component_by_class(u.VolumetricCloudComponent).get_editor_property('material').get_name();print('B saved',t,'reloaded with',r);assert r=='MI_U02_CloudClear2'
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
