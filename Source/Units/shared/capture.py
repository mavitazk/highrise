"""Offscreen Play pictures of one unit. Saves no map. -Unit=L10 -Stage=n -From=m previews stages m..n first. -Floor=42 -Out=folder in the temporary pictures folder. -Views=a,b -Weather=overcast|clear -Lights=on|off -Tag= -Themed=1 previews the two finishes on a map before v33
Views are written for the place where the unit was made; a unit that has moved takes them along. -Spots=C:/file.json: camera spots of your own, where they are."""
import unreal as u,os,re,json,time,traceback
import sys;sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared');import unit as q;arg=q.arg;S=q.HOME.rstrip('/')
O=q.OUT+'pictures/'+arg('Out','now');V=json.load(open(arg('Spots') or q.R+q.C['views']));os.makedirs(O,exist_ok=True)
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
if arg('Stage') or arg('Try') or arg('Apply'):
 import u02_daylight as _d;_d.TRY_EXTRA=True
if arg('Stage'):
 q.stages().apply(int(arg('Stage')),int(arg('From','1')))
if arg('Apply'):
 import many;many.apply([x.split(':') for x in arg('Apply').split(',')])                         # -Apply=L01:7,U05:7 previews one stage of several units
if arg('Themed'):import theme,u02_daylight as _e;theme.show();_e.TRY_THEME=True
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
arg_tag=[arg('Tag','now')]
def run():
 global V,O
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor)
 tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for key,i in[('FColor',5),('QHigh',31),('Winter',11),('LOn',3) if arg('Lights','on')=='on' else ('LOff',4),tuple(q.C['button'])]+{'plain':[('FPlain',18)],'hide':[('FHide',30)]}.get(arg('Mode'),[]):click(key,i);yield .4
 tod.call_method('SetDayOfYear',args=(int(arg('Day','355')),));tod.call_method('SetTimeOfDay',args=(float(arg('Hour','13')),));sun.call_method('UpdateSun');yield .6
 pawn=u.GameplayStatics.get_player_pawn(w,0);yield 2.5;h=pawn.get_actor_location().z;print('B stands',[round(v) for v in pawn.get_actor_location().to_tuple()])
 import u02_daylight as live
 if arg('Weather','clear')=='overcast':live.study.set_weather(True);yield 1
 print('B unit',panel.get_editor_property('CurUnit'),'floor',tod.get_editor_property('Floor'),'fixed exposure',live.study.original is not None)
 for _ in range(14):
  f=tod.get_editor_property('Floor');want=int(arg('Floor',str(f)))
  if f==want:break
  click(*(('FloorUp',7) if f<want else ('FloorDown',6)));yield .6
 print('B floor',tod.get_editor_property('Floor'),'fixed exposure',live.study.original is not None)
 pc=u.GameplayStatics.get_player_controller(w,0)
 cap=u.GameplayStatics.get_all_actors_of_class(w,u.SceneCapture2D);cap=next(a for a in cap if abs(a.get_actor_location().x-498)<1);cc=cap.get_component_by_class(u.SceneCaptureComponent2D)
 cc.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR);t=u.RenderingLibrary.create_render_target2d(w,1280,720,u.TextureRenderTargetFormat.RTF_RGBA8)
 t.set_editor_property('target_gamma',2.2);cc.set_editor_property('texture_target',t);cc.set_editor_property('always_persist_rendering_state',True)
 pp=cc.get_editor_property('post_process_settings')
 for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,reflection_method=u.ReflectionMethod.LUMEN).items():pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
 cc.set_editor_property('post_process_settings',pp)
 for n in arg('Views').split(','):                                  # +L10_Door_Coat in the list opens or closes that door
  if n[:2]=='-c':u.SystemLibrary.execute_console_command(w,arg('Cmd'+n[2:]).replace('+',' '));yield .8;continue   # test switch: -Cmd1=showflag.Fog+0 and -c1 in the list
  if n[:2]=='-h':[a.set_actor_hidden_in_game(True) for a in aa if a.get_name().startswith(n[2:]) or a.get_actor_label()==n[2:]];yield .8;continue  # test switch: hide an actor
  if n[0]=='@':                                                      # @U02, @U03, @L10: change unit; views then give heights above L10's floor
   for k,i in {'@U02':[('U02',26)],'@U03':[('U03',33)]}.get(n,[tuple(q.C['button'])]):click(k,i);yield 1.2
   while n in('@U02','@U03') and tod.get_editor_property('Floor')<52:click('FloorUp',7);yield .6
   yield 1.5;h=pawn.get_actor_location().z;print('B now',panel.get_editor_property('CurUnit'),tod.get_editor_property('Floor'));continue
  if n[:2]=='%u':                                                     # %uU06: go on with another unit, its views and its reviews folder
   q.C=json.load(open(q.R+'Source/Units/shared/%s.json'%n[2:]));V=json.load(open(q.R+q.C['views']));O=q.TMP+n[2:]+'/pictures/'+arg('Out','now');os.makedirs(O,exist_ok=True)
   click(*q.C['button']);yield 2.5;h=pawn.get_actor_location().z;print('B now',panel.get_editor_property('CurUnit'),tod.get_editor_property('Floor'),[round(v) for v in pawn.get_actor_location().to_tuple()]);continue
  if n[0]=='=':arg_tag[0]=n[1:];continue
  if n[:2]=='%f':                                                     # %f42: change floor
   for _ in range(14):
    f=tod.get_editor_property('Floor')
    if f==int(n[2:]):break
    click(*(('FloorUp',7) if f<int(n[2:]) else ('FloorDown',6)));yield .6
   yield 1;print('B floor',tod.get_editor_property('Floor'),'light',u.MaterialLibrary.get_scalar_parameter_value(w,u.load_asset('/Game/U02Study/Theme/MPC_Theme'),'Light'));continue
  if n[0]=='+':[a.call_method('Toggle') for a in aa if a.get_actor_label()==n[1:]];yield 1.2;continue
  x,y,z,yaw,pitch,roll,fov=V[n];sh=u.Vector() if arg('Spots') else u.HighriseHomesLibrary.unit_shift(w,q.C['unit']);x+=sh.x;y+=sh.y;z+=sh.z;cap.set_actor_location_and_rotation(u.Vector(x,y,z+q.C['z']),u.Rotator(yaw=yaw,pitch=pitch,roll=roll),False,True);cc.set_editor_property('fov_angle',fov)
  if arg('Follow'):pawn.set_actor_location(u.Vector(x,y,h),False,True);yield 2.6;print('B look',n,[round(q,2) for q in getattr(live.study,'look',[])])
  e=time.monotonic()+float(arg('Hold','1.6'))
  while time.monotonic()<e:cc.capture_scene();yield 0
  u.RenderingLibrary.export_render_target(w,t,O,arg_tag[0]+'-'+n+'.png');print('B rendered',n)
 print('B done')
cam=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SceneCapture2D,u.Vector(498,-1500,3202),u.Rotator())
cam.get_component_by_class(u.SceneCaptureComponent2D).set_editor_property('capture_every_frame',False)
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(h);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
h=u.register_slate_post_tick_callback(tick)
