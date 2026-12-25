"""Makes the new window sets of the furnished units, with the window of the U02 kit and a concrete pier outside behind every solid panel, as in their shells.
blender -b --factory-startup -P Source/Units/windows/models.py -- [unit ...]   -> %TEMP%/highrise/windows/fbx/SM_B_<unit>_Windows_<floors>.fbx"""
import os,sys
_l=__file__;_here=os.path.dirname(os.path.abspath(__file__));_k=os.path.join(_here,'..','U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l
sys.path.insert(0,_here);import sets as ST
OUT=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/windows/fbx';os.makedirs(OUT,exist_ok=True)
def piers(s,W):
    for a,c in W['panel']:s.b(a-2,c+2,-GS-1.5-22,-GS-1.55,30,275,'Concrete',0)
for u in _arg[_arg.index('--')+1:] or ST.UNITS:
    for fl,st in ST.sets(u):
        if st is None:continue
        s=U(f"SM_B_{u}_Windows_{'_'.join(map(str,fl))}")
        for x,y,r,L,W in st:s.put(x,y,r,window,W,L);s.put(x,y,r,piers,W)
        s.finish();print('BUILT',s.name)
