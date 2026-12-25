"""Lays what build.py made over the approved unit, as measured in Unreal by measure.py. python Source/Units/layouts/compare.py L10
From points in every room it looks in all directions, at both versions. Every spot that is hit must have a surface of the other version close by. Reports the distances per kind of part, both ways, and writes <name>-compare.png."""
import os,sys,json;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../../Tools/python-libs'];import numpy as np;import plan
N=sys.argv[1];Q=plan.Plan(*sys.argv[1:]);D=os.environ['LOCALAPPDATA']+'/Temp/highrise/layouts/';at=np.array([Q.D['at']['x'],Q.D['at']['y'],plan.cw.HOMES['levels'][Q.D['at']['level']]['z']])
KIND=['wall','ceiling','floor','window','ledge','door frame']
def old():
    I=json.load(open(D+N+'.json'));b=open(D+N+'.bin','rb').read();o=0;T=[];K=[]
    for n,i,m,nv,nt,S,_ in I:
        V=np.frombuffer(b,'f4',nv*3,o).reshape(-1,3)-at;o+=nv*12;t=np.frombuffer(b,'i4',nt*3,o).reshape(-1,3);o+=nt*12;M=np.frombuffer(b,'i4',nt,o);o+=nt*4;s=np.array(S)[M]
        k=np.full(nt,-1)
        if n.endswith('_Shell'):k[s=='Wall_Paint']=0;k[s=='Floor_Wood']=2
        elif n.endswith(('_Ceiling','_Drops')):k[:]=1
        elif n.endswith('_Windows'):k[s!='Concrete']=3
        elif n.endswith('_Ledge'):k[s!='S_U02_Bead']=4
        elif 'DoorFrames' in n:k[:]=5
        T.append(V[t][k>=0]);K.append(k[k>=0])
    return np.concatenate(T).astype(float),np.concatenate(K)
def new():
    z=np.load(D+N+'-built.npz');T=[];K=[]
    for n in z.files:k={'Walls':0,'Ceiling':1,'Floor':2,'Windows':3,'Ledge':4,'DoorFrames':5}[n.rsplit('_',1)[1]];T.append(z[n]);K.append(np.full(len(z[n]),k))
    return np.concatenate(T).astype(float),np.concatenate(K)
def look(T,O,R):                                             # first triangle hit by each ray
    a,e,f=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];hit=np.full((len(R)),-1);far=np.full(len(R),1e9)
    for i in range(0,len(R),64):
        d=R[i:i+64,None];p=np.cross(d,f[None]);det=(e*p).sum(-1);ok=np.abs(det)>1e-9;inv=np.where(ok,1/np.where(ok,det,1),0);t=O[i:i+64,None]-a;u=(t*p).sum(-1)*inv;q=np.cross(t,e[None]);v=(d*q).sum(-1)*inv;w=(f*q).sum(-1)*inv
        w=np.where(ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(w>.05),w,1e9);j=w.argmin(1);far[i:i+64]=w[np.arange(len(j)),j];hit[i:i+64]=j
    return np.where(far<1e8,hit,-1),O+R*np.minimum(far,1e5)[:,None]
def near(P,T):                                               # distance from each point to the nearest triangle
    a,b,c=T[:,0],T[:,1],T[:,2];o=np.full(len(P),1e9);n=np.cross(b-a,c-a);l=np.linalg.norm(n,axis=1);g=l>1e-6;a,b,c,n=a[g],b[g],c[g],n[g]/l[g][:,None]
    for i in range(0,len(P),64):
        p=P[i:i+64,None];h=((p-a)*n).sum(-1);inside=np.ones(h.shape,bool);best=np.full(h.shape,1e9)
        for x,y in((a,b),(b,c),(c,a)):
            e=y-x;r=p-x;inside&=(np.cross(e[None],r)*n).sum(-1)>=-1e-6;t=np.clip((r*e).sum(-1)/np.maximum((e*e).sum(-1),1e-9),0,1);best=np.minimum(best,np.linalg.norm(r-t[...,None]*e,axis=-1))
        o[i:i+64]=np.where(inside,np.abs(h),best).min(1)
    return o
def near_(T,P):return near(P,T)
def par(fn,T,*Q):                                            # the same work in 8 processes
    J=[(fn if fn is look else near_,T)+tuple(q[i::8] for q in Q) for i in range(8)];r=list(POOL.map(run,J));o=[]
    for x in zip(*[a if isinstance(a,tuple) else(a,) for a in r]):
        y=np.empty((sum(map(len,x)),)+x[0].shape[1:],x[0].dtype)
        for i,q in enumerate(x):y[i::8]=q
        o.append(y)
    return o if len(o)>1 else o[0]
def run(j):return j[0](*j[1:])
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor;POOL=ProcessPoolExecutor(8)
    n=260;i=np.arange(n)+.5;ph=np.arccos(1-2*i/n);th=np.pi*(1+5**.5)*i;DIR=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1);O=[]
    for r in Q.R.values():
        for x0,x1,y0,y1 in r['boxes']:
            for x in np.linspace(x0,x1,2+int((x1-x0)//150))[:-1]+(x1-x0)/(1+int((x1-x0)//150))/2:
                for y in np.linspace(y0,y1,2+int((y1-y0)//150))[:-1]+(y1-y0)/(1+int((y1-y0)//150))/2:O+=[(x+.13,y+.17,z) for z in(60.3,175.7)]
    O=np.array(O);R=np.tile(DIR,(len(O),1));O=np.repeat(O,n,0);A,B=old(),new();bad=0;S={}
    for name,(T,K),(T2,_) in(('approved, missing in the new one',A,B),('new, not in the approved one',B,A)):
        h,P=par(look,T,O,R);g=h>=0;P,k=P[g],K[h[g]];d=par(near,T2,P);S[name]=(P,k,d);print(f'{name}: {len(P)} spots seen')
        for j,q in enumerate(KIND):
            m=k==j
            if m.any():
                e=d[m];w=P[m][e.argmax()];print(f'  {q:11} {m.sum():6} spots | 95% within {np.percentile(e,95):4.1f} cm | worst {e.max():5.1f} at {w.round(0)} | over 2 cm: {(e>2).sum()}');bad+=(e>2).sum() if j<3 else 0
    from PIL import Image,ImageDraw
    sc=1.6;im=Image.new('RGB',(1640,1230),'white');dr=ImageDraw.Draw(im)
    for T,c,w in((A[0][A[1]!=2],(215,60,40),5),(B[0][B[1]!=2],(20,20,20),1)):
        for z in(120.05,):
            for t in T:
                if t[:,2].min()<z<t[:,2].max():
                    p=[t[a]+(t[c_]-t[a])*(z-t[a][2])/(t[c_][2]-t[a][2]) for a,c_ in((0,1),(1,2),(2,0)) if (t[a][2]-z)*(t[c_][2]-z)<0]
                    if len(p)==2:dr.line([((v[0]+40)*sc,(v[1]+30)*sc) for v in p],fill=c,width=w)
    im.save(D+N+'-compare.png');print('WALLS, CEILINGS, FLOOR','all within 2 cm' if not bad else f'{bad} spots off by more than 2 cm')
    sys.exit(1 if bad else 0)
