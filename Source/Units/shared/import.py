"""Imports <unit>/fbx/SM_B_<unit>_*.fbx (-Unit=L04 -Pick=a,b) to the unit's own asset folder, puts materials on by slot name and makes the parts solid. -Mats=1 also (re)builds the unit's materials.json. Touches nothing outside that folder."""
import unreal as u,os,glob,re,sys,json,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared');import unit as q_;D=q_.HOME.rstrip('/');F=q_.C['assets'];A=u.EditorAssetLibrary;sys.path.insert(0,D+'/../U02');import study_swaps as w
cl=u.SystemLibrary.get_command_line();P=re.search(r'-Pick=([\w,]+)',cl);P=P.group(1).split(',') if P else []
X={'Concrete':next(str(s.material_interface.get_path_name()).split('.')[0] for s in A.load_asset(q_.C['old_shell']).static_materials if 'Concrete' in str(s.material_slot_name)+s.material_interface.get_name()),'M_U02_Glass':'/Game/U02Study/C/M_U02_Glass'}
def find(n):
 if n in X:return X[n]
 if n in w.ALIAS:return w.ALIAS[n]
 for f in(F,w.B):
  if A.does_asset_exist(f+n):return f+n
 q=[str(d.package_name) for d in u.AssetRegistryHelpers.get_asset_registry().get_assets(u.ARFilter(package_paths=['/Game'],recursive_paths=True,class_paths=[u.TopLevelAssetPath('/Script/Engine','Material'),u.TopLevelAssetPath('/Script/Engine','MaterialInstanceConstant')])) if str(d.asset_name)==n]
 q=[p for p in q if 'Test' not in p];assert len(q)==1,(n,q);X[n]=q[0];return q[0]
try:
 if '-Mats=' in cl:
  import types
  t=open(D+'/../U02/b_import.py',encoding='utf-8').read();a=t.index("MPC=A.load_asset");e=t.index("W=dict(tex='T_Weave'");g=dict(u=u,A=A,L=u.MaterialEditingLibrary,T=u.AssetToolsHelpers.get_asset_tools(),F=F)
  t=t[a:e].replace("texture=A.load_asset(F+tex)","texture=A.load_asset('%s'+tex)"%w.B);exec(t,g)
  for n,k in json.load(open(D+'/materials.json')).items():
   if 'size' in k:k['size']=tuple(k['size'])
   g['mat'](n,**k);print('B material',n)
 fb=[D+'/fbx/%s.fbx'%(n if n.startswith('SM_') else 'SM_B_%s_'%q_.U+n) for n in P];ts=[]
 for f in fb:
  assert os.path.exists(f),f;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():o.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=f,destination_path=F[:-1],automated=True,replace_existing=True,save=False,options=o).items():t.set_editor_property(k,v)
  ts.append(t)
 if ts:u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
 for f in fb:
  m=A.load_asset(F+os.path.basename(f)[:-4]);b=m.get_bounding_box();n=[str(s.material_slot_name) for s in m.static_materials]
  if 'Closet' in m.get_name() and 'S_U02_Cabinet2' in n:n[n.index('S_U02_Cabinet2')]='S_U02_Closet'   # closet systems stay dark on every floor
  for i,k in enumerate(n):m.set_material(i,A.load_asset(find(k)))
  m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);A.save_loaded_asset(m,False)
  print('B mesh',m.get_name(),m.get_num_triangles(0),[round(v,1) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)],n)
 print('B other materials',X)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
