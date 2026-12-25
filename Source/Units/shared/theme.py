"""Two finishes: even floors dark cabinets and light floor, odd floors light cabinets and dark floor. Colors of the light look: theme-light.json.
-Do=test  makes copies with the switch in /Game/U02Study/Theme (X_...), for pictures with capture.py -Themed=1. Nothing approved is touched.
-Do=live  puts the switch into the shared materials themselves and gives the closets a material of their own that stays dark. Only with the owner's editor closed."""
import unreal as u,json,os,traceback
R='C:/Users/you/Documents/ChatGPT/Highrise/';F='/Game/U02Study/Theme/';B='/Game/U02Study/B/';A=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
SWAP={'S_U02_Cabinet':'X_Cabinet','S_U02_Cabinet2':'X_Cabinet2','S_U02_Floor':'X_Floor'}
CLOSETS=('/Game/U02Study/U03/SM_B_U03_Closet','/Game/U02Study/L10/SM_B_L10_Closet')
def builder(folder):
 t=open(R+'Source/Units/U02/b_import.py',encoding='utf-8').read();a=t.index('MPC=A.load_asset');e=t.index("W=dict(tex='T_Weave'");g=dict(u=u,A=A,L=u.MaterialEditingLibrary,T=T,F=folder)
 old="texture=A.load_asset(F+tex)";assert old in t;exec(t[a:e].replace(old,"texture=A.load_asset('%s'+tex)"%B),g);return g['mat']
def switch():
 p=F+'MPC_Theme'
 if A.does_asset_exist(p):return
 m=T.create_asset('MPC_Theme',F[:-1],u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew());q=u.CollectionScalarParameter();q.set_editor_property('parameter_name','Light');q.set_editor_property('default_value',0.);m.set_editor_property('scalar_parameters',[q]);assert A.save_loaded_asset(m,False);print('B switch made')
def look(n):
 Z=json.load(open(R+'Source/Units/U02/study-materials.json'));k=dict(Z[n]);k.pop('light',None);k['size']=tuple(k['size']);return k
def show():
 n=[]
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  for c in a.get_components_by_class(u.StaticMeshComponent):
   for i,m in enumerate(c.get_materials()):
    k=m.get_name() if m else ''
    if k in SWAP and not a.get_actor_label().endswith('Closet'):q=A.load_asset(F+SWAP[k]);assert q,k;c.set_material(i,q);n.append(a.get_actor_label())
 print('B themed',sorted(set(n)))
def main(do):
 L=json.load(open(R+'Source/Units/shared/theme-light.json'));switch()
 if do=='test':
  for n,x in SWAP.items():builder(F)(x,light=L[n],**look(n));print('B test',x)
 if do=='live':
  stamp=lambda p:os.path.getmtime(R+'Apartment/Content'+p[5:]+'.uasset');b={B+n:stamp(B+n) for n in SWAP}
  builder(B)('S_U02_Closet',**look('S_U02_Cabinet2'));c=A.load_asset(B+'S_U02_Closet')
  for p in CLOSETS:
   b[p]=stamp(p);m=A.load_asset(p);i=[i for i,s in enumerate(m.static_materials) if s.material_interface and s.material_interface.get_name()=='S_U02_Cabinet2'];assert len(i)==1,(p,i);m.set_material(i[0],c);assert A.save_loaded_asset(m,False)
  for n in SWAP:builder(B)(n,light=L[n],**look(n))
  for p,t in b.items():assert stamp(p)>t,p+' was not written';print('B written',p)
if __name__=='__main__':
 try:
  import re;main(re.search(r'-Do=(\w+)',u.SystemLibrary.get_command_line()).group(1))
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
