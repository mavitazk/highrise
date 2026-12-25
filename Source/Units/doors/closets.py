"""Hangs the closet doors (closets.json, closet_models.py): new folding panels, and two hinged doors for the hall closet of U02.
ue.sh .../closets.py "-Import=1 -Save=113" now    Without -Save nothing is saved. Everything else is checked to be exactly as before."""
import unreal as u,os,sys,json,re,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';H=R+'Source/Units/doors/';sys.path.insert(0,H);import doors as d
A=d.A;F=d.F;C=json.load(open(H+'closets.json'));arg=d.arg;SMC=u.StaticMeshComponent
def imports():
    import glob;g=glob.glob;d.glob.glob=lambda p:[f for f in g(p) if re.search('SM_B_Fold|_Closet_',f)]
    try:d.imports()
    finally:d.glob.glob=g
def apply():
    S=u.get_editor_subsystem(u.EditorActorSubsystem);by={a.get_actor_label():a for a in S.get_all_level_actors()};ch=set();new=[];gone=[]
    part=lambda a,k:next(c for c in a.get_components_by_class(u.SceneComponent) if c.get_name()==k)     # every change rebuilds the door: look its parts up again each time
    def still(a,n,x,y,z,yaw,mesh):
        s=S.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,z),u.Rotator(yaw=yaw));s.set_actor_label(n);s.set_folder_path(a.get_folder_path());s.set_editor_property('tags',list(a.tags));s.static_mesh_component.set_static_mesh(A.load_asset(F+mesh));s.static_mesh_component.set_collision_profile_name('BlockAll');new.append(n)
    for n,p in C['actors'].items():
        a=by[n];ch.add(n);a.set_actor_scale3d(u.Vector(1,1,1));a.set_actor_location(u.Vector(p['x'],p['y'],p['z']),False,True)
        for k,m in(('Leaf','A'),('LeafB','B')):
            w='SM_B_Fold2_%s_%s'%(p['size'],m)
            for _ in range(3):
                if part(a,k).static_mesh.get_name()!=w:part(a,k).set_editor_property('static_mesh',A.load_asset(F+w))
                if len(part(a,k).get_editor_property('override_materials')):part(a,k).set_editor_property('override_materials',[])
                part(a,k).set_editor_property('relative_scale3d',u.Vector(1,1,1))
        part(a,'PivotB').set_editor_property('relative_location',u.Vector(p['pivot'][0],p['pivot'][1],0))
        l=part(a,'PivotB').get_editor_property('relative_location');assert abs(l.x-p['pivot'][0])+abs(l.y-p['pivot'][1])<.01 and all(part(a,k).static_mesh.get_name()=='SM_B_Fold2_%s_%s'%(p['size'],m) for k,m in(('Leaf','A'),('LeafB','B'))),(n,str(l))
        still(a,n+'_Seal',p['x'],p['y'],p['z'],p['yaw'],'SM_B_FoldSeal_'+p['size'])
    for n,p in C['doors'].items():
        o=by[p['instead']];a=S.spawn_actor_from_class(u.load_class(None,'/Game/Building/BP_Door.BP_Door_C'),u.Vector(p['x'],p['y'],p['z']),u.Rotator(yaw=p['yaw']));a.set_actor_label(n);a.set_folder_path(o.get_folder_path());a.set_editor_property('tags',list(o.tags));new.append(n)
        a.set_editor_property('ClosedYaw',float(p['yaw']));a.set_editor_property('OpenYaw',float(p['open']));a.set_editor_property('IsOpen',False)
        for _ in range(3):
            if part(a,'Leaf').static_mesh.get_name()!=p['leaf']:part(a,'Leaf').set_editor_property('static_mesh',A.load_asset(F+p['leaf']))
            if len(part(a,'Leaf').get_editor_property('override_materials')):part(a,'Leaf').set_editor_property('override_materials',[])
            part(a,'Leaf').set_editor_property('relative_scale3d',u.Vector(1,1,1));part(a,'Leaf').set_editor_property('relative_location',u.Vector(0,0,0))
        assert part(a,'Leaf').static_mesh.get_name()==p['leaf'];still(o,n.replace('_Door','_Stop',1),p['x'],p['y'],p['z'],p['yaw'],p['frame']);gone.append(p['instead'])
    for n in gone:assert S.destroy_actor(by[n]),n
    return ch,new,gone
if __name__=='__main__':
    try:
        if arg('Import'):imports()
        sys.path.insert(0,R+'Source/Units/U03');import stages as b
        W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();T='/Game/Drafts/v'+arg('Save') if arg('Save') else '';assert not T or not A.does_asset_exist(T),T
        S=u.get_editor_subsystem(u.EditorActorSubsystem);x=b.snap(S.get_all_level_actors());ch,new,gone=apply();y=b.snap(S.get_all_level_actors())
        df={v[0] for k,v in x.items() if y.get(k)!=v};bad=sorted(df-ch-set(gone));more=sorted(v[0] for k,v in y.items() if k not in x);assert not bad and more==sorted(new),(bad[:9],more,new)
        print('B changed',len(ch),'added',len(new),'taken out',gone,'others exactly as before',len(x)-len(df))
        if T:assert u.EditorLoadingAndSavingUtils.save_map(W,T);print('B saved',T)
    except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
