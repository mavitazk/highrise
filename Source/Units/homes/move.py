"""Moves a unit to its real place, as one block, in a new draft. Never saves over the current apartment.
ue.sh .../Source/Units/homes/move.py "-Unit=L10 -As=110" now      -Try=1 does everything except saving. -Models=SM_Block_4110,...: only loads these models again, after a change in blocks.py.
It moves every piece of the unit by the same distance, puts the new hallway and the blocks in, and stops if anything else changed. The light, floors and names follow by themselves (Apartment/Source/Highrise/HighriseHomes.cpp)."""
import unreal as u,re,os,traceback
H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');G='/Game/Building/';A=u.EditorAssetLibrary;S=u.get_editor_subsystem(u.EditorActorSubsystem);cl=u.SystemLibrary.get_command_line();arg=lambda k:(re.search('-'+k+r'=(\w+)',cl) or ['',''])[1]
# own = names of its pieces; also = older pieces that belong to it but have another name; entry = its front door
UNITS={'L10':dict(by=(0,937.6,0),tag='B_L10',own=('L10_','Unit_L10_','F_L10_','L_L10_','View_Shade_L10','Staging_Shelf_L10'),also=['DoorFrames_%d'%i for i in(23,28,30,33,34,38)],count=135,entry='L10_Door_Entry',hall=('Hallway_Lower','SM_Hallway_Lower_v6'),blocks=['4110']),
 # top = blocks of a level of its own, at this height; copies = floor and roof for it, from the level below
 'U03':dict(by=(55.3,-329,3015),tag='B_U03',own=('U03_','Unit_U03_','F_U03_','L_U03_','View_Shade_U03','Staging_Shelf_U03'),also=[],count=153,entry='U03_Door_Entry',hall=('Hallway_Upper','SM_Hallway_Upper_v5'),blocks=['4703','4704'],top=(6061,['5601','5602','5604','5605','5606','5607','5608','56_Hallway']),copies={'Slab_Upper':'Slab_Top','Roof_Upper':'Roof_Top'})}
def bring(n,like):
    """Loads fbx/<n>.fbx as a model, with the materials and settings of an older one."""
    if not A.does_asset_exist(G+n) or n in again:
        o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
        for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
        t=u.AssetImportTask()
        for k,v in dict(filename=H+'/fbx/%s.fbx'%n,destination_path=G[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);m=A.load_asset(G+n);M={str(s.material_slot_name):like.get_material(i) for i,s in enumerate(like.static_materials)}
        for i,s in enumerate(m.static_materials):m.set_material(i,M[str(s.material_slot_name)])
        m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);A.save_loaded_asset(m,False)
    m=A.load_asset(G+n);b=m.get_bounding_box();print('B model',n,m.get_num_triangles(0),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],[s.material_interface.get_name() for s in m.static_materials]);return m
def state(a):
    l,r,s=a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d();c=a.get_component_by_class(u.StaticMeshComponent);p=a.get_attach_parent_actor()
    return [l.x,l.y,l.z,r.roll,r.pitch,r.yaw,s.x,s.y,s.z],[c and c.static_mesh and c.static_mesh.get_path_name(),p and p.get_actor_label(),[str(t) for t in a.tags],bool(a.get_editor_property('hidden'))]
again=[x for x in (re.search(r'-Models=([\w,]+)',cl) or ['',''])[1].split(',') if x]
try:
  if again:[bring(n,A.load_asset(G+'SM_Hallway_Lower_v5')) for n in again]
  else:
    C=UNITS[arg('Unit')];W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B map',W.get_path_name());T='/Game/Drafts/v'+arg('As');assert arg('Try') or arg('As') and not A.does_asset_exist(T),T
    L={a.get_actor_label():a for a in S.get_all_level_actors()};N=len(L);assert N==len(S.get_all_level_actors()),'two pieces with one name'
    before={n:state(a) for n,a in L.items()};mine={n for n,a in L.items() if n.startswith(C['own']) or C['tag'] in [str(t) for t in a.tags] or n in C['also']};assert len(mine)==C['count'],len(mine)
    assert not[n for n in L if (before[n][1][1] in mine)!=(n in mine) and before[n][1][1]],'something hangs on a piece of the other side'
    for n in mine:                                          # pieces that hang on another piece follow it
        if not before[n][1][1]:p=before[n][0];assert L[n].set_actor_location(u.Vector(*[p[i]+C['by'][i] for i in range(3)]),False,True) is not None
    hall,model=C['hall'];c=L[hall].static_mesh_component;old=c.static_mesh;assert not[m for m in c.get_editor_property('override_materials') if m];new=bring(model,old);c.set_static_mesh(new)
    h=L[hall].get_actor_location()
    for b,z in [(b,h.z) for b in C['blocks']]+[(b,C['top'][0]) for b in C.get('top',(0,[]))[1]]:
        a=S.spawn_actor_from_object(bring('SM_Block_'+b,old),u.Vector(h.x,h.y,z));a.set_actor_label('Block_'+b);a.set_folder_path(L[hall].get_folder_path());a.set_editor_property('tags',['Block']);q=a.static_mesh_component;q.set_collision_profile_name(str(c.get_collision_profile_name()));q.set_editor_property('mobility',c.get_editor_property('mobility'));q.set_editor_property('cast_shadow',c.get_editor_property('cast_shadow'))
    for x,y in C.get('copies',{}).items():a=S.duplicate_actor(L[x],None,u.Vector(0,0,C['by'][2]));a.set_actor_label(y)
    e=L[C['entry']];e.set_editor_property('tags',list(e.tags)+['Entry_'+arg('Unit')])
    after={a.get_actor_label():state(a) for a in S.get_all_level_actors()};bad=[]
    for n,(p,q) in before.items():
        w=[p[i]+(C['by'][i] if n in mine and i<3 else 0) for i in range(9)];r=after[n]
        if max(abs(x-y) for x,y in zip(w,r[0]))>.01 or (q!=r[1] and n not in(hall,C['entry'])):bad.append((n,w,r))
    print('B moved',len(mine),'pieces by',C['by'],'; others unchanged',N-len(mine)-1,'of',N,'; new',sorted(set(after)-set(before)),'; wrong',len(bad),bad[:3]);assert not bad
    if not arg('Try'):assert u.EditorLoadingAndSavingUtils.save_map(W,T);print('B saved',T)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
