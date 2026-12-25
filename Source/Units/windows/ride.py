"""Unreal, saves no map: rides furnished units through all their floors in Play, with the map in the control panel, and checks on every floor which windows and shell show, the number and the finish.
ue.sh Source/Units/windows/ride.py "-Units=L09,L04 [-Floors=42,44] [-Pics=liv,mbed2] [-Lamps=on|off] [-Hour=14.19]" 115
A floor is right when exactly the pieces tagged with that floor show. Pictures (places from the unit's views.json): %TEMP%/highrise/windows/ride/<unit>-<floor>-<view>-<lamps>.png. About 0.6 s per floor and 5 s per picture. -Pics=glass looks straight at every stretch of windows."""
import unreal as u,re,os,sys,json,time,traceback
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,]+)'%k,cl) or [d])[-1];J=json.load(open(H+'/../homes/homes.json',encoding='utf8'));LAMP=arg('Lamps','on')
OUT=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/windows/ride/';os.makedirs(OUT,exist_ok=True);le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
import u02_daylight as live
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play();BAD=[]
def homes(U):return {f:q[2:4] for q in J['models'][U]['plans'] for f in range(J['plans'][q]['floors'][0],J['plans'][q]['floors'][1]+1)}
def views(U):                                               # places of the unit, and glass1, glass2 ...: straight at every stretch of windows
 import math;sys.path[:0]=[H];import sets as ST;p='%s/../%s/views.json'%(H,U);V=json.load(open(p)) if os.path.exists(p) else {}
 for i,(side,_,l,W,x,y,r) in enumerate(ST.cw.WALLS[U],1):
  a=math.radians(r);b=float(arg('Back','300'));V['glass%d'%i]=[x+math.cos(a)*l/2-math.sin(a)*b,y+math.sin(a)*l/2+math.cos(a)*b,150,r-90,-3,0,95]
 return V
def run():
 yield 2.5
 w=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cmd=lambda c:u.SystemLibrary.execute_console_command(w,c,pc);L=u.HighriseHomesLibrary
 aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'));cmd('DisableAllScreenMessages')
 for c in('FColor','QHigh','Winter','LOn' if LAMP=='on' else 'LOff'):cmd('Highrise.Click '+c);yield .3
 floor=lambda:tod.get_editor_property('Floor');cam=u.GameplayStatics.get_player_camera_manager(w,0);light=u.load_asset('/Game/U02Study/Theme/MPC_Theme');vis=lambda a:any(not c.get_editor_property('hidden_in_game') for c in a.get_components_by_class(u.PrimitiveComponent));tag=lambda a:next((str(t)[7:].split('_') for t in a.tags if str(t).startswith('Floors_')),None)
 def shot(n):
  p=OUT+n+'.png'
  if os.path.exists(p):os.remove(p)
  cmd('r.HighResScreenshotDelay 20');cmd(f'HighResShot 1600x900 filename="{p}"');t=time.monotonic()
  while not os.path.exists(p) and time.monotonic()-t<30:yield .1
  yield .2
 for U in arg('Units').split(','):
  HM=homes(U);FL=[int(f) for f in arg('Floors').split(',') if int(f) in HM] if arg('Floors') else sorted(HM);mine=[a for a in aa if any(str(t)=='Home_'+U for t in a.tags)];sets=[a for a in mine if tag(a)];V=views(U) if arg('Pics') else {}
  pawn.set_actor_enable_collision(True);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_WALKING)
  cmd('Highrise.Map show %d'%FL[0]);yield .5;cmd('Highrise.Map click %d%s'%(FL[0],HM[FL[0]]));yield .8;tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(float(arg('Hour','14.19')),));sun.call_method('UpdateSun');yield .5
  O=L.unit_origin(w,U);e0=cam.get_camera_location().z-pawn.get_actor_location().z;base=pawn.get_actor_location().z-pawn.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height();pawn.set_actor_enable_collision(False);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING)
  P=[n for n in arg('Pics').split(',') if n]
  if 'glass' in P:P=[n for n in P if n!='glass']+[n for n in V if n.startswith('glass')]
  for f in FL:
   for _ in range(14):
    if floor()==f:break
    cmd('Highrise.Map '+('up' if floor()<f else 'down'));yield .15
   yield .3;shown=sorted(a.get_actor_label() for a in sets if vis(a));want=sorted(a.get_actor_label() for a in sets if str(f) in tag(a));num=L.home_number(w,J['models'][U]['names'][0],f);fin='light' if u.MaterialLibrary.get_scalar_parameter_value(w,light,'Light')>.5 else 'dark'
   ok=floor()==f and shown==want and 0<len(shown)<3 and num=='%d%s'%(f,HM[f]) and fin==('light' if f%2 else 'dark') and L.unit_at(w,pawn.get_actor_location())==U
   if not ok:BAD.append((U,f))
   print('B',U,floor(),num,fin,[s.replace('Unit_%s_'%U,'') for s in shown],'right' if ok else 'WRONG, wanted %s in %s'%(want,L.unit_at(w,pawn.get_actor_location())))
   if arg('Buttons')=='1' and f==FL[-1]:                       # the furniture buttons must not bring a hidden set back
    for b in('FHide','FPlain','FColor'):
     cmd('Highrise.Click '+b);yield .6;now=sorted(a.get_actor_label() for a in sets if vis(a));print('B',U,f,b,'right' if now==want else 'WRONG %s'%now)
     if now!=want:BAD.append((U,f,b))
   for n in P:
    if n not in V:continue
    x,y,z,a,b,c,fov=V[n];pawn.set_actor_location(u.Vector(x,y,base+z-e0),False,True);pc.set_control_rotation(u.Rotator(yaw=a,pitch=b,roll=c));cmd(f'fov {fov}');yield 3.;yield from shot('%s-%d-%s-%s'%(U,f,n,LAMP))
 print('B fixed room light',live.study.original is not None);print('B done, wrong:',BAD)
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
