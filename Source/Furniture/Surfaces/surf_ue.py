"""Stage F in Unreal. -Do=assets: two-sided lamp shade and chair cloth, flat laptop and monitor. New assets only (/Game/U02Study/Surf).
-Do=apply: puts them on the open map without saving (for pictures). -Do=save -From=105 -As=106: the same, saved as a NEW map."""
import unreal as u,re,json,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';S='/Game/U02Study/Surf/';B='/Game/U02Study/B/';A=u.EditorAssetLibrary;L=u.MaterialEditingLibrary
cl=u.SystemLibrary.get_command_line();arg=lambda k,d='':(re.findall(r'-%s=([\w.,:/-]+)'%k,cl) or [d])[-1]
# Slightly uneven paint was tried and dropped on 24 December: doors looked smudged, and on walls it could not be seen.
TWO=('SM_B_StoolShade','SM_B_TaskChair3')                    # thin open strips: seen from both sides
def comps():return [(a,c) for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(u.StaticMeshComponent) if c.static_mesh]
def name(m):return m.get_name() if m else ''
def two(m):                                                  # a two-sided copy of a material (or of what an instance is made from)
 n=S+m.get_name()+'_2S'
 if A.does_asset_exist(n):return A.load_asset(n)
 if isinstance(m,u.MaterialInstanceConstant):              # the lamp glow is made from another material: only its two-sided switch is changed
  q=A.duplicate_asset(m.get_path_name().split('.')[0],n);o=q.get_editor_property('base_property_overrides');o.set_editor_property('override_two_sided',True);o.set_editor_property('two_sided',True);q.set_editor_property('base_property_overrides',o);L.update_material_instance(q);A.save_loaded_asset(q,False);print('B two-sided',n,q.get_base_material().get_name());return q
 assert isinstance(m,u.Material),m;q=A.duplicate_asset(m.get_path_name().split('.')[0],n);q.set_editor_property('two_sided',True);L.recompile_material(q);A.save_loaded_asset(q,False);print('B two-sided',n);return q
def desk():                                                  # laptop and monitor: flat faces must reflect flat. Edges sharper than 35 degrees get their own shading, large faces decide the rest
 n=S+'SM_B_Desk5'
 if A.does_asset_exist(n):return
 src=A.load_asset('/Game/U02Study/L10/SM_B_Desk4');G=u.GeometryScript_AssetUtils;d=u.DynamicMesh();G.copy_mesh_from_static_mesh(src,d,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
 o=u.GeometryScriptSplitNormalsOptions();o.set_editor_property('split_by_opening_angle',True);o.set_editor_property('opening_angle_deg',35.);o.set_editor_property('split_by_face_group',False);c=u.GeometryScriptCalculateNormalsOptions();c.set_editor_property('angle_weighted',True);c.set_editor_property('area_weighted',True)
 u.GeometryScript_Normals.compute_split_normals(d,o,c)
 assert A.duplicate_asset('/Game/U02Study/L10/SM_B_Desk4',n);q=A.load_asset(n);o=u.GeometryScriptCopyMeshToAssetOptions();o.set_editor_property('enable_recompute_normals',False);o.set_editor_property('enable_recompute_tangents',True);o.set_editor_property('replace_materials',False)
 G.copy_mesh_to_static_mesh(d,q,o,u.GeometryScriptMeshWriteLOD());print('B desk',src.get_num_triangles(0),q.get_num_triangles(0));A.save_loaded_asset(q,False)
SWAP={'SM_B_Desk4':'SM_B_Desk5'}      # the bedroom shelf is left alone: inside_out.py judged its four magazine files wrongly, and turning them made them dark
def assets():
 desk()
 for a,c in comps():
  if name(c.static_mesh) in TWO:[two(c.get_material(i)) for i in range(c.get_num_materials()) if not name(c.get_material(i)).endswith('_2S')]
def apply():
 need=[S+v for v in SWAP.values()];miss=[n for n in need if not A.does_asset_exist(n)];assert not miss,miss
 k=dict(two=0,desk=0)
 for a,c in comps():
  l=a.get_actor_label()
  if l.startswith(('City_','Ext_','View_')):continue
  n=name(c.static_mesh)
  if n in SWAP:
   M=[c.get_material(i) for i in range(c.get_num_materials())];c.set_static_mesh(A.load_asset(S+SWAP[n]));[c.set_material(i,m) for i,m in enumerate(M) if c.get_material(i)!=m];k['desk']+=1
  for i in range(c.get_num_materials()):
   m=name(c.get_material(i))
   if n in TWO and not m.endswith('_2S'):c.set_material(i,A.load_asset(S+m+'_2S'));k['two']+=1
 print('B applied',k);return k
if __name__=='__main__':
 try:
  W=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();print('B map',W.get_path_name())
  if arg('Do')=='assets':
   assets();apply()
  if arg('Do')=='apply':apply()
  if arg('Do')=='save':
   t='/Game/Drafts/v'+arg('As');assert __import__('re').fullmatch('Highrise' if arg('From')=='now' else 'v%s(_.*)?'%arg('From'),W.get_path_name().split('.')[0].rsplit('/',1)[1]) and not A.does_asset_exist(t);apply();assert u.EditorLoadingAndSavingUtils.save_map(W,t);print('B saved',t)
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
