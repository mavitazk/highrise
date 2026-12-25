"""Cuts through the finished window models of build.py ("sets") and holds what stands there against the window list, on every side with glass. python Source/Units/layouts/check_sets.py 4704 [4709 ...] [-all]   -all prints every window"""
import os,sys,numpy as np
import plan
TMP=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Temp/highrise/layouts/';ALL='-all' in sys.argv;worst=0
def cut(T,q,depth,h=151.37):                                  # solid stretches along the glass, at this depth into the room and height
    i,j=(0,1) if q['up'] else (1,0);x=q['at']-q['sign']*depth;o=[]
    a=T[:,:,[i,2]]-[x,h];d=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]);k=np.abs(d)>1e-6;T,a,d=T[k],a[k],d[k]
    u=((-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(-a[:,0,1]))/d;v=((a[:,1,0]-a[:,0,0])*(-a[:,0,1])-(-a[:,0,0])*(a[:,1,1]-a[:,0,1]))/d;k=(u>=0)&(v>=0)&(u+v<=1);T,u,v=T[k],u[k],v[k]
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,j]                # north and south are swapped between Blender and here, so the faces are wound the other way round
    p=T[:,0,j]+u*(T[:,1,j]-T[:,0,j])+v*(T[:,2,j]-T[:,0,j]);r=[];c=0
    for y,g in sorted((round(float(y),2),-1 if m>0 else 1) for y,m in zip(p,n)):
        if c==0:y0=y
        c-=g
        if c==0:r.append([y0,y])
    assert c==0,'an open model';return r
def join(S,g=1.5):
    o=[]
    for a,b in sorted(S):
        if o and a-o[-1][1]<g:o[-1][1]=max(b,o[-1][1])
        else:o.append([a,b])
    return o
for name in [a for a in sys.argv[1:] if a[0]!='-']:
    P=plan.Plan(name);z=np.load(TMP+name+'-sets.npz');bad=0;seen=[];far=0;count=0
    for n in z.files:
        fl=[int(f) for f in n.split('Windows_')[1].split('_')];seen+=fl;A=z[n].astype(float)
        for f in fl:
            for q in P.sides:
                st=[(a,c) for a,c,_,k in P.stretches() if k is q]
                k=0 if q['up'] else 1;T=A[np.abs(A[:,:,k]-q['at']).max(1)<30];panel=[];sash=[]
                Q=plan.Plan(name,f)
                for a,c in st:                                # what the plan reader asks for here
                    W=Q.windows(a,c,q);s0=Q.start(a,c,q);g=1 if q['low'] else -1;panel+=[(tuple(sorted((s0+g*x,s0+g*y))),'panel') for x,y in W['panel']]+[(tuple(sorted((s0+g*x,s0+g*y))),'opening') for x,y in W['sash']]
                u=plan.cw.J['sides'][q['side']]['unreal'];w=plan.cw.wall(q['side'],f);at=lambda p:(p+q.get('shift',0))*u['direction']+u['from']-P.D['at'][u['axis']];free=lambda m,e=0:any(a+e<m<c-e for a,c in st)
                want=[('panel',at((x+y)/2)) for x,y in w['panel']]+[('opening',(at(x)+at(y))/2) for _,x,y in w['open']]
                for kind,m in want:
                    if not free(m,30):continue
                    e=min([abs((x+y)/2-m) for (x,y),t in panel if t==kind] or [999]);far=max(far,e);count+=1;bad+=e>8
                    if ALL or e>8:print(f"  {name} floor {f} {q['side']} {kind} at {m:.1f}: off {e:.1f}")
                solid=join(cut(T,q,2.013),1.);L=cut(T,q,-3.113);frames=[(a[0],b[1]) for a,b in zip(L,L[1:]) if 3<a[1]-a[0]<5 and 3<b[1]-b[0]<5 and 28<b[0]-a[1]<50]      # an opening window: two frame strips of 4 cm
                for (x,y),t in [w for w in panel if w[0][1]-w[0][0]>45]:                         # and it stands in the model: a panel closes the wall, an opening window has its two frames
                    m=(x+y)/2;there=any(p<=m<=r for p,r in solid) if t=='panel' else any(abs((p+r)/2-m)<3 for p,r in frames);bad+=not there
                    if not there:print(f"  {name} floor {f} {q['side']}: {t} at {m:.1f} is not in the model")
    if sorted(seen)!=P.G['floors']:bad+=1;print('  floors without a set or with two',seen)
    print('WINDOW SETS',name,f'fine, {count} windows, off by {far:.1f} cm at most' if not bad else f'{bad} NOT RIGHT');worst+=bad
sys.exit(1 if worst else 0)
