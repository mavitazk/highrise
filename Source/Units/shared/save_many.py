"""-Unit=L04 -Stages=1-5 -From=now -As=109 : applies the stages one after another to the open version and saves each as its own NEW draft: v109, v110, ..."""
import sys,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
try:
 import unreal as u,unit as q
 a,b=[int(k) for k in q.arg('Stages').split('-')];n0=int(q.arg('As'));T=lambda i:'/Game/Drafts/v%d'%(n0+i-a);W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 q.from_ok(W());assert not any(u.EditorAssetLibrary.does_asset_exist(T(i)) for i in range(a,b+1))
 st=q.stages()
 for i in range(a,b+1):st.apply(i,i);assert u.EditorLoadingAndSavingUtils.save_map(W(),T(i));print('B saved',T(i),'open now',W().get_path_name())
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
