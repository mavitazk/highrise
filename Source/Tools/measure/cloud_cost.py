"""What finer cloud steps cost in each weather, in Play. Prints one recording per case; read them with read.py. Saves nothing."""
import unreal as u,os,re,math,time,traceback,glob
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,:/-]+)'%k,cl) or [d])[-1]
D=u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'Profiling/CSV'
# name: camera x,y,height above the floor, target x,y,height, angle of view
V=dict(sofa=(600,-170,130,600,-345,55,60),ottoman=(640,-190,140,725,-58,40,50),throw=(655,-150,120,725,-58,38,45),lamp=(230,-810,130,300,-658,75,45),chair=(985,-260,150,894,-125,60,55),shelf=(330,-800,150,162,-690,110,55),hatch=(270,-850,150,55,-720,273,45),
 post=(480,-150,160,300,0,150,60),wall=(700,-260,160,1050,-380,130,60),live=(600,-120,160,150,-330,110,90),bed=(330,-800,160,60,-650,90,90),mirror=(1080,-190,160,950,-115,151,90),hallmir=(1085,-840,160,1185,-910,149,90),bath=(860,-840,160,860,-962,150,70),
 kitchen=(560,-250,160,980,-60,110,90))
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
if arg('Deck'):                                          # trial: a white plane at the height of the low clouds that only reflections see. Not saved
 E=u.get_editor_subsystem(u.EditorActorSubsystem);box=next(a for a in E.get_all_level_actors() if a.get_actor_label()=='City_LowCloud');q=box.get_actor_location();d=E.spawn_actor_from_class(u.StaticMeshActor,u.Vector(q.x,q.y,q.z+(float(arg('Deck'))-259.76)*100));d.set_actor_label('Try_Deck');c=d.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,u.load_asset('/Game/U02Study/F/S_U02_White'));d.set_actor_scale3d(u.Vector(20000,20000,1));c.set_collision_profile_name('NoCollision')
 for k,x in dict(cast_shadow=False,visible_in_ray_tracing=True,render_in_main_pass=False,render_in_depth_pass=False).items():c.set_editor_property(k,x)
 d.attach_to_actor(box.get_attach_parent_actor(),'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False);print('B deck',d.get_actor_location())
import u02_daylight as live
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cmd=lambda c:u.SystemLibrary.execute_console_command(w,c,pc)
 aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'));click=lambda k,i:live.study.panel.call_method(f'BndEvt__WBP_ControlPanel_B_{k}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for k,i in(('FColor',5),('QHigh',31),('Winter',11),('U02',26),('LOff',4)):click(k,i);yield .4
 for _ in range(12):
  if tod.get_editor_property('Floor')==52:break
  click('FloorUp',7);yield .4
 tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(float(arg('Hour','14.19')),));sun.call_method('UpdateSun');live.study.set_sky(int(arg('Sky','0')))
 pawn.set_actor_enable_collision(False);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING);eye=u.GameplayStatics.get_player_camera_manager(w,0).get_camera_location().z-pawn.get_actor_location().z;cmd('DisableAllScreenMessages');yield 2.
 cmd('t.MaxFPS 0');cmd('r.VSync 0');cmd('r.GPUCsvStatsEnabled 1');print('B view',u.WidgetLayoutLibrary.get_viewport_size(w))
 x,y,z,a,b,c,f=380,-120,160,100,150,260,90;pawn.set_actor_location(u.Vector(x,y,3046+z-eye),False,True);pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(b-y,a-x)),pitch=math.degrees(math.atan2(c-z,math.hypot(a-x,b-y))),roll=0));yield 2.
 for sky in(1,0,3):
  live.study.set_sky(sky);yield 8. if sky==3 else 3.
  for k in(1.,2.,4.,1.):
   live.study.bind();live.study.cloud.set_editor_property('view_sample_count_scale',k);yield 1.5
   t=time.time();cmd('csvprofile frames=160');yield 3.5;F=[p for p in glob.glob(D+'/*.csv') if os.path.getmtime(p)>t-1];print('B csv',sky,k,max(F,key=os.path.getmtime) if F else None)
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
