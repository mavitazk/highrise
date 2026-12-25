"""Furniture pieces in Unreal, one entry per piece in PIECES. -Do=import -Piece=chair : pictures, materials (from study-materials.json) and mesh as assets in /Game/U02Study/B.
-Do=save -Piece=chair -From=95 -As=96 : new model in every unit that has the old one, same place, turn and collision, saved as a NEW map. Several pieces: -Piece=a,b"""
import unreal as u,math,re,sys,json,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';H=R+'Source/Furniture/Pieces/';A=u.EditorAssetLibrary;B='/Game/U02Study/B/'
PIECES=dict(chair=dict(old='SM_B_Swivel5',new='SM_B_Swivel6',count=11,pics=['T_BoucleLoops','T_BoucleLoops_N'],mats=['M_B_BoucleLoops'],slots={'M_B_Boucle':'M_B_BoucleLoops'}),
 bed=dict(old='SM_B_Bed4',new='SM_B_Bed5',count=11,pics=['T_DuvetWeave','T_DuvetWeave_N','T_SheetCotton','T_SheetCotton_N'],mats=['M_B_DuvetWeave','M_B_SheetCotton'],slots={}),
 headsup=dict(old='SM_B_HeadsUp3',new='SM_B_HeadsUp4',count=11,pics=['T_WoolGrey','T_WoolGrey_N','T_OakWarm','T_OakWarm_N'],mats=['M_B_WoolGrey','M_B_OakWarm'],slots={}),
 sofa={'old': 'SM_B_Paramount', 'new': 'SM_B_Paramount2', 'count': 11, 'pics': ['T_LibbyWeave', 'T_LibbyWeave_N'], 'mats': ['M_B_LibbyWeave'], 'slots': {}},
 pillows={'old': 'SM_B_Textiles_v4', 'new': 'SM_B_Textiles_v5', 'count': 11, 'pics': [], 'mats': [], 'slots': {}},
 throw={'old': 'SM_B_Textiles_v5', 'new': 'SM_B_Textiles_v6', 'count': 11, 'pics': [], 'mats': [], 'slots': {}},
 pillows7={'old': 'SM_B_Textiles_v6', 'new': 'SM_B_Textiles_v7', 'count': 11, 'pics': [], 'mats': [], 'slots': {}},
 ottoman2={'old': 'SM_B_OttomanThrow', 'new': 'SM_B_OttomanThrow2', 'count': 11, 'pics': [], 'mats': [], 'slots': {}},
 acre={'old': 'SM_B_Acre3', 'new': 'SM_B_Acre4', 'count': 11, 'pics': ['T_AcreWeave', 'T_AcreWeave_N'], 'mats': ['M_B_AcreWeave'], 'slots': {}},
 console={'old': 'SM_B_Coles', 'new': 'SM_B_Coles2', 'count': 11, 'pics': ['T_BlackAsh', 'T_BlackAsh_N'], 'mats': ['M_B_BlackAsh'], 'slots': {}},
 bench={'old': 'SM_B_Bench3', 'new': 'SM_B_Bench4', 'count': 11, 'pics': ['T_GreyOak', 'T_GreyOak_N', 'T_PadWeave', 'T_PadWeave_N'], 'mats': ['M_B_GreyOak2', 'M_B_PadWeave'], 'slots': {}},
 mushroom={'old': 'SM_B_Mushroom', 'new': 'SM_B_Mushroom2', 'count': 11, 'pics': [], 'mats': ['M_B_PaperGrey'], 'slots': {}},
 side={'old': 'SM_B_Swole', 'new': 'SM_B_Swole2', 'count': 11, 'pics': [], 'mats': [], 'slots': {}},
 dining={'old': 'SM_B_DiningTable', 'new': 'SM_B_DiningTable2', 'count': 11, 'pics': ['T_DarkStone2'], 'mats': ['M_B_DarkStone2', 'M_B_GlassEdge'], 'slots': {}},
 dchair={'old': 'SM_B_DiningChair2', 'new': 'SM_B_DiningChair3', 'count': 22, 'pics': ['T_ErwinWool', 'T_ErwinWool_N'], 'mats': ['M_B_ErwinAsh', 'M_B_ErwinWool'], 'slots': {}})
DEEP=dict(SM_B_Textiles_v6=['Velvet','Ivory','Boucle','Throw2','ThrowBand'],SM_B_OttomanThrow=['Ivory','PillowGrey'],SM_B_Bumper=['Felt'],SM_B_Restore=['FeltMelange','PillowDark','PillowInk','Boucle'],SM_B_OffShelf3=['KnotGrey','Linen'],SM_B_BedShelf2=['KnotGrey'],SM_B_TaskChair3=['Mesh'])   # fabric with depth, set on the pieces in the map, not on the models
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.search(r'-%s=([\w.,:/-]+)'%k,cl) or [0,d])[1]
W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def task(f,o=None):
 t=u.AssetImportTask()
 for k,v in dict(filename=f,destination_path=B[:-1],automated=True,replace_existing=True,save=False).items():t.set_editor_property(k,v)
 if o:t.set_editor_property('options',o)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
def box(x):b=x.get_bounding_box();return [round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)]
used=lambda n:{a.get_actor_label():a.static_mesh_component for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()==n}
def precise(m):                                              # full precision for the fabric coordinates; the compact format makes fine weaves streaky
 S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem);b=S.get_lod_build_settings(m,0);b.set_editor_property('use_full_precision_u_vs',True);S.set_lod_build_settings(m,0,b);A.save_loaded_asset(m,False);print('B precise',m.get_name(),S.get_lod_build_settings(m,0).get_editor_property('use_full_precision_u_vs'),m.get_num_triangles(0))
def mats(names):
 s=open(R+'Source/Units/U02/b_import.py').read();s=s[s.index("MPC=A.load_asset"):s.index("W=dict(tex=")];g=dict(u=u,A=A,L=u.MaterialEditingLibrary,T=u.AssetToolsHelpers.get_asset_tools(),F=B);exec(s,g);Z=json.load(open(R+'Source/Units/U02/study-materials.json'))
 for n in names:k=dict(Z[n]);k['size']=tuple(k.get('size',(100,100)));g['mat'](n,**k)
def deep():
 for n,q in DEEP.items():
  t=used(n);assert len(t)==11,(n,len(t));k=0
  for c in t.values():
   for i in range(c.get_num_materials()):
    o=c.get_material(i).get_name()
    if o[4:] in q:c.set_material(i,A.load_asset(B+o+'D'));k+=1
  assert k==11*len(q),(n,k);print('B deep',n,k)
def load(p):
 for n in p['pics']:
  task(H+'textures/%s.png'%n);t=A.load_asset(B+n);N=n.endswith('_N')
  for k,v in dict(srgb=not N,virtual_texture_streaming=False,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP if N else u.TextureCompressionSettings.TC_BC7,lod_group=u.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if N else u.TextureGroup.TEXTUREGROUP_WORLD).items():t.set_editor_property(k,v)
  A.save_loaded_asset(t,False);print('B texture',n,t.blueprint_get_size_x(),t.blueprint_get_size_y())
 s=open(R+'Source/Units/U02/b_import.py').read();s=s[s.index("MPC=A.load_asset"):s.index("W=dict(tex=")];g=dict(u=u,A=A,L=u.MaterialEditingLibrary,T=u.AssetToolsHelpers.get_asset_tools(),F=B);exec(s,g);Z=json.load(open(R+'Source/Units/U02/study-materials.json'))
 for n in p['mats']:k=dict(Z[n]);k['size']=tuple(k.get('size',(100,100)));g['mat'](n,**k)
 o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
 task(H+'fbx/%s.fbx'%p['new'],o);m=A.load_asset(B+p['new']);old=A.load_asset(B+p['old']);c=next(iter(used(p['old']).values()));om={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(old.static_materials)}
 for i,q in enumerate(m.static_materials):
  k=str(q.material_slot_name);n=p['slots'].get(k,k);m.set_material(i,A.load_asset(B+n) if k in p['slots'] else om.get(k) or A.load_asset(B+n))
 m.set_editor_property('nanite_settings',old.get_editor_property('nanite_settings'));m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',old.get_editor_property('body_setup').get_editor_property('collision_trace_flag'));A.save_loaded_asset(m,False)
 precise(m)
 for x in(old,m):print('B mesh',x.get_name(),x.get_num_triangles(0),'nanite',x.get_editor_property('nanite_settings').get_editor_property('enabled'),box(x),[(str(q.material_slot_name),q.material_interface.get_name()) for q in x.static_materials])
def swap(p):
 m=A.load_asset(B+p['new']);t=used(p['old']);assert m and len(t)==p['count'],sorted(t)
 for n,c in t.items():
  old={str(q.material_slot_name):c.get_material(i) for i,q in enumerate(c.static_mesh.static_materials)};c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
  for i,q in enumerate(m.static_materials):
   k=str(q.material_slot_name);o=old.get(k)
   if k not in p['slots'] and o and o!=m.get_material(i):c.set_material(i,o)
 print('B swapped',p['new'],len(t))
def turn(n,at,yaw):                                          # turn one piece on the spot: -At=x,y (near its place) -Yaw=degrees
 x,y=map(float,at.split(','));c=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()==n and math.hypot(a.get_actor_location().x-x,a.get_actor_location().y-y)<15];assert len(c)==1,c
 a=c[0];q=a.get_actor_rotation();a.set_actor_rotation(u.Rotator(roll=q.roll,pitch=q.pitch,yaw=yaw),False);print('B turned',a.get_actor_label(),round(q.yaw,1),'to',round(a.get_actor_rotation().yaw,1),a.get_actor_location())
try:
 print('B map',W().get_path_name());P=[PIECES[k] for k in arg('Piece').split(',') if k]
 if arg('Do')=='import':[load(p) for p in P]
 if arg('Do')=='deepmats':
  mats(sorted({'M_B_'+x+'D' for q in DEEP.values() for x in q}));[precise(A.load_asset(B+n)) for n in('SM_B_Textiles_v6','SM_B_OttomanThrow','SM_B_Bumper')]
 if arg('Do')=='precise':[precise(A.load_asset(B+p['new'])) for p in P]
 if arg('Do') in('save','turn','deep'):
  t='/Game/Drafts/v'+arg('As');assert __import__('re').fullmatch('Highrise' if arg('From')=='now' else 'v%s(_.*)?'%arg('From'),W().get_path_name().split('.')[0].rsplit('/',1)[1]),W().get_path_name();assert not A.does_asset_exist(t),t+' exists';deep() if arg('Do')=='deep' else [swap(p) for p in P] if arg('Do')=='save' else turn(P[0]['new'],arg('At'),float(arg('Yaw')));assert u.EditorLoadingAndSavingUtils.save_map(W(),t);print('B saved',t)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
