"""Writes down what the light does in every room, at many hours and in all weather (Highrise.Check), in Play. Saves no map. light.sh runs it.
-To=folder  -By=python,compiled : python is the approved light of Play, compiled the light of the app. Run with -UseFixedTimeStep -FPS=10, so each picture counts as a tenth of a second and rooms settle quickly."""
import unreal as u,os,re,time,traceback
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,:/-]+)'%k,cl) or [d])[-1]
S=arg('To')+'/';os.makedirs(S,exist_ok=True)
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
import u02_daylight as live
u.EditorPythonScripting.set_keep_python_script_alive(True)
def run():
 for by in arg('By','python,compiled').split(','):
  live.next_check=0 if by=='python' else 1e18;live.study=None if by!='python' else live.study
  u.SystemLibrary.execute_console_command(None,'Highrise.Light %d'%(2*(by!='python')));u.SystemLibrary.execute_console_command(None,'r.ScreenPercentage 25')
  f=S+by+'.txt'
  if os.path.exists(f):os.remove(f)
  yield 1;le.editor_request_begin_play();yield 3
  u.SystemLibrary.execute_console_command(ed.get_game_world(),'Highrise.Check '+f);t=time.monotonic();sky=0
  while not os.path.exists(f) and time.monotonic()-t<420:
   s=live.study
   if by=='python' and s is not None and u.SystemLibrary.is_valid(s.panel):
    want=u.SystemLibrary.get_console_variable_int_value('Highrise.CheckSky')
    if want!=sky:s.set_sky(want);sky=want
    s.refresh();s.clean_sky(.1);s.follow(.1);s.soft_light(.1);s.ease_mist(.1);s.shade_view();s.evening();s.low_clouds(.1)
   yield 0
  print('B',by,'seconds',round(time.monotonic()-t));le.editor_request_end_play();yield 2
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
