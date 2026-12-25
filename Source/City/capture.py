"""Offscreen Play pictures of the view from all units in one run. Saves no map.
-List=@U02,f52,h14.25,wclear,loff,corner,...  items: @U02 @U03 @L10 unit | f41 floor | h16.75 hour, 21 December | wclear wovercast wrain wlow | lon loff room lights | =tag | a view from views.json (heights above that unit's floor)
-Tag= -Out=folder in the temporary City folder -Settle=seconds before each picture. -Swaps=file.json: {"Actor label":{"mats":{"slot":"/Game/.."},"mesh":".."}} previewed, never saved. -Set=file.json adds {"material":{"scalar":value}} tests."""
import unreal as u,os,re,json,time,traceback
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,\-/+=@:]+)',cl);return m.group(1) if m else d
O=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/City/'+arg('Out','now');V=json.load(open(S+'/views.json'));os.makedirs(O,exist_ok=True);A=u.EditorAssetLibrary
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
if arg('Swaps'):
 import sys;sys.path.insert(0,S);import swaps;swaps.apply(S+'/'+arg('Swaps'))
cam=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SceneCapture2D,u.Vector(498,-1500,3202),u.Rotator())
cam.get_component_by_class(u.SceneCaptureComponent2D).set_editor_property('capture_every_frame',False)
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tag=arg('Tag','v28');unit='U02'
 tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for key,i in[('FColor',5),('QHigh',31),('Winter',11),('LOff',4)]+{'plain':[('FPlain',18)],'hide':[('FHide',30)]}.get(arg('Mode'),[]):click(key,i);yield .4
 def when(h):tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(h,));sun.call_method('UpdateSun')
 hour=14.25;when(hour);yield .6
 import u02_daylight as live
 pawn=u.GameplayStatics.get_player_pawn(w,0)
 cap=next(a for a in u.GameplayStatics.get_all_actors_of_class(w,u.SceneCapture2D) if abs(a.get_actor_location().x-498)<1);cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
 cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR);t=u.RenderingLibrary.create_render_target2d(w,1280,720,u.TextureRenderTargetFormat.RTF_RGBA8)
 t.set_editor_property('target_gamma',2.2);cc.set_editor_property('texture_target',t);cc.set_editor_property('always_persist_rendering_state',True)
 pp=cc.get_editor_property('post_process_settings')
 for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN).items():pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
 cc.set_editor_property('post_process_settings',pp);h=pawn.get_actor_location().z
 for n in arg('List').split(','):
  if n=='probe':
   for q in('LightsOn','LightLevel','Lights','LightMode','LightsMode','Night','NightAmount'):
    try:print('B prop',q,tod.get_editor_property(q))
    except Exception:pass
   for nm in('can',):
    c=getattr(live.study,nm);print('B can',c.get_editor_property('intensity'),c.is_visible(),c.get_owner().is_hidden_ed() if hasattr(c.get_owner(),'is_hidden_ed') else '')
   print('B mpc',u.MaterialLibrary.get_scalar_parameter_value(w,next(m for m in u.ObjectIterator(u.MaterialParameterCollection) if m.get_name()=='MPC_Lights'),'Night'),[str(p.get_editor_property('parameter_name')) for p in next(m for m in u.ObjectIterator(u.MaterialParameterCollection) if m.get_name()=='MPC_Lights').get_editor_property('scalar_parameters')]);continue
  if n[0]=='=':tag=n[1:];continue
  if n[0]=='@':
   unit=n[1:];click(*{'U02':('U02',26),'U03':('U03',33),'L10':('L10',23)}[unit]);yield 2.5;h=pawn.get_actor_location().z;when(hour);yield .6;continue
  if re.fullmatch(r'f\d\d',n):
   for _ in range(14):
    f=tod.get_editor_property('Floor')
    if f==int(n[1:]):break
    click(*(('FloorUp',7) if f<int(n[1:]) else ('FloorDown',6)));yield .6
   assert tod.get_editor_property('Floor')==int(n[1:]),(n,tod.get_editor_property('Floor'));yield .5;h=pawn.get_actor_location().z;continue
  if re.fullmatch(r'h[\d.]+',n):hour=float(n[1:]);when(hour);yield 1.5;continue
  if n in('wclear','wovercast','wrain','wlow'):live.study.set_sky(('wclear','wovercast','wrain','wlow').index(n)) if hasattr(live.study,'set_sky') else live.study.set_weather(n=='wovercast');yield 6 if n=='wlow' else 1.5;continue
  if n[:2]=='p:':              # p:SunK=.4 tries a value of the low clouds' material
   q,x=n[2:].split('=');live.study.puff.set_scalar_parameter_value(q,float(x));continue
  if n[:2]=='k:':(setattr(live,'DUSK_GLOW',float(n[2:])) if '/' not in n else setattr(live,'DUSK_SKY',tuple(float(q) for q in n[2:].split('/'))));live.study.eve=-1.;yield 1;continue      # try a dusk sky colour
  if n in('lon','loff'):click(*(('LOn',3) if n=='lon' else ('LOff',4)));yield 1;continue
  x,y,z,yaw,pitch,roll,fov=V[n];z0=31 if h<2000 else 3046
  pawn.set_actor_location(u.Vector(x,y,h),False,True);cap.set_actor_location_and_rotation(u.Vector(x,y,z+z0),u.Rotator(yaw=yaw,pitch=pitch,roll=roll),False,True);cc.set_editor_property('fov_angle',fov)
  e=time.monotonic()+float(arg('Settle','7'))
  while time.monotonic()<e:cc.capture_scene();yield 0
  u.RenderingLibrary.export_render_target(w,t,O,f'{tag}-{n}.png')
  print('B pic',f'{tag}-{n}',unit,'floor',tod.get_editor_property('Floor'),'city',round(next(a for a in aa if 'City' in [str(q) for q in a.tags]).get_actor_location().z),'hour',hour,'fixed',live.study.original is not None,'look',[round(q,2) for q in getattr(live.study,'look',[])],'eve',getattr(live.study,'dusk',None),round(getattr(live.study,'eve',-1),2),[round(q,2) for q in live.study.sun.get_component_by_class(u.SkyAtmosphereComponent).get_editor_property('sky_luminance_factor').to_tuple()[:3]],'pitch',round(live.study.beam.pitch,1),'through',round(live.study.through,3),'glow',round(live.study.glow,2),'lamps',round(getattr(live.study,'lamps',-1),2))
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
