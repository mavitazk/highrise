"""Do the editor's own reflection settings come back when Play ends? Prints them before, during and after Play. Saves nothing."""
import unreal as u,time
le=u.get_editor_subsystem(u.LevelEditorSubsystem);u.EditorPythonScripting.set_keep_python_script_alive(True)
K=('r.LumenScene.Radiosity.UpdateFactor','r.LumenScene.Radiosity.HemisphereProbeResolution','r.LumenScene.Radiosity.Temporal.MaxFramesAccumulated','r.Lumen.HeightFog')
say=lambda t:print('B',t,[u.SystemLibrary.get_console_variable_string_value(k) for k in K])
def run():
 say('before');le.editor_request_begin_play();yield 8
 say('playing');le.editor_request_end_play();yield 5
 say('after')
g=run();due=0
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g)
 except StopIteration:u.unregister_slate_post_tick_callback(h);u.EditorPythonScripting.set_keep_python_script_alive(False)
h=u.register_slate_post_tick_callback(tick)
