"""Renders a camera move or a time-lapse as numbered pictures, offscreen, from an open map. Saves no map.
-Shot=name from shots.json: unit, floor, day (of year), lights, fps, seconds, sub (pictures averaged by the engine per frame), size, big (drawn this many times larger, at most 2048 wide), cmd=[console settings while filming], keys=[[time s, x, y, z above the unit's floor, yaw, pitch, fov, hour],...] in cm.
-Only=a:b:step renders just part of the frames, for a quick look."""
import unreal as u,os,re,json,time,traceback
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,\-/+=@:]+)',cl);return m.group(1) if m else d
N=arg('Shot');C=json.load(open(S+'/shots.json'))[N];K=C['keys'];fps=C.get('fps',20);NF=int(round((K[-1][0]-K[0][0])*fps))+1;O=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/movie/'+N+arg('As');os.makedirs(O,exist_ok=True)
def track(j):          # smooth curve through the keys that never overshoots (Fritsch-Carlson)
 t=[k[0] for k in K];y=[k[j] for k in K];n=len(t);d=[(y[i+1]-y[i])/(t[i+1]-t[i]) for i in range(n-1)];m=[C.get('ease',0)*0.]+[0. if d[i-1]*d[i]<=0 else 3*(t[i+1]-t[i-1])/((2*t[i+1]-t[i]-t[i-1])/d[i-1]+(t[i+1]+t[i]-2*t[i-1])/d[i]) for i in range(1,n-1)]+[0.]
 if j==7 and n>1:m[0],m[-1]=d[0],d[-1]
 def f(x):
  i=max(0,min(n-2,sum(x>=q for q in t)-1));h=t[i+1]-t[i];s=(x-t[i])/h;return (2*s**3-3*s*s+1)*y[i]+(s**3-2*s*s+s)*h*m[i]+(3*s*s-2*s**3)*y[i+1]+(s**3-s*s)*h*m[i+1]
 return f
F=[None]+[track(j) for j in range(1,len(K[0]))]     # an optional 9th number per key is a fixed exposure (EV), so brightness cannot jump
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name(),NF)
cam=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SceneCapture2D,u.Vector(498,-1500,3202),u.Rotator());cam.get_component_by_class(u.SceneCaptureComponent2D).set_editor_property('capture_every_frame',False)
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 L={'on':('LOn',3),'off':('LOff',4),'auto':('LAuto',2)}
 for key,i in[('FColor',5),('QHigh',31),('Winter',11)]:click(key,i);yield .4
 import u02_daylight as live
 day=C.get('day',355)
 def when(h):
  tod.call_method('SetDayOfYear',args=(day,));tod.call_method('SetTimeOfDay',args=(h,));sun.call_method('UpdateSun')
  if live.study is None or not hasattr(live.study,'beam'):return
  live.study.refresh()                                   # Unreal's own sun is a little off; correct it now, not up to 0.2 s later, or the light jumps back and forth
  g=sun.get_editor_property;m,d=g('Month'),g('Day');dst=g('UseDaylightSavingTime');t=h*3600;i=int(t)
  def at(i):o=u.SunPositionFunctionLibrary.get_sun_position(g('Latitude'),g('Longitude'),g('TimeZone'),dst,2026,m,d,i//3600,i%3600//60,i%60);return o.corrected_elevation,o.azimuth
  (e0,a0),(e1,a1)=at(i),at(i+1);k=t-i;live.study.beam=u.Rotator(pitch=180-(e0+(e1-e0)*k),yaw=a0+(a1-a0)*k+g('NorthOffset')-180,roll=180);live.study.light.set_world_rotation(live.study.beam,False,False)
 unit=C.get('unit','U02');new=unit.isdigit();O0=u.Vector(0,0,0)
 if new:                                                    # a home by number, such as 5307: through the map; x, y and z in the keys count from the starting point of that home
  u.SystemLibrary.execute_console_command(w,'Highrise.Map show %d'%C['floor']);yield .6
  u.SystemLibrary.execute_console_command(w,'Highrise.Map click %d%s'%(C['floor'],unit[-2:]));yield 2.;O0=u.HighriseHomesLibrary.unit_origin(w,unit);print('B in',u.HighriseHomesLibrary.unit_at(w,u.GameplayStatics.get_player_pawn(w,0).get_actor_location()))
 else:click(*{'U02':('U02',26),'U03':('U03',33),'L10':('L10',23)}[unit])
 yield 2.5
 for _ in range(14):
  f=tod.get_editor_property('Floor')
  if f==C.get('floor',52):break
  click(*(('FloorUp',7) if f<C.get('floor',52) else ('FloorDown',6)));yield .6
 lg=arg('Lights') or C.get('lights','off')
 if lg in('on','off'):click(*L[lg])
 if 'sky' in C:u.SystemLibrary.execute_console_command(w,'Highrise.Sky %d'%C['sky'])        # 0 clear, 1 overcast, 2 rain, 3 low clouds
 if C.get('weather')=='overcast':live.study.set_weather(True)
 if 'rain' in C and hasattr(live.study,'set_rain'):live.study.set_rain(C['rain'])
 w_lamps=[l for l in aa if isinstance(l,(u.PointLight,u.SpotLight,u.RectLight))]
 pawn=u.GameplayStatics.get_player_pawn(w,0);h=pawn.get_actor_location().z;z0=O0.z if new else 31 if unit=='L10' else 3046
 cap=next(a for a in u.GameplayStatics.get_all_actors_of_class(w,u.SceneCapture2D) if abs(a.get_actor_location().x-498)<1);cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
 W,H=C.get('size',[1920,1080]);big=float(arg('Big') or C.get('big',1));W,H=int(W*big),int(H*big);assert max(W,H)<=2048,'Unreal caps these pictures at 2048';cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR);t=u.RenderingLibrary.create_render_target2d(w,W,H,u.TextureRenderTargetFormat.RTF_RGBA8)
 t.set_editor_property('target_gamma',2.2);cc.set_editor_property('texture_target',t);cc.set_editor_property('always_persist_rendering_state',True);pp=cc.get_editor_property('post_process_settings')
 for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN,auto_exposure_speed_up=C.get('adapt',4.),auto_exposure_speed_down=C.get('adapt',4.)).items():pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
 for c in C.get('cmd',[]):u.SystemLibrary.execute_console_command(w,c)
 if arg('Smooth','1')=='1':                                # this camera leaves edges unsmoothed unless it is told to; -Smooth=0 for the old look
  cc.set_editor_property('show_flag_settings',[u.EngineShowFlagsSetting(show_flag_name=k,enabled=True) for k in('AntiAliasing','TemporalAA')])
 cc.set_editor_property('post_process_settings',pp);a,b,s=(int(q) for q in arg('Only',f'0:{NF}:1').split(':'));lh=None;T0=time.monotonic()
 for n in range(a,min(b,NF),s):
  x=K[0][0]+n/fps;q=[f(x) for f in F[1:]]
  if lh is None or abs(q[6]-lh)>1e-4:when(q[6]);lh=q[6]
  q[0]+=O0.x;q[1]+=O0.y
  if new or q[0]>20:pawn.set_actor_location(u.Vector(q[0],q[1],h),False,True)
  cap.set_actor_location_and_rotation(u.Vector(q[0],q[1],q[2]+z0),u.Rotator(yaw=q[3],pitch=q[4],roll=0),False,True);cc.fov_angle=q[5]      # set directly: set_editor_property rebuilds the camera on every change, and the room loses its bounced light
  if len(q)>7:
   for k in('auto_exposure_min_brightness','auto_exposure_max_brightness'):setattr(pp,'override_'+k,True);setattr(pp,k,q[7])
   cc.post_process_settings=pp
  if arg('Lights')=='dark':                                # no lamp at all, whatever the hour switches on (for fade.py)
   for l in w_lamps:l.set_actor_hidden_in_game(True)
   if live.study.room_lights:u.MaterialLibrary.set_scalar_parameter_value(w,live.study.room_lights,'LightLevel',0.)
  yield 0
  e=time.monotonic()+(6. if n==a else 2.5 if s>1 else 0);i=0
  while i<C.get('sub',5) or time.monotonic()<e:cc.capture_scene();i+=1;yield 0
  u.RenderingLibrary.export_render_target(w,t,O,f'{n:04d}.png')
  if '-Log' in cl:v=live.study.volume.get_editor_property('settings');print('B f',n,'h',round(q[6],3),'ev',[round(v.get_editor_property(k),2) for k in('auto_exposure_min_brightness','auto_exposure_max_brightness','auto_exposure_bias','white_temp','white_tint')],'sun',round(live.study.light.intensity,2),'elev',round(live.study.elevation(),2),'lamps',round(live.study.lamps,2),'eve',round(getattr(live.study,'eve',0),2),'dt',round(u.GameplayStatics.get_world_delta_seconds(w),3))
 print('B frames',a,b,s,'in %.0f s'%(time.monotonic()-T0),'eve',round(getattr(live.study,'eve',0),2))
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
