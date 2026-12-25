"""One play session in a unit: doors, walking routes with furniture hidden and shown, brightness per room, floors, Plain/Hide. Saves no map. -Unit=L04 -Tag=v39 [-Stage=5 -From=1 previews stages first] -> <unit>/checks/play-<tag>.json
Routes come from "routes" in the unit's settings: {name:[[x,y],...]}. All doors are opened before the walk. Routes and rooms are written for the place where the unit was made; a unit that has moved takes them along."""
import unreal as u,sys,json,time,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared');import unit as q;arg=q.arg;tag=arg('Tag','now');C=q.C
le=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem);print('B map',ed.get_editor_world().get_path_name())
if arg('Stage'):
 import u02_daylight as _d;_d.TRY_EXTRA=True;q.stages().apply(int(arg('Stage')),int(arg('From','1')))
sys.path.insert(0,q.R+'Apartment/Content/Python');import u02_rooms;RM=u02_rooms.UNITS.get(q.U,{}).get('rooms',())
u.EditorPythonScripting.set_keep_python_script_alive(True);le.editor_request_begin_play()
def run():
 yield 3
 import u02_daylight as live
 w=ed.get_game_world();aa=u.GameplayStatics.get_all_actors_of_class(w,u.Actor);O={};A={a.get_actor_label():a for a in aa}
 tod=next(a for a in aa if a.get_name().startswith('BP_TimeOfDay'));sun=next(a for a in aa if a.get_name().startswith('SunSky'))
 panel=next(p for p in u.ObjectIterator(u.load_class(None,'/Game/Building/WBP_ControlPanel.WBP_ControlPanel_C')) if 'Default__' not in p.get_name())
 E=lambda key,i:panel.call_method(f'BndEvt__WBP_ControlPanel_B_{key}_K2Node_ComponentBoundEvent_{i}_OnButtonClickedEvent__DelegateSignature')
 for k,i in(('FColor',5),('Winter',11),('LOn',3),tuple(C['button'])):E(k,i);yield .4
 tod.call_method('SetDayOfYear',args=(355,));tod.call_method('SetTimeOfDay',args=(14.25,));sun.call_method('UpdateSun');yield 2
 pawn=u.GameplayStatics.get_player_pawn(w,0);home=pawn.get_actor_location();O['stands']=[round(v) for v in home.to_tuple()];O['name']=[str(panel.get_editor_property('CurUnit')),tod.get_editor_property('Floor'),live.study.original is not None]
 sh=u.HighriseHomesLibrary.unit_shift(w,C['unit']);RM_=[(r[0],r[1]+sh.x,r[2]+sh.x,r[3]+sh.y,r[4]+sh.y,*r[5:]) for r in RM]
 own=lambda n:n.startswith(tuple(C['own']));D=sorted(n for n,a in A.items() if own(n) and ('_Door' in n or '_Barn' in n) and 'Frames' not in n and 'Track' not in n and a.get_component_by_class(u.StaticMeshComponent) and not n.startswith('Unit_'))
 mid=lambda a:[round(v) for v in u.SystemLibrary.get_component_bounds(a.get_component_by_class(u.StaticMeshComponent))[0].to_tuple()[:2]]
 pawn.set_actor_location(u.Vector(home.x,home.y,home.z+900),False,True);yield .5;O['doors']={n:[mid(A[n])] for n in D}
 for n in D:A[n].call_method('Toggle')
 for t in(.2,.4,2.5):
  yield t
  for n in D:O['doors'][n].append(mid(A[n]))
 for n in D:                                                 # every door open for the walk
  if A[n].get_editor_property('IsOpen')==(n in arg('Shut').split(',')):A[n].call_method('Toggle')     # -Shut=U05_Door_Linen: these stay closed
 yield 2.5
 O['lights']={n:[[round(v) for v in c.get_world_location().to_tuple()]+[round(c.intensity,1),c.is_visible(),[round(c.get_editor_property(p),1) for p in('source_width','source_height') if hasattr(c,p)]] for c in a.get_components_by_class(u.LightComponent)] for n,a in sorted(A.items()) if own(n) and a.get_component_by_class(u.LightComponent)}
 to=lambda x,y,sw:pawn.set_actor_location(u.Vector(x,y,home.z),sw,not sw)
 def go():
  o={}
  for n,P in C.get('routes',{}).items():
   P=[[p[0]+sh.x,p[1]+sh.y,*p[2:]] for p in P]
   if arg('Routes') and n not in arg('Routes').split(','):continue
   to(*P[0],False);bad=[]
   for p1 in P[1:]:
    p0=pawn.get_actor_location();pawn.set_actor_location(u.Vector(*p1,home.z),True,False);p=pawn.get_actor_location()
    if abs(p.x-p1[0])+abs(p.y-p1[1])>2:
     x=u.SystemLibrary.sphere_trace_single(w,p0,u.Vector(*p1,home.z),30,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[pawn],u.DrawDebugTrace.NONE,True);x=x.to_tuple()[9] if x else None
     bad.append([list(p1),[round(p.x,1),round(p.y,1)],x.get_actor_label() if x else '?']);to(*p1,False)
   o[n]=bad or 'clear'
  return o
 O['with furniture']=go()
 if arg('Quick'):                                            # -Quick=1 [-Routes=coat]: doors and walk with furniture only, nothing written
  print('B walk',q.U,O['with furniture']);return
 E('FHide',30);yield 1;O['furniture hidden']=go()
 vis=lambda:sum(1 for n,a in A.items() if n.startswith('F_%s_'%q.U) and any(c.is_visible() for c in a.get_components_by_class(u.StaticMeshComponent)) and not a.get_editor_property('hidden'))
 O['pieces seen, Hide']=vis();E('FPlain',18);yield 1;O['pieces seen, Plain']=vis();O['Plain look']=sorted({str(c.get_material(0).get_name()) for n,a in A.items() if n.startswith('F_%s_LIV'%q.U) for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_num_materials()})[:4];E('FColor',5);yield 1;O['pieces seen, Color']=vis()
 O['looks']={}
 for r in RM_:to((r[1]+r[2])/2,(r[3]+r[4])/2,False);yield 2.6;O['looks'][r[0]]=[[round(v,1) for v in getattr(live.study,'look',())],[r[5],r[6]]]      # empty on a floor without the fixed light
 to(home.x,home.y,False);O['floors']=[]
 for k in range(12):E('FloorUp',7);yield .8;O['floors'].append([str(panel.get_editor_property('CurUnit')),tod.get_editor_property('Floor'),live.study.original is not None,round(pawn.get_actor_location().z),u.MaterialLibrary.get_scalar_parameter_value(w,u.load_asset('/Game/U02Study/Theme/MPC_Theme'),'Light')])
 json.dump(O,open(q.OUT+'checks/play-%s.json'%tag,'w'),indent=1)
 for k,v in O.items():print('B',k,v)
g=run();due=time.monotonic()
def tick(dt):
 global due
 if g.gi_running or time.monotonic()<due:return
 try:due=time.monotonic()+next(g);return
 except StopIteration:pass
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
 u.unregister_slate_post_tick_callback(h);le.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
h=u.register_slate_post_tick_callback(tick)
