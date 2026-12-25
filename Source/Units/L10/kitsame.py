"""Proves an extended kit still builds every U03 part corner for corner. blender -b --factory-startup -P kitsame.py -- old_kit.py"""
import sys,os,hashlib
A=sys.argv[sys.argv.index('--')+1];D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/U03/'
def build(kit):
    t=open(D+'u03_models.py',encoding='utf-8').read().replace("'kit.py')","%r)"%kit).replace("\nif __name__=='__main__'","\nif 0");g={'__name__':'x','__file__':D+'u03_models.py'};sys.argv=[A,'-P','x','--'];exec(compile(t,'u03','exec'),g);R={}
    def fin(s,*a,**k):
        R[s.name]=[(o.data.materials[0].name,[tuple(round(c,6) for c in v.co) for v in o.data.vertices]) for o in s.o];s.o=[]
    for c in g['U'].__mro__[:-1]:
        if 'finish' in c.__dict__:c.finish=fin
    for n,f in g['A_'].items():f()
    return R
a,b=build(A),build(D+'kit.py');bad=[n for n in a if a[n]!=b.get(n)];print('KIT U03 parts',len(a),'pieces',sum(map(len,a.values())),'different',bad)
