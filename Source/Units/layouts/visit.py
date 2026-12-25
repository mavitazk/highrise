"""Unreal, saves no map: visits a home in Play the way the owner does (a click on the map in the control panel), and checks it on every floor.
ue.sh Source/Units/layouts/visit.py "-Home=4704,4105 -Pics=living,bath -Floors=47,52 -Lamps=on -Doors=1" 114
-Hour=17 -Sky=2 for another hour or weather (0 clear, 1 overcast, 2 rain, 3 low clouds); -As=rain adds that to the names of the pictures.
One line per home when everything is right: arrival, floors, doors (each opens and shuts the short way round, the two of a pair together, bedrooms and dens start open), walk (a body as wide as the player through every doorway). Prints per floor what is wrong: number, home that shows, which window set shows, light or dark finish. Pictures go to %TEMP%/highrise/layouts/visit/."""
import unreal as u,re,os,sys,json,math,time,traceback
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');sys.dont_write_bytecode=True;sys.path.insert(0,H);cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,]+)'%k,cl) or [d])[-1];HOMES=arg('Home').split(',');PIC=[p for p in arg('Pics').split(',') if p]
OUT=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/layouts/visit/';os.makedirs(OUT,exist_ok=True);le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
import u02_daylight as live
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cmd=lambda c:u.SystemLibrary.execute_console_command(w,c,pc);L=u.HighriseHomesLibrary
 aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'));cmd('DisableAllScreenMessages')
 for c in('FColor','QHigh','Winter','LOn' if arg('Lamps','on')=='on' else 'LOff'):cmd('Highrise.Click '+c);yield .3
 floor=lambda:tod.get_editor_property('Floor');yield .5;cam=u.GameplayStatics.get_player_camera_manager(w,0)
 for n in HOMES:yield from one(n,w,pc,pawn,cmd,L,aa,tod,sun,floor,cam)
 print('B fixed room light',live.study.original is not None);print('B done')
def sill(J):                                                  # two close views of where the cabinets meet the window ledge
 for q in(q for ps in J['parts'].values() for q in ps if q[0]=='sillend'):
  _,x,y,t,_a,*k=q;m=-1 if k and k[0].get('mir') else 1;c,s=math.cos(math.radians(t)),math.sin(math.radians(t));g=lambda a,b:(round(x+m*a*c-b*s,1),round(y+m*a*s+b*c,1))
  return {'sill':[*g(-95,150),150,*g(8,45),80,75],'sill2':[*g(-60,175),165,*g(8,20),62,75]}
 return {}
def one(N,w,pc,pawn,cmd,L,aa,tod,sun,floor,cam):
 J=json.load(open(H+'/%s.json'%N,encoding='utf8'));V=J['views'];V.update(sill(J));FL=[int(f) for f in arg('Floors').split(',') if int(f) in J['glass']['floors']] if arg('Floors') else J['glass']['floors'];FL=FL or J['glass']['floors'][:1];BAD=[];pawn.set_actor_enable_collision(True);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_WALKING)
 cmd('Highrise.Map show %d'%FL[0]);yield .5;cmd('Highrise.Map click %d%s'%(FL[0],N[-2:]));yield .8      # open the map of that floor, press the home
 assert L.unit_at(w,pawn.get_actor_location())==N,('the map did not bring us to',N,L.unit_at(w,pawn.get_actor_location()))
 tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(float(arg('Hour','14.19')),));sun.call_method('UpdateSun');cmd('Highrise.Sky '+arg('Sky','0'));yield 1.5
 O=L.unit_origin(w,N);q=pawn.get_actor_location();print('B',N,'arrived',[round(v) for v in(q.x-O.x,q.y-O.y,q.z-O.z)],'looking',round(cam.get_camera_rotation().yaw),'floor',floor());A0=q.z-O.z
 mine=[a for a in aa if any(str(t)=='Home_'+N for t in a.tags)];vis=lambda a:any(not c.get_editor_property('hidden_in_game') for c in a.get_components_by_class(u.PrimitiveComponent))
 def shot(n):
  p=OUT+n+'.png'
  if os.path.exists(p):os.remove(p)
  cmd('r.HighResScreenshotDelay 20');cmd(f'HighResShot 1600x900 filename="{p}"');t=time.monotonic()
  while not os.path.exists(p) and time.monotonic()-t<30:yield .1
  yield .2
 if arg('Doors')=='1':                                        # open and shut every door as E does, all at once, and measure the leaves; a front door must stay shut
  DD=[(a,next(c for c in a.get_components_by_class(u.StaticMeshComponent))) for a in mine if a.get_class().get_name() in('BP_Door_C','BP_SlideDoor_C')];m=lambda a,c:(c.get_world_rotation().yaw,c.get_world_location().x-O.x,c.get_world_location().y-O.y);t=[[m(*d)] for d in DD]
  pair=lambda a:next((str(k) for k in a.tags if str(k).startswith('Pair_')),None);first={};go=[a for a,c in DD if not pair(a) or first.setdefault(pair(a),a) is a];turn=[0.]*len(DD);last=[k[0][0] for k in t]      # of a pair only one is pressed: the other has to follow
  for _ in(0,1):
   for a in go:a.call_method('Toggle')
   for _ in range(50):                                       # the whole way it turns, not only where it ends
    yield .04
    for i,(a,c) in enumerate(DD):v=c.get_world_rotation().yaw;turn[i]+=abs((v-last[i]+180)%360-180);last[i]=v
   for q_,d in zip(t,DD):q_.append(m(*d))
  import plan
  START={'%s_Door_%s'%(N,n.title()):d['starts'] for n,d in plan.Plan(N).doors().items()}
  for (a,c),k,v in zip(DD,t,turn):
   n=a.get_actor_label()
   if v>205:BAD.append((n,'turns the long way round: %d degrees there and back'%v))
   if START.get(n) and abs((k[0][0]-a.get_editor_property('ClosedYaw')+180)%360-180)<60:BAD.append((n,'should start open'))
  far=lambda p,q_:max(abs((p[0]-q_[0]+180)%360-180),math.dist(p[1:],q_[1:]))
  for (a,c),k in zip(DD,t):
   if (far(k[0],k[1])>80)==any(str(t_).startswith('Entry_') for t_ in a.tags) or far(k[0],k[2])>2:BAD.append((a.get_actor_label(),[[round(v) for v in p] for p in k]))
 if arg('Walk')=='1':                                         # a body as wide as the player goes along the paths in the plan file, with all doors open
  for a in mine:
   if a.get_class().get_name() in('BP_Door_C','BP_SlideDoor_C') and not a.get_editor_property('IsOpen'):a.call_method('Toggle')
  yield 2;cap=pawn.get_component_by_class(u.CapsuleComponent);r,h=cap.get_scaled_capsule_radius(),cap.get_scaled_capsule_half_height();z=pawn.get_actor_location().z+3
  for path in J['walk']:
   for (x0,y0),(x1,y1) in zip(path,path[1:]):
    k=u.SystemLibrary.capsule_trace_single(w,u.Vector(O.x+x0,O.y+y0,z),u.Vector(O.x+x1,O.y+y1,z),r,h-4,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[pawn],u.DrawDebugTrace.NONE,True);t=k.to_tuple() if k else None;BAD.append(('walk',x0,y0,x1,y1,t[9].get_actor_label() if t[9] else '?')) if t and t[0] else None
 e0=cam.get_camera_location().z-pawn.get_actor_location().z;pawn.set_actor_enable_collision(False)
 if PIC and arg('Arrive')=='1':yield from shot(N+'-arrive')
 pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING)
 for f in FL:
  for _ in range(12):
   if floor()==f:break
   cmd('Highrise.Map '+('up' if floor()<f else 'down'));yield .4
  yield .4;shown=[a.get_actor_label() for a in mine if '_Windows_' in a.get_actor_label() and vis(a)];others={str(t)[5:] for a in aa for t in a.tags if str(t).startswith('Home_') and str(t)!='Home_'+N and isinstance(a,u.StaticMeshActor) and vis(a)}
  num=L.home_number(w,J.get('names',['Home '+N])[0],f);light=u.MaterialLibrary.get_scalar_parameter_value(w,u.load_asset('/Game/U02Study/Theme/MPC_Theme'),'Light')>.5;cmd('Highrise.Map say')
  if floor()!=f or num!='%d%s'%(f,N[-2:]) or len(shown)!=1 or str(f) not in shown[0].split('_Windows_')[1].split('_') or light!=bool(f%2) or others or L.unit_at(w,pawn.get_actor_location())!=N:BAD.append(('floor',f,floor(),num,shown,'light' if light else 'dark',sorted(others),L.unit_at(w,pawn.get_actor_location())))
  for n in [p for p in (PIC if PIC!=['all'] else V) if p in V and (not arg('PicFloors') or str(f) in arg('PicFloors').split(','))]:      # PicFloors: ride through all floors, pictures only on these
   x,y,z,a,b,c,fov=V[n];pawn.set_actor_location(u.Vector(O.x+x,O.y+y,O.z+z-e0),False,True);pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(b-y,a-x)),pitch=math.degrees(math.atan2(c-z,math.hypot(a-x,b-y))),roll=0));cmd(f'fov {fov}');yield float(arg('Wait','3.5'));yield from shot('%s-%d-%s-%s'%(N,f,n,arg('Lamps','on')+('-'+arg('As') if arg('As') else '')))
 print('B',N,'floors',FL,'ALL RIGHT' if not BAD else 'WRONG '+' | '.join(map(str,BAD)))
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
