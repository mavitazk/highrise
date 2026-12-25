"""Pictures of the control panel over U02, as the player sees it. Saves no map. -Out=folder in the temporary City folder. -List=day@hour@lights,... e.g. 355@14.25@auto"""
import unreal as u,os,re,time,traceback
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,\-/+=@:]+)',cl);return m.group(1) if m else d
O=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/City/'+arg('Out','panel');os.makedirs(O,exist_ok=True)
X,Y,YAW,PITCH=(float(q) for q in arg('At','770,-452,152,-6').split(','))
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for key,i in[('FColor',5),('QHigh',31),('Winter',11),('U02',26)]:click(key,i);yield .6
 for _ in range(12):
  if tod.get_editor_property('Floor')==52:break
  click('FloorUp',7);yield .6
 u.SystemLibrary.execute_console_command(w,'DisableAllScreenMessages')
 for q in u.ObjectIterator(u.TextBlock):
  if 'FPS' in str(q.get_text()):print('B fps text',q.get_path_name(),q.get_text())
 yield 1.5
 pawn=u.GameplayStatics.get_player_pawn(w,0);pc=u.GameplayStatics.get_player_controller(w,0);h=pawn.get_actor_location().z
 try:print('B view',u.WidgetLayoutLibrary.get_viewport_size(w),'visible',panel.is_visible(),[m for m in dir(panel) if 'slider' in m.lower()][:20])
 except Exception as e:print('B view?',e)
 for sl in u.ObjectIterator(u.Slider):
  if panel.get_name() in sl.get_path_name():print('B slider',sl.get_name(),sl.get_value(),sl.get_editor_property('min_value'),sl.get_editor_property('max_value'))
 pawn.set_actor_location(u.Vector(X,Y,h),False,True);pc.set_control_rotation(u.Rotator(yaw=YAW,pitch=PITCH,roll=0))
 for item in arg('List','355@14.25@auto').split(','):
  d,t,l=item.split('@');click(*{'on':('LOn',3),'off':('LOff',4),'auto':('LAuto',2)}[l])
  sl={s.get_name():s for s in u.ObjectIterator(u.Slider) if panel.get_name() in s.get_path_name()}
  tod.call_method('SetDayOfYear',args=(int(d),));tod.call_method('SetTimeOfDay',args=(float(t),));sun.call_method('UpdateSun');yield 9
  print('B sliders',{k:round(s.get_value(),3) for k,s in sl.items()})
  f=f"{O}/{item.replace('@','-')}.png";u.SystemLibrary.execute_console_command(w,f'Shot showui filename="{f}"',pc);yield 2
  print('B shot',item,os.path.exists(f),[q for q in os.listdir(O)][:6])
 print('B done')
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
