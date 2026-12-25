"""Builds /Game/U02Study/Photo/M_Outside, the post process material the picture button uses to see what is outside: white from 60 m away, black nearer."""
import unreal as u
L=u.MaterialEditingLibrary;P='/Game/U02Study/Photo'
if u.EditorAssetLibrary.does_asset_exist(P+'/M_Outside'):u.EditorAssetLibrary.delete_asset(P+'/M_Outside')
m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_Outside',P,u.Material,u.MaterialFactoryNew())
m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
for v in('BL_REPLACING_TONEMAPPER','BL_ReplacingTonemapper'):
 if hasattr(u.BlendableLocation,v):m.set_editor_property('blendable_location',getattr(u.BlendableLocation,v));print('B loc',v);break
else:print('B locs',[x for x in dir(u.BlendableLocation) if x.startswith('BL')])
d=L.create_material_expression(m,u.MaterialExpressionSceneTexture,-700,0);d.set_editor_property('scene_texture_id',u.SceneTextureId.PPI_SCENE_DEPTH)
r=L.create_material_expression(m,u.MaterialExpressionComponentMask,-500,0)
for c,x in zip('rgba',(1,0,0,0)):r.set_editor_property(c,bool(x))
s=L.create_material_expression(m,u.MaterialExpressionSubtract,-350,0);s.set_editor_property('const_b',6000.)
t=L.create_material_expression(m,u.MaterialExpressionSaturate,-200,0)
print('B link',L.connect_material_expressions(d,'Color',r,''),L.connect_material_expressions(r,'',s,'A'),L.connect_material_expressions(s,'',t,''),L.connect_material_property(t,'',u.MaterialProperty.MP_EMISSIVE_COLOR))
L.recompile_material(m);print('B saved',u.EditorAssetLibrary.save_loaded_asset(m),m.get_path_name())
