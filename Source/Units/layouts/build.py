"""Builds the walls, ceilings, windows, window ledge and door frames of one plan file, with the parts of the U02 kit.
blender -b --factory-startup -P build.py -- L10 [floor]   (instead of a floor: sets = only the windows, one model for every different arrangement on the floors of this home)   -> %TEMP%/highrise/layouts/<name>/SM_B_<name>_Walls|Floor|Ceiling|Windows|Ledge|DoorFrames.fbx, and all triangles in <name>-built.bin for compare.py.
Room centimetres, floor at z=0, x and y as in the plan file; "at" in the file is where that corner stands in the tower."""
import os,sys
_l=__file__;_here=os.path.dirname(os.path.abspath(__file__));_k=os.path.join(_here,'..','U03','kit.py');__file__=_k;exec(open(_k,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_l
_t=open(os.path.join(_here,'..','shared','kitx.py'),encoding='utf-8').read();exec(_t[_t.index("PT='S_U02_Putty'"):]);exec(open(os.path.join(_here,'..','shared','premium.py'),encoding='utf-8').read())      # kitchens, closets and vanities of the later units
KIT=dict(globals());sys.path.insert(0,_here);import plan,numpy as np,json
a_=_arg[_arg.index('--')+1:];SETS='sets' in a_;Q=plan.Plan(*[q for q in a_ if q!='sets']);bad=Q.check()
if bad:print('Error',Q.name,bad);sys.exit(1)
TMP=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/layouts/';OUT=TMP+Q.file;os.makedirs(OUT,exist_ok=True);DONE=[];D=Q.D;HH=Q.H
def new(n):s=U(f'SM_B_{Q.file}_{n}');DONE.append(s.name);return s
def windowset(n,Q):
    w=new(n)
    for a,c,r,q in Q.stretches():w.put(*Q.put(a,c,q),window,Q.windows(a,c,q),c-a)
    w.finish()
def save(f):
    R=[]
    for n in DONE:
        a=b.data.objects[n].data;a.calc_loop_triangles();v=np.array([q.co for q in a.vertices])*[100,-100,100];R.append((n,v[np.array([t.vertices[:] for t in a.loop_triangles])]))
    np.savez(TMP+f,**{n:t for n,t in R});return sum(len(t) for _,t in R)
if SETS:
    for fl in Q.sets():windowset('Windows_'+'_'.join(map(str,fl)),plan.Plan(a_[0],fl[0]))
    print('BUILT sets',Q.name,Q.sets(),'triangles',save(Q.file+'-sets.npz'));sys.exit()
s=new('Walls');V,F=Q.shell();s.raw([(x*K,-y*K,z*K) for x,y,z in V],F,'Wall_Paint',False);s.finish()
X=[c for b in Q.blocks for c in b[:2]];Y=[c for b in Q.blocks for c in b[2:]];E=(min(X),max(X),min(Y),max(Y))
s=new('Floor');s.b(*E,-25,0,'Floor_Wood',0);s.finish()      # as thick as the ceiling: under a thin floor daylight comes in along the skirting
s=new('Ceiling');s.b(*E,HH,HH+25,'M_Ceiling_Paint',0)
for r in Q.R.values():
    if r['ceiling']<HH:
        for q in r['boxes']:s.b(*q,r['ceiling'],HH+.2,'M_Ceiling_Paint',0)
s.finish()
windowset('Windows',Q);s=new('Ledge');e=D['ledge']
for a,c,r,q in [(*g,r,q) for a,c,r,q in Q.stretches() for g in Q.ledges(a,c,q)]:      # where two sides meet in a corner, one of the two ledges stops at the other ("trim" in the plan file)
    t=q.get('trim',{});f=q.get('span',(0,D['size'][1 if q['up'] else 0]));lo=t.get('low',0) if abs(a-f[0])<.1 else 0;hi=t.get('high',0) if abs(c-f[1])<.1 else 0;x0,x1=(lo,hi) if q['low'] else (hi,lo);s.put(*Q.put(a,c,q),ledge2,c-a-x1,e,(),x0=x0,sd=e-r['soffit'] if 'soffit' in r else .5)
s.finish();s=new('DoorFrames')
for n,q in Q.O.items():
    up=Q.upright(q['wall']);b_=Q.W[q['wall']]['box'];w0,w1=(b_[0],b_[1]) if up else (b_[2],b_[3]);a,c,T=q['from'],q['to'],q['top'];k=q.get('frame','white')
    if k=='white':
        def fits(at,o):return not any(Q.solid(*((o,v) if up else (v,o)),100) for v in(at-CW+.3,at-CW/2,at-.5))              # room for the casing beside this wall?
        side=q.get('casing') or [int(fits(v,o)) for o in(w0-CT/2,w1+CT/2) for v in(a,c+CW)];door(s,'y' if up else 'x',a,c,w0,w1,T,sides=side)
    elif k=='entry':                                         # steel frame of the front door: lining through the wall, flat band on the room side
        room=any(b[0]<=w1+1<=b[1] and b[2]<=(a+c)/2<=b[3] for r in Q.R.values() for b in r['boxes']) if up else any(b[2]<=w1+1<=b[3] and b[0]<=(a+c)/2<=b[1] for r in Q.R.values() for b in r['boxes'])
        o0,o1=(w1,w1+1.8) if room else (w0-1.8,w0);l0,l1=(w0-.1,o1) if room else (o0,w1+.1);m='S_U02_EntryFrame';B=lambda u0,u1,p,q_,z0,z1,bev:s.b(*((p,q_,u0,u1) if up else (u0,u1,p,q_)),z0,z1,m,bev)
        for t in((a-7.5,a,0,T-2),(c,c+7.5,0,T-2),(a-7.5,c+7.5,T-2,T+6)):B(t[0],t[1],o0,o1,t[2],t[3],.15)
        for t in((a,a+2,0,T),(c-2,c,0,T),(a+1.9,c-1.9,T-2,T)):B(t[0],t[1],l0,l1,t[2],t[3],.05)
s.finish()
# ---------------------------------------------------------------- kitchen, baths, closets, trim: "parts" in the plan file
def island_m(s,L,D,**k):                                    # island for a mirrored kitchen: the microwave keeps its buttons on the right
    global microwave;w=microwave;microwave=lambda s,x0,x1,*a,**q:s.put(x0+x1,0,0,w,x0,x1,*a,mir=True,**q);island(s,L,D,**k);microwave=w
def niche(s,W,F):                                           # built-in of 5603 (U03/u03_models.py), here as shallow as the recess
    n=4 if W>100 else 2;q=W/n;base(s,0,W,F,top=85.6);fronts(s,[(i*q,i*q+q,10,85.2) for i in range(n)],F);pulls(s,[(x,71,True) for x in(q-4.1,q+4.1,3*q-4.1,3*q+4.1)[:n]],F);s.b(0,W,0,F+.6,85.6,90,'S_U02_Cabinet2',.15);shelves(s,0,W,(135,173,209),min(30,F-1),5,'S_U02_Cabinet2')
_isl={'island':island,'island6':island6,'isle':isle}
def _keep(n):                                              # an island that is made mirrored: the microwave in it is not
    def f(s,*a,**k):
        global microwave,microdrawer;w,v=microwave,microdrawer;t=lambda g:lambda s,x0,x1,*a,**q:s.put(x0+x1,0,0,g,x0,x1,*a,mir=True,**q);microwave,microdrawer=t(w),t(v);_isl[n](s,*a,**k);microwave,microdrawer=w,v
    return f
PARTS=D.get('parts',{});globals().update({k:v for k,v in KIT.items() if k not in('new','__file__','s','OUT','DONE') and not k.startswith('__')})      # the kit reads some of its own names (D, Q, F, ...) while it works
for n,L in PARTS.items():
    if n=='about':continue
    s=new(n)
    for f,*a in L:
        if f=='strip':strip(s,[tuple(p) for p in a[0]],*a[1:])
        elif f=='box':s.b(*a[0],*a[1:])
        elif f=='spots':spots(s,*a)
        elif f=='fan':fan(s,*a)
        elif f=='shower_':shower(s,*[tuple(v) if isinstance(v,list) else v for v in a[:5]],**{**dict(H=257,top=236,hinges=(101,),furr=False,ribs=False),**a[5]})
        else:x,y,yaw,q=a[:4];k=a[4] if len(a)>4 else {};g=globals()[f];at={n:v for n,v in k.items() if n in('ox','oy','z','mir')};k={n:v for n,v in k.items() if n not in at};g=_keep(f) if at.get('mir') and f in _isl else g;s.put(x,y,yaw,lambda s:g(s,*q,**k),**at)      # ox, oy, z, mir say how it stands, the rest belongs to the part
    s.finish()
Q=plan.Plan(*a_)
if os.environ.get('LOOK'):b.ops.wm.save_as_mainfile(filepath=os.environ['LOOK'])
print('BUILT all',Q.name,'floor',Q.floor,'triangles',save(Q.file+'-built.npz'))
