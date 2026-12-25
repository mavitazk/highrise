"""-Unit=L04 -Stage=1 -From=now -As=109 : applies one stage to the open version and saves it as the NEW draft /Game/Drafts/v109."""
import sys,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
try:
 import unreal as u,unit as q
 n=int(q.arg('Stage'));t=q.draft(q.arg('As'));w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 q.from_ok(w)
 q.stages().apply(n,n);assert u.EditorLoadingAndSavingUtils.save_map(w,t);print('B saved',t)
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
