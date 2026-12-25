"""Pictures of the homes for the GitHub page, all in one Play. Saves no map. Which ones: page.json (home, floor, camera x y z, target x y z, angle of view, hour, lamps, panel). -Only=name,name -Out=folder in the temporary City folder"""
import unreal as u,os,re,json,time,math,traceback
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,]+)'%k,cl) or [d])[-1]
O=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/City/'+arg('Out','page');os.makedirs(O,exist_ok=True);P=json.load(open(S+'/page.json',encoding='utf8'));only=[q for q in arg('Only').split(',') if q]
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cmd=lambda c:u.SystemLibrary.execute_console_command(w,c,pc);L=u.HighriseHomesLibrary;cam=u.GameplayStatics.get_player_camera_manager(w,0)
 aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'));cmd('DisableAllScreenMessages')
 for c in('FColor','QHigh','Winter'):cmd('Highrise.Click '+c);yield .3
 for n,q in P.items():
  if only and n not in only:continue
  f=q['floor'];cmd('Highrise.Click '+dict(on='LOn',off='LOff',auto='LAuto')[q.get('lamps','on')]);cmd('Highrise.Map show %d'%f);yield .5;cmd('Highrise.Map click %d%s'%(f,q['home'][-2:]));yield 1.2
  o=L.unit_origin(w,q['home']);pawn.set_actor_enable_collision(False);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING);e=cam.get_camera_location().z-pawn.get_actor_location().z
  tod.call_method('SetDayOfYear',args=(q.get('day',355),));tod.call_method('SetTimeOfDay',args=(q.get('hour',14.19),));sun.call_method('UpdateSun');x,y,z,a,b,c=q['at'];d=math.hypot(a-x,b-y)
  pawn.set_actor_location(u.Vector(o.x+x,o.y+y,o.z+z-e),False,True);pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(b-y,a-x)),pitch=math.degrees(math.atan2(c-z,d)),roll=0));cmd('fov %g'%q.get('fov',85));yield 7
  p=f'{O}/{n}.png'
  if os.path.exists(p):os.remove(p)
  if q.get('panel'):cmd(f'Shot showui filename="{p}"')
  else:cmd('r.HighResScreenshotDelay 30');cmd(f'HighResShot 2048x1152 filename="{p}"')
  t=time.monotonic()
  while not os.path.exists(p) and time.monotonic()-t<30:yield .1
  yield .5;print('B shot',n,L.unit_at(w,cam.get_camera_location()),os.path.exists(p))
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
