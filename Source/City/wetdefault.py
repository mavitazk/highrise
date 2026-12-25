"""Test helper: sets the resting value of Wet in MPC_Ext (-Wet=1 for a frame-rate run in the rain, then back to 0)."""
import unreal as u,re
A=u.EditorAssetLibrary;c=A.load_asset('/Game/U02Study/Ext/MPC_Ext');v=float(re.search(r'-Wet=([\d.]+)',u.SystemLibrary.get_command_line()).group(1));q=list(c.get_editor_property('scalar_parameters'))
for s in q:
    if str(s.get_editor_property('parameter_name'))=='Wet':s.set_editor_property('default_value',v)
c.set_editor_property('scalar_parameters',q);A.save_loaded_asset(c,False);print('B Wet',[(str(s.get_editor_property('parameter_name')),s.get_editor_property('default_value')) for s in A.load_asset('/Game/U02Study/Ext/MPC_Ext').get_editor_property('scalar_parameters')])
