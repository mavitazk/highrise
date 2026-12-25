"""Several units in one Unreal start. -Unit=L01 (any) plus:
 -Import=U06:Drops2+Trim2,L06:Island2   loads those Blender parts, as import.py does
 -Save=L01:7,U05:7 -From=now -As=109     applies each unit's stage in turn and saves each as its own NEW draft (109, 110, ...). Stops at the first error."""
import sys,traceback,types,json
R='C:/Users/you/Documents/ChatGPT/Highrise/';sys.path.insert(0,R+'Source/Units/shared')
import unreal as u,unit as q
def fresh(unit):
 """Module `unit` as it would load for another -Unit."""
 s=open(R+'Source/Units/shared/unit.py',encoding='utf-8').read().replace('u.SystemLibrary.get_command_line()',repr('-Unit=%s'%unit));m=types.ModuleType('unit');exec(compile(s,'unit.py','exec'),m.__dict__);return m
def imports(unit,parts):
 cl='-Unit=%s -Pick=%s'%(unit,','.join(parts));sys.modules['unit']=fresh(unit);bad=[]
 def say(*a):print(*a);bad.extend(a if a[0]=='Error' else ())
 exec(compile(open(R+'Source/Units/shared/import.py',encoding='utf-8').read().replace('u.SystemLibrary.get_command_line()',repr(cl)),'import.py','exec'),{'__name__':'job','print':say})
 assert not bad,unit
def apply(jobs,after=lambda i,k:None):
 for i,(k,n) in enumerate(jobs):fresh(k).stages().apply(int(n),int(n));after(i,k)
if __name__=='__main__':
 try:
  P=lambda k:[x.split(':') for x in q.arg(k).split(',') if x]
  for k,p in P('Import'):imports(k,p.split('+'))
  if q.arg('Save'):
   n0=int(q.arg('As'));T=lambda i:'/Game/Drafts/v%d'%(n0+i);W=lambda:u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();J=P('Save')
   q.from_ok(W());assert not any(u.EditorAssetLibrary.does_asset_exist(T(i)) for i in range(len(J)))
   def save(i,k):assert u.EditorLoadingAndSavingUtils.save_map(W(),T(i));print('B saved',k,T(i))
   apply(J,save)
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
