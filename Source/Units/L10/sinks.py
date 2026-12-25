"""All bathroom vanities with the thin stone lip (kit.py, LIP). blender -b --factory-startup -P sinks.py -> fbx/ : U02 (2), U03 (2), L10 (1), each under a new name so older maps keep theirs."""
import os,sys
R='C:/Users/you/Documents/ChatGPT/Highrise/'
def load(p,cut="\nif __name__=='__main__'"):
    g={'__name__':'x','__file__':R+p};sys.argv=['blender','-P','x','--'];exec(compile(open(R+p,encoding='utf-8').read().split(cut)[0],p,'exec'),g);g['OUT']=R+'Source/Units/L10/fbx';return g
def out(g,name,fn):
    U=g['U'];s=U(name);old=U.finish
    U.finish=lambda q,*a,**k:None
    try:fn(s)
    finally:U.finish=old
    s.finish()
ONLY=sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else None   # -- SM_B_L10_BathVanity3 builds just that one
k=load('U03/kit.py')
if not ONLY:out(k,'SM_B_Bath1_Vanity3',lambda s:s.put(0,-966.7,0,k['vanity'],721.1,919,k['XT'],1));out(k,'SM_B_Bath2_Vanity3',lambda s:s.put(0,-664,0,k['vanity'],880.7,1012.2,(948.5,),-1))
for p,L in(('U03/u03_models.py',(('BathVanity','SM_B_U03_BathVanity2'),('PowderVanity','SM_B_U03_PowderVanity2'))),('L10/l10_models.py',(('BathVanity','SM_B_L10_BathVanity3'),))):
    g=load(p)
    for f,n in[q for q in L if not ONLY or q[1] in ONLY]:g['new']=lambda _,n=n:g['U'](n);g['A_'][f]()
