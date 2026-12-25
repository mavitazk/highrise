"""The true player view of U02 in Play, from an open map. Saves no map.
-Out=folder in the scratch folder, -Test=file.json there: {hour,lights,weather, spots:{name:[x,y,z,yaw,pitch]}, configs:[{name,cmd:[...]}], still:[spots], move:[spots], frames}"""
import unreal as u,os,re,json,time,math,traceback
S=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/player/';cl=u.SystemLibrary.get_command_line()
def arg(k,d=''):
 m=re.search('-'+k+r'=([\w.,\-/]+)',cl);return m.group(1) if m else d
T=json.load(open(S+arg('Test')));O=S+arg('Out','player');os.makedirs(O,exist_ok=True)
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
CV=u.SystemLibrary
if arg('Probe'):
 for c in T['probe']:print('B cv',c,'=',CV.get_console_variable_string_value(c))
 for p in T.get('mats',[]):
  m=u.load_asset(p)
  if not m:print('B nomat',p);continue
  L=u.MaterialEditingLibrary;b=m.get_base_material();print('B mat',p,m.get_class().get_name(),'base',b.get_path_name(),{str(n):round(L.get_material_instance_scalar_parameter_value(m,n),3) if isinstance(m,u.MaterialInstanceConstant) else round(L.get_material_default_scalar_parameter_value(m,n),3) for n in L.get_scalar_parameter_names(m)},{str(n):str(L.get_material_instance_vector_parameter_value(m,n) if isinstance(m,u.MaterialInstanceConstant) else L.get_material_default_vector_parameter_value(m,n))[-70:] for n in L.get_vector_parameter_names(m)})
import u02_daylight as L_
if arg('Cards'):                                          # try more light samples on big one-piece models; nothing is saved
 ss=u.get_editor_subsystem(u.StaticMeshEditorSubsystem);seen={};C_=int(arg('Cards'))
 for q in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  m=q.static_mesh_component.static_mesh if isinstance(q,u.StaticMeshActor) else None
  if m is None or m.get_name() in seen or not re.match(arg('Only','SM_U02_Shell|SM_B_Trim|SM_B_EntryFrame|DoorFrames|SM_DoorFrames|SM_B_Leaf|SM_B_KitCab|SM_B_Bath'),m.get_name()) or re.match('SM_B_U0|SM_B_L[01]',m.get_name()):continue
  b=ss.get_lod_build_settings(m,0);o=b.get_editor_property('max_lumen_mesh_cards');seen[m.get_name()]=o
  if o<C_:b.set_editor_property('max_lumen_mesh_cards',C_);ss.set_lod_build_settings(m,0,b)
 print('B cards',seen)
L_.TRY_SOFT=bool(arg('Soft'))
for c_ in T.get('pre',[]):CV.execute_console_command(ed.get_editor_world(),c_);print('B pre',c_,CV.get_console_variable_string_value(c_.split(' ')[0]))
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 2.5
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 click=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for key,i in[('FColor',5),('QHigh',31),('Winter',11),('U02',26)]:click(key,i);yield .5
 for _ in range(12):
  if tod.get_editor_property('Floor')==52:break
  click('FloorUp',7);yield .5
 pc=u.GameplayStatics.get_player_controller(w,0);pawn=u.GameplayStatics.get_player_pawn(w,0);cmd=lambda c:CV.execute_console_command(w,c,pc)
 cmd('DisableAllScreenMessages');click(*(('LOn',3) if T.get('lights')=='on' else ('LOff',4)))
 tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(T.get('hour',14.19),));sun.call_method('UpdateSun');yield 1.5
 import u02_daylight as live
 if T.get('weather')=='overcast':live.study.set_weather(True)
 h=pawn.get_actor_location().z;eye=u.GameplayStatics.get_player_camera_manager(w,0).get_camera_location().z-h;print('B size',u.WidgetLayoutLibrary.get_viewport_size(w),'eye',eye)
 if arg('Probe'):
  aa=u.GameplayStatics.get_all_actors_of_class(w,u.Light);print('B lights',len(aa),'megalights off',[a.get_actor_label() for a in aa if hasattr(a.light_component,'allow_mega_lights') and not a.light_component.get_editor_property('allow_mega_lights')][:12])
  for c in T['probe']:print('B play',c,'=',CV.get_console_variable_string_value(c))
 def put(s,dy=0.):
  x,y,z,yaw,pitch=T['spots'][s];pawn.set_actor_location(u.Vector(x,y,h if not z else 3046+z-eye),False,True);pc.set_control_rotation(u.Rotator(yaw=yaw+dy,pitch=pitch,roll=0))
 pawn.set_actor_enable_collision(False)
 try:pawn.get_movement_component().set_editor_property('gravity_scale',0.);pawn.get_movement_component().set_movement_mode(u.MovementMode.MOVE_FLYING)
 except Exception as e:print('B fly?',e)
 if T.get('city'):
  X=[]
  for a in u.GameplayStatics.get_all_actors_of_class(w,u.StaticMeshActor):
   if a.get_actor_label().startswith(('City_','Ext_')):
    m=a.static_mesh_component;X.append((a.get_actor_label(),m.get_editor_property('visible_in_ray_tracing'),m.static_mesh.get_editor_property('support_ray_tracing') if m.static_mesh else None));m.set_editor_property('visible_in_ray_tracing',True)
  print('B city',X)
  yield 1.
 for c in T['configs']:
  if 'hour' in c:tod.call_method('SetTimeOfDay',args=(c['hour'],));sun.call_method('UpdateSun');yield 1.
  if 'sky' in c:live.study.set_sky(c['sky']);yield 1.5
  if 'lights' in c:click(*(('LOn',3) if c['lights']=='on' else ('LOff',4)));yield .5
  old=[(k.split(' ')[0],CV.get_console_variable_string_value(k.split(' ')[0])) for k in c.get('cmd',[])]
  for k in c.get('cmd',[]):cmd(k)
  if 'pp' in c:
   v_=live.study.volume;q_=v_.get_editor_property('settings')
   for k,x in c['pp'].items():q_.set_editor_property('override_'+k,x is not None);x is not None and q_.set_editor_property(k,x)
   v_.set_editor_property('settings',q_)
  hid=[a for a in u.GameplayStatics.get_all_actors_of_class(w,u.StaticMeshActor) if c.get('hide') and re.match(c['hide'],a.get_actor_label())]
  for a in hid:a.static_mesh_component.set_visibility(False)
  if hid:print('B hid',c['name'],len(hid),[a.get_actor_label() for a in hid][:4])
  yield c.get('wait',.3)
  for s in T.get('still',[]):
   put(s);yield T.get('settle',2.5);st_=live.study;print('B state',c['name'],s,'soft',round(getattr(st_,'soft',0),2),'through',round(st_.through,3),{k:round(st_.volume.get_editor_property('settings').get_editor_property(k),2) for k in('auto_exposure_min_brightness','auto_exposure_max_brightness','white_temp','white_tint')},'sun',round(st_.elevation(),1));cmd(f'Shot filename="{O}/{c["name"]}-{s}.png"');yield .4
  for s in T.get('move',[]):
   put(s,25.);yield 1.2;put(s);n=T.get('frames',40)             # a quick turn, then tiny steps: what still changes is flicker
   for i in range(n):put(s,.004*i);cmd(f'Shot filename="{O}/{c["name"]}-{s}-m{i:02d}.png"');yield 0
   yield .6
  for s,pts in T.get('walk',{}).items():             # walk a to b, picture while moving, then again from the very same spot once settled
   n=T.get('steps',54);at=T.get('at',[24,38,52])
   def go(i):
    seg=[((q[0]-r[0])**2+(q[1]-r[1])**2)**.5+.01 for q,r in zip(pts,pts[1:])];l=sum(seg)*i/(n-1);j_=0
    while j_<len(seg)-1 and l>seg[j_]:l-=seg[j_];j_+=1
    p=[q+(r-q)*min(1.,l/seg[j_]) for q,r in zip(pts[j_],pts[j_+1])];pawn.set_actor_location(u.Vector(p[0],p[1],h if not p[2] else 3046+p[2]-eye),False,True);pc.set_control_rotation(u.Rotator(yaw=p[3],pitch=p[4],roll=0))
   go(0);yield 1.5
   for i in range(n):
    go(i)
    if i in at:cmd(f'Shot filename="{O}/{c["name"]}-{s}-w{i}.png"')
    yield 0
   for i in at:go(i);yield 1.6;cmd(f'Shot filename="{O}/{c["name"]}-{s}-s{i}.png"');yield .2
  for s in c.get('time',[]):                         # frame times in Play, no pictures
   put(s);yield 1.5;D_=[]
   for i in range(160):t1=time.perf_counter();yield 0;D_.append(time.perf_counter()-t1);put(s,.3*(i%40))
   D_=sorted(D_[10:]);print('B time',c['name'],s,'median ms %.2f'%(D_[len(D_)//2]*1000),'p95 %.2f'%(D_[int(len(D_)*.95)]*1000))
  for s,pts in ({} if c.get('time') else T.get('tour',{})).items():            # walk at real walking speed; a picture every few frames, plus every lamp that switches
   try:sp_=pawn.get_movement_component().get_editor_property('max_walk_speed')
   except Exception:sp_=0.
   v=T.get('speed') or min(sp_ or 250.,400.);seg=[((q[0]-r[0])**2+(q[1]-r[1])**2)**.5+.01 for q,r in zip(pts,pts[1:])];tot=sum(seg)
   def at_(l):
    j=0
    while j<len(seg)-1 and l>seg[j]:l-=seg[j];j+=1
    t=min(1.,l/seg[j]);q,r=pts[j],pts[j+1];d=(r[2]-q[2]+180)%360-180
    pawn.set_actor_location(u.Vector(q[0]+(r[0]-q[0])*t,q[1]+(r[1]-q[1])*t,h),False,True);pc.set_control_rotation(u.Rotator(yaw=q[2]+d*t,pitch=-6,roll=0))
   LL=[l for l in u.GameplayStatics.get_all_actors_of_class(w,u.Light)];at_(0);yield 3.
   t0=time.monotonic();i=0;was=None;print('B tour',c['name'],s,'walk speed',sp_,'used',v,'cm',round(tot))
   while True:
    t=time.monotonic()-t0;at_(min(tot,v*t));now={l.get_actor_label():(l.light_component.is_visible(),round(l.light_component.intensity,1)) for l in LL} if i%3==0 else was
    if was and now is not was:
     ch=[(k,was[k][0],now[k][0]) for k in now if now[k][0]!=was[k][0]]
     if ch:print('B lamp',c['name'],s,round(t,2),len(ch),ch[:5])
    was=now
    if i%T.get('each',6)==0:cmd(f'Shot filename="{O}/{c["name"]}-{s}-t{int(t*1000):05d}.png"');q=live.study.volume.get_editor_property('settings');print('B tick',c['name'],s,int(t*1000),i,round(q.auto_exposure_min_brightness,2),round(q.auto_exposure_max_brightness,2),round(live.study.through,3))
    i+=1;yield 0
    if t>tot/v+2.:break
  for U_ in c.get('units',[]):                       # the mirrors of other units: straight opposite, a little to the side
   Q=json.load(open('C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared/%s.json'%U_));pawn.set_actor_enable_collision(True);click(*Q['button']);yield 1.5
   for _ in range(14):
    f=tod.get_editor_property('Floor');want=52 if U_[0]=='U' else 46
    if f==want or U_[0]!='U':break
    click(*(('FloorUp',7) if f<want else ('FloorDown',6)));yield .5
   pawn.set_actor_enable_collision(False);yield 1.;hh=pawn.get_actor_location().z;print('B unit',U_,panel.get_editor_property('CurUnit'),tod.get_editor_property('Floor'),round(hh))
   for a in u.GameplayStatics.get_all_actors_of_class(w,u.StaticMeshActor):
    m=re.match('F_%s_(BR1-09|OFF-07|ENT-02)$'%U_,a.get_actor_label())
    if not m:continue
    p=a.get_actor_location();n=a.get_actor_right_vector();t=u.Vector(-n.y,n.x,0);tall=m.group(1)=='BR1-09';e=p+n*(190 if tall else 120)+t*45;d=p-e
    pawn.set_actor_location(u.Vector(e.x,e.y,hh),False,True);pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(d.y,d.x)),pitch=-10 if tall else -3,roll=0));yield T.get('settle',3.);cmd(f'Shot filename="{O}/{c["name"]}-{U_}-{m.group(1)}.png"');yield .25
  if T.get('path'):                                     # a walk through the unit, every frame pictured, with the lamps that switch
   P=T['path'];F=[]
   for a,b in zip(P,P[1:]):
    n=max(2,int(max(((b[0]-a[0])**2+(b[1]-a[1])**2)**.5/T.get('cm',5.),abs((b[2]-a[2]+180)%360-180)/2.)))
    F+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2]+((b[2]-a[2]+180)%360-180)*i/n) for i in range(n)]
   LL=[l for l in u.GameplayStatics.get_all_actors_of_class(w,u.Light)];sh=lambda:{l.get_actor_label():(l.light_component.is_visible() and not l.is_hidden_ed() if False else l.light_component.is_visible()) for l in LL};was=None;V0=st0=None
   print('B path frames',len(F))
   for i,(x,y,yw) in enumerate(F):
    pawn.set_actor_location(u.Vector(x,y,h),False,True);pc.set_control_rotation(u.Rotator(yaw=yw,pitch=-6,roll=0))
    if i==0:yield 3.
    now=sh()
    if was:
     ch=[(k,now[k]) for k in now if now[k]!=was[k]]
     if ch:print('B lamp',c['name'],i,round(x),round(y),len(ch),ch[:6])
    was=now;cmd(f'Shot filename="{O}/{c["name"]}-path-f{i:03d}.png"');yield 0
   yield 1.
  for k,v in old:
   if v!='':cmd(f'{k} {v}')
  for a in hid:a.static_mesh_component.set_visibility(True)
  print('B config',c['name'],old)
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
