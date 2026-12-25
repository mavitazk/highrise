"""Takes the hallway out and shows one home at a time, in a new draft. Never saves over the current apartment.
ue.sh .../Source/Units/homes/one_home.py "-As=112" 111      -Try=1 does everything except saving. -Over=1 replaces a draft of the same number.
Every piece of a home gets the tag Home_<unit>, its front door also Entry_<unit> (they stay shut); both hallways with their lamps and the plain blocks go out; five boxes tagged Fill come in. The compiled code (HighriseHomes.cpp, ShowOnly) shows only the home you are in and puts the boxes around it. Old tags stay, the lamps use them. The shade planes behind the glass (View_Shade) belong to no home and always show: 05 looks partly through the one of 06."""
import unreal as u,re,collections,traceback
A=u.EditorAssetLibrary;S=u.get_editor_subsystem(u.EditorActorSubsystem);cl=u.SystemLibrary.get_command_line();arg=lambda k:(re.search('-'+k+r'=(\w+)',cl) or ['',''])[1]
TAGS={'B_U04':'L04','B_UU06':'U06','B_U05':'U05','B_U09':'L09','B_U12':'L12','B_U06':'L06','B_U13':'L13','B_L01':'L01','B_L10':'L10','B_U03':'U03','B_U02':'U02'}
NAME=re.compile(r'(?:Unit_|F_|L_|Staging_Shelf_)?(%s)(?:_|$)'%'|'.join(TAGS.values()));HALL=re.compile(r'Hallway_|Hall[LU]_Can|Block_')
DOOR={'L04':'L04_Door3','L06':'L06_Door4','L09':'L09_Door4','L12':'L12_Door0','L13':'L13_Door2'};DOOR.update({k:k+'_Door_Entry' for k in('L01','L10','U02','U03','U05','U06')})
def state(a):
    l,r,s=a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d();c=a.get_component_by_class(u.StaticMeshComponent)
    return [round(v,3) for v in(l.x,l.y,l.z,r.roll,r.pitch,r.yaw,s.x,s.y,s.z)],c and c.static_mesh and c.static_mesh.get_path_name(),[str(t) for t in a.tags if not str(t).startswith(('Home_','Entry_'))],bool(a.get_editor_property('hidden'))
try:
    W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B map',W.get_path_name());T='/Game/Drafts/v'+arg('As');assert arg('Try') or arg('As') and (arg('Over') or not A.does_asset_exist(T)),T
    L={a.get_actor_label():a for a in S.get_all_level_actors()};assert len(L)==len(S.get_all_level_actors()),'two pieces with one name'
    before={n:state(a) for n,a in L.items()};out={n for n in L if HALL.match(n)};paint=L['Block_4110'].static_mesh_component.get_material(0)
    assert not[n for n,a in L.items() if n not in out and a.get_attach_parent_actor() and a.get_attach_parent_actor().get_actor_label() in out],'something hangs on the hallway'
    N=collections.Counter();none=[];by=collections.Counter()
    for n,a in L.items():
        t=[str(x) for x in a.tags]
        if n in out or n.startswith('View_Shade') or 'City' in t or a.get_class().get_name() not in('StaticMeshActor','SpotLight','RectLight','PointLight','BP_Door_C','BP_SlideDoor_C','BP_Bifold_C'):continue
        q=NAME.match(n);k=q and q.group(1);how='name'
        if not k:k=next((TAGS[x] for x in t if x in TAGS),None);how='tag'
        if not k:o,e=a.get_actor_bounds(False);k=u.HighriseHomesLibrary.unit_at(W,o) if max(e.x,e.y)<700 else '';how='place'
        if not k:none.append(n);continue
        a.set_editor_property('tags',[x for x in a.tags if not str(x).startswith('Home_')]+['Home_'+k]);N[k]+=1;by[how]+=1
    for k,n in DOOR.items():L[n].set_editor_property('tags',[x for x in L[n].tags if not str(x).startswith('Entry_')]+['Entry_'+k])
    assert set(DOOR)==set(N),set(N)-set(DOOR);print('B homes',dict(N),dict(by));print('B of no home',sorted(none))
    gone=collections.Counter(re.sub(r'[\d_]+\w*$','',n) for n in out);assert all(S.destroy_actor(L[n]) for n in out);print('B taken out',dict(gone))
    cube=A.load_asset('/Engine/BasicShapes/Cube')
    for i in range(5):
        a=S.spawn_actor_from_object(cube,u.Vector(1922,-1920,15));a.set_actor_label('Fill_%d'%(i+1));a.set_actor_scale3d(u.Vector(.1,.1,.1));a.set_folder_path('Building');a.set_editor_property('tags',['Fill']);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_material(0,paint);a.set_actor_hidden_in_game(True)
    after={a.get_actor_label():state(a) for a in S.get_all_level_actors()};bad=[n for n in before if n not in out and before[n]!=after.get(n)]
    print('B unchanged',len(before)-len(out)-len(bad),'; new',sorted(set(after)-set(before)),'; wrong',len(bad),bad[:4]);assert not bad
    if not arg('Try'):assert u.EditorLoadingAndSavingUtils.save_map(W,T);print('B saved',T)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
