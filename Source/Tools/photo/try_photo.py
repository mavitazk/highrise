"""Takes pictures with the picture button's own code, from a list of spots, in Play. Saves no map.
-Test=file.json in the scratch folder given by -Dir: [{name,spot:[x,y,z,yaw,pitch],hour,sky,lights,unit}], -Samples, -Keep=1 leaves the three shots"""
import unreal as u,os,re,json,time,math,traceback,shutil
cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,:\-/]+)',cl);return m.group(1) if m else d
S=arg('Dir')+'/';T=json.load(open(S+arg('Test')));O=S+arg('Out');os.makedirs(O,exist_ok=True)
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
import u02_daylight as live,u02_photo as ph
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=live.study.panel;click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for key,i in[('FColor',5),('QHigh',31),('Winter',11),('U02',26)]:click(key,i);yield .5
 tod.call_method('SetDayOfYear',args=(355,));pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cu='U02'
 h0=None
 for t in T:
  U=t.get('unit','U02')
  if U!=cu:
   Q=json.load(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared/%s.json'%U)) if U!='U02' else dict(button=['U02',26]);pawn.set_actor_enable_collision(True);click(*Q['button']);yield 1.5;cu=U
  want=t.get('floor',52 if U[0]=='U' else 46)
  for _ in range(14):
   f=tod.get_editor_property('Floor')
   if f==want:break
   click(*(('FloorUp',7) if f<want else ('FloorDown',6)));yield .5
  tod.call_method('SetTimeOfDay',args=(t.get('hour',14.19),));sun.call_method('UpdateSun');yield 1.
  click(*(('LOn',3) if t.get('lights')=='on' else ('LOff',4)));live.study.set_sky(t.get('sky',0));yield 1.
  h=pawn.get_actor_location().z;pawn.set_actor_enable_collision(False)
  try:pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING)
  except Exception:pass
  x,y,z,yaw,pitch=t['spot'];pawn.set_actor_location(u.Vector(x,y,h),False,True);pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch,roll=0));yield 9. if t.get('sky')==3 else 7.
  names=[k for k,_ in ph.EXACT]+['r.HighResScreenshotDelay'];a=[u.SystemLibrary.get_console_variable_string_value(k) for k in names]
  t0=time.monotonic();print('B label',ph.label(live.study),'button in the panel',bool(ph.button));ph.take(live.study,samples=int(arg('Samples',str(t.get('samples',ph.SAMPLES)))),path=f"{O}/{t['name']}.png",keep=True)
  tmp=ph.job.tmp
  while ph.job is not None:yield .2
  print('B photo',t['name'],'%.0f s'%(time.monotonic()-t0),{f:round(os.path.getmtime(tmp+'/'+f)-os.path.getmtime(tmp+'/live.png')) for f in os.listdir(tmp)},open(tmp+'/mix.log').read()[-600:].replace('\n',' | '))
  b=[u.SystemLibrary.get_console_variable_string_value(k) for k in names];print('B restored',a==b,'paused',u.GameplayStatics.is_game_paused(w),'mist',live.study.mist.is_visible())
  if arg('Keep'):
   for f in('live','mask','exact'):shutil.copyfile(f'{tmp}/{f}.png',f"{O}/{t['name']}_{f}.png")
  shutil.rmtree(tmp,ignore_errors=True);yield 1.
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
