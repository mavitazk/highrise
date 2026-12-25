"""-Unit=L10 -Tag=v33 [-Stages=1-5] : writes checks/actors-<tag>.json of the unit. With -Stages the stages are tried on the open map first. Never saves a map."""
import sys,json,os,traceback
sys.path.insert(0,'C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/shared')
try:
 import unit as q
 if q.arg('Stages'):a,b=q.arg('Stages').split('-');q.stages().apply(int(b),int(a))
 r=q.record();os.makedirs(q.OUT+'checks',exist_ok=True);json.dump(r,open(q.OUT+'checks/actors-%s.json'%q.tag_ok(q.arg('Tag')),'w'));print('B actors',len(r))
except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
