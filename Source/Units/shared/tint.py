"""The planes outside a unit's windows that keep the view from washing out, from "shades" in the unit's settings. For use in a unit's stages.py: tint(settings). u02_daylight.py finds them by name and sets how dark they are."""
import json,os,sys
R='C:/Users/you/Documents/ChatGPT/Highrise/'
def tint(C):
 sys.path.insert(0,R+'Source/City');import swaps
 d=os.path.expanduser('~').replace('\\','/')+'/AppData/Local/Temp/highrise/'+C['unit']+'/checks/';os.makedirs(d,exist_ok=True);p=d+'shades.json';json.dump({'shade:'+k:v for k,v in C['shades'].items()},open(p,'w'));return swaps.apply(p)
if __name__=='__main__':                                    # test: the planes on the open map, recorded, never saved
 import traceback
 try:
  sys.path.insert(0,R+'Source/Units/shared');import unit as q
  print('B tint',tint(q.C));json.dump(q.record(),open(q.OUT+'checks/actors-%s.json'%q.tag_ok(q.arg('Tag')),'w'))
 except Exception:print('Error',traceback.format_exc().replace('\n',' | '))
