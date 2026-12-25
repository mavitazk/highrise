import unreal as u
for n in('Near','Far','Traffic'):
 t=u.EditorAssetLibrary.load_asset('/Game/U02Study/Ext/T_Ext_'+n)
 print('B tex',n,{k:str(t.get_editor_property(k)) for k in('virtual_texture_streaming','srgb','compression_settings','mip_gen_settings','lod_bias','lod_group','never_stream','max_texture_size','compression_no_alpha','power_of_two_mode')},t.blueprint_get_size_x())
 r=u.RenderingLibrary.create_render_target2d(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),256,256)
