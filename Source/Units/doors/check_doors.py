"""Opens every swing door in Play and tests its leaf, at 0 to 90 degrees, against everything around it. Then pictures of a few doors. Saves nothing. -Out=name [-Pics=1]"""
import unreal as u,os,re,json,time,math,traceback
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.search('-'+k+r'=([\w,]+)',cl) or [0,d])[1]
O=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/doors/'+arg('Out','now')+'/';os.makedirs(O,exist_ok=True);D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/doors/';P={**json.load(open(D+'plan.json'))['doors'],**json.load(open(D+'closets.json'))['doors']}
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 3
 w=ed.get_game_world();A={a.get_actor_label():a for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor)};R={};OT=[u.ObjectTypeQuery.OBJECT_TYPE_QUERY1,u.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
 pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);home=pawn.get_actor_location();cmd=lambda c:u.SystemLibrary.execute_console_command(w,c,pc);pawn.set_actor_enable_collision(False)
 pawn.set_actor_location(u.Vector(home.x,home.y,home.z+900),False,True);yield .5
 for n in P:                                              # the leaf as a box, a few millimetres smaller than the real one
  a=A[n];c=a.get_components_by_class(u.StaticMeshComponent)[0];m=c.static_mesh.get_bounding_box();sc=c.get_editor_property('relative_scale3d');new='Leaf2' in c.static_mesh.get_name();l=a.get_actor_location();cy=float(a.get_editor_property('ClosedYaw'));op=float(a.get_editor_property('OpenYaw'));d=(op-cy+180)%360-180
  h=1 if d>0 else -1;x0,x1=(0.,m.max.x) if new else (.5,99.5*sc.x);y0,y1=((-4.2,0.) if h>0 else (0.,4.2)) if new else (-2.2,2.2);o={}
  for t in(0,10,20,35,50,65,80,90):
   r=math.radians(cy+d*t/90);mx,my=(x0+x1)/2,(y0+y1)/2;p=u.Vector(l.x+mx*math.cos(r)-my*math.sin(r),l.y+mx*math.sin(r)+my*math.cos(r),l.z+118)
   # slim upright capsules along the leaf, since the box test cannot turn
   hit=set()
   for i in range(24):
    fx=x0+1.2+(x1-x0-2.4)*i/23;fy=my;q=u.Vector(l.x+fx*math.cos(r)-fy*math.sin(r),l.y+fx*math.sin(r)+fy*math.cos(r),l.z+118)
    z=u.SystemLibrary.capsule_overlap_actors(w,q,1.7,110.,OT,None,[a,pawn])
    for b in z or []:hit.add(b.get_actor_label())
   if hit:o[t]=sorted(hit)
  R[n]=o
 json.dump(R,open(O+'hits.json','w'),indent=0);print('B doors',len(R),'free all the way',sum(not v for v in R.values()))
 for n,v in R.items():
  if v:print('B hit',n,v)
 y0={n:A[n].get_components_by_class(u.StaticMeshComponent)[0].get_world_rotation().yaw for n in P};s0={n:A[n].get_editor_property('IsOpen') for n in P}
 for n in P:A[n].call_method('Toggle')
 yield 3.
 turned={n:round((A[n].get_components_by_class(u.StaticMeshComponent)[0].get_world_rotation().yaw-y0[n]+180)%360-180) for n in P};print('B toggled',{k:sum(1 for v in turned.values() if abs(v)==k) for k in sorted({abs(v) for v in turned.values()})},[n for n,v in turned.items() if abs(v)!=90])
 if arg('Pics'):
  cmd('DisableAllScreenMessages')
  try:pawn.get_movement_component().set_editor_property('gravity_scale',0.);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING)
  except Exception as e:print('B fly?',e)
  panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
  for key,i in(('U02',26),('QHigh',31),('LOn',3)):panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature');yield .6
  hh=pawn.get_actor_location().z;eye=u.GameplayStatics.get_player_camera_manager(w,0).get_camera_location().z-hh
  for n in arg('Doors','U02_Door_Bed1,U02_Door_Bath1,U02_Door_Bed2,U02_Door_Entry').split(','):
   a=A[n];p=P[n];cy=math.radians(p['yaw']);h=p['h'];d=(math.cos(cy),math.sin(cy));o=(-d[1]*h,d[0]*h);X=p['x'];Y=p['y']
   def cam(al,ou,z,tal,tou,tz):
    e=(X+d[0]*al+o[0]*ou,Y+d[1]*al+o[1]*ou);t=(X+d[0]*tal+o[0]*tou,Y+d[1]*tal+o[1]*tou);dist=math.hypot(t[0]-e[0],t[1]-e[1]);pawn.set_actor_location(u.Vector(e[0],e[1],p['z']+z-eye),False,True);pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(t[1]-e[1],t[0]-e[0])),pitch=math.degrees(math.atan2(tz-z,dist)),roll=0))
   isopen=lambda:bool(a.get_editor_property('IsOpen'))
   if isopen():a.call_method('Toggle');yield 2.5
   cam(48,190,150,44,0,118);yield 2.2;cmd(f'Shot filename="{O}{n}-1closed.png"');yield .4
   a.call_method('Toggle');yield .45;cmd(f'Shot filename="{O}{n}-2half.png"');yield 2.5;cmd(f'Shot filename="{O}{n}-3open.png"');yield .4
   cam(75,-120,150,10,5,140);yield 2.2;cmd(f'Shot filename="{O}{n}-4far.png"');yield .4
   cam(38,-32,170,0,0,155);yield 2.;cmd(f'Shot filename="{O}{n}-5hinge.png"');yield .4
g=run();due=time.monotonic()+1
def tick(dt):
 global due
 if time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(hnd);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
hnd=u.register_slate_post_tick_callback(tick)
