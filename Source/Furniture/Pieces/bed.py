"""Bed with new bedding: frame, mattress and the two pillows come unchanged from SM_B_Bed4 (approved); the duvet and the turned-back sheet are new (photos 8677, 8678, 8746).
python drape.py duvet, then: blender -b --factory-startup -P bed.py [-- drape name] -> fbx/SM_B_Bed5.fbx"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);from padded import *
bpy.ops.wm.read_factory_settings(use_empty=True);nm=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'duvet';Z=np.load(H+f'/cache/{nm}.npz');cm=1/2.54;DV,SH='M_B_DuvetWeave','M_B_SheetCotton'
s=Mesh('SM_B_Bed5');old_part(s,H+'/../../Units/U02/fbx-b/SM_B_Bed4.fbx',['M_B_BirchPly','M_B_PlyDark2','M_B_PlyLight2','M_B_ShelfWhite','M_B_Nickel3'])
# ---------------------------------------------------------------- mattress and pillows: the pieces of the old sheet material behind or under the bedding, not the old folded sheet
def loose(fbx,mat):
    k=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=fbx);o=[x for x in bpy.data.objects if x not in k and x.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);nmz=[q.name.split('.')[0] for q in me.materials];V=np.array([v.co for v in me.vertices])/I;F=[tuple(f.vertices) for f in me.polygons if nmz[f.material_index]==mat];p=list(range(len(V)))
    def root(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for f in F:
        for q in f[1:]:p[root(q)]=root(f[0])
    G={}
    for f in F:G.setdefault(root(f[0]),[]).append(f)
    bpy.data.objects.remove(o);out=[]
    for g in G.values():ix=sorted({q for f in g for q in f});n={a:i for i,a in enumerate(ix)};out.append((V[ix],[tuple(n[a] for a in f) for f in g]))
    return out
for P,Fc in loose(H+'/../../Units/U02/fbx-b/SM_B_Bed4.fbx','M_B_Sheet'):
    lo,hi=P.min(0)/cm,P.max(0)/cm
    if lo[2]<20 or lo[1]>57:s.add(P,Fc,SH,uv=np.c_[P[:,0]+(20 if lo[1]>57 else 0),P[:,1]+P[:,2]*.8],sharp=80);print('KEPT',len(P),lo.round(0),hi.round(0))
# ---------------------------------------------------------------- duvet: finer grid, filled to a thickness that runs out at a rounded hem
def fine(A,k):                                               # smooth in-between points (Catmull-Rom)
    def one(A):
        n=len(A);x=np.linspace(0,n-1,(n-1)*k+1);i=np.minimum(x.astype(int),n-2);t=(x-i).reshape((-1,)+(1,)*(A.ndim-1));E=np.concatenate([2*A[:1]-A[1:2],A,2*A[-1:]-A[-2:-1]]);a,b,c,d=E[i],E[i+1],E[i+2],E[i+3];return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    return one(one(A).swapaxes(0,1)).swapaxes(0,1)
P=Z['P']/I;F=Z['F']/I;P2=fine(P,2);F2=fine(F,2);N=normals(P2);N*=np.sign(N[N.shape[0]//2,N.shape[1]//2,2]);T=float(Z['T'])*cm
def hemd(F):                                                 # distance to the hem in the flat pattern
    o=np.full(F.shape[:2],1e9)
    for L in(F[0],F[-1],F[:,0],F[:,-1]):
        for a,c in zip(L[:-1],L[1:]):d=c-a;t=np.clip(((F-a)@d)/(d@d),0,1);o=np.minimum(o,np.linalg.norm(F-a-t[...,None]*d,axis=-1))
    return o
e=hemd(F2);hh=T/2*np.sqrt(np.clip(1-(1-np.clip(e/(T*.62),0,1))**2,0,1));k=(hh<.05);hh=np.maximum(hh,.045)
s.grid(P2+N*hh[...,None],DV,F2,flip=False);c=(slice(None,None,2),slice(None,None,2));s.grid((P2-N*hh[...,None])[c],DV,F2[c]+[90,0],flip=True)
up,dn=P2+N*hh[...,None],P2-N*hh[...,None]                    # hem: closes the fine top to the coarser underside
nv,nu=up.shape[:2]
for sl,fl in((lambda k:(0,k),0),(lambda k:(nv-1,k),1),(lambda k:(k,0),1),(lambda k:(k,nu-1),0)):
    n=nu if sl(0)[0] in(0,nv-1) and sl(1)[0]==sl(0)[0] else nv;a=np.array([up[sl(k)] for k in range(n)]);b=np.array([dn[sl(k)] for k in range(0,n,2)]);uv=np.array([F2[sl(k)] for k in range(n)]);Q=np.r_[a,b];Fc=[(k,n+k//2,n+k//2+1,k+2,k+1) for k in range(0,n-1,2)];s.add(Q,[f[::-1] for f in Fc] if fl else Fc,DV,uv=np.r_[uv,uv[::2]+[0,.1]],sharp=80)
# ---------------------------------------------------------------- sheet turned back over the duvet: lies on it, hangs a little lower at the sides, rolls over the pillow edge down to the mattress
W=36*cm;gap=.13;vv=F2[:,F2.shape[1]//2,1];top=vv[-1];ds=np.unique(np.round(np.r_[np.arange(0,W,.35),W-3.1+np.array([-.16,-.08,0,.08,.16]),W-.12,W],4));jj=np.interp(top-ds,vv,np.arange(len(vv)))
def rows(A,j):i=np.clip(j.astype(int),0,len(A)-2);t=(j-i)[:,None,None];return A[i]*(1-t)+A[i+1]*t
B,Nb,Fb=rows(P2,jj),rows(N,jj),rows(F2,jj);x=Fb[...,0]
def wob(x,s):return np.sin(x/4.3+s)*.28+np.sin(x/9.3+s*.7)*.7
B=B.copy();j2=np.clip(jj[:,None]-wob(x[0],1.)[None]*.42*(ds/W)[:,None]**2,0,len(vv)-1.001);i=j2.astype(int);t=(j2-i)[...,None];col=np.arange(B.shape[1])[None].repeat(len(ds),0);B=P2[i,col]*(1-t)+P2[i+1,col]*t;Nb=nz(N[i,col]*(1-t)+N[i+1,col]*t);hb=np.interp(np.abs(x),[0,(np.abs(x).max()-T*.62),np.abs(x).max()],[T/2,T/2,T/2*.6])
dq=ds[:,None]+1.1*np.sin(x*.17+.6)+.55*np.sin(x*.41+2.)+.25*np.sin(x*.93);ridge=lambda p,w:np.exp(-((1-np.cos(p))/w));cr=.20*ridge(dq*1.55+.12*x,.35)*(.55+.45*np.sin(x*.23+1.))+.15*ridge(dq*2.5-.16*x+2.,.4)*(.5+.5*np.sin(x*.31+3.))+.08*ridge(dq*4.1+.3*x+1.,.5)*(.5+.5*np.sin(x*.52))
off=hb+gap+cr*(np.clip(ds/2,.2,1)*np.clip((W-ds)/2.2,.12,1))[:,None]-.05*np.exp(-((ds-(W-3.1))/.10)**2)[:,None];S=B+Nb*off[...,None]
ext=[]                                                      # sides: continue down past the duvet hem
for sg in(0,-1):
    d=nz(S[:,sg]-S[:,4 if sg==0 else -5]);d=nz(d*[.35,1,1]+[0,0,-.55]);ext.append(np.stack([S[:,sg]+d*q for q in(.35,.75,1.15+.0)],1))
wv=(wob(ds*1.7,3.)*.35)[:,None,None]*np.array([0,0,1.]);ext=[a+wv*np.array([.3,.7,1])[None,:,None] for a in ext]
S=np.concatenate([ext[0][:,::-1],S,ext[1]],1);xx=np.concatenate([x[:,:1]-np.array([1.15,.75,.35]),x,x[:,-1:]+np.array([.35,.75,1.15])],1)
row=S[0];nb=np.concatenate([Nb[:1,:1].repeat(3,1),Nb[:1],Nb[:1,-1:].repeat(3,1)],1)[0];mid=row-nb*(T/2+gap);RR=T/2+gap;fw=nz(np.cross(nb,np.gradient(row,axis=0)));fw*=np.sign(fw[len(fw)//2,1]);roll=[]
for a in np.radians([0,-14,-28,-42,-56,-70,-84,-98,-112]):roll.append(mid+fw*RR*np.sin(-a)*.85+nb*RR*np.cos(a))
last=roll[-1].copy();last[:,2]-=.35;last[:,1]-=.5;roll.append(last);roll=np.array(roll[1:])[::-1];Al=np.concatenate([roll,S]);dv=np.r_[-np.cumsum(np.full(len(roll),.42))[::-1],ds];uv=np.stack([np.concatenate([xx[:1].repeat(len(roll),0),xx]),dv[:,None].repeat(xx.shape[1],1)],-1)
nA=normals(Al);nA*=np.sign(nA[nA.shape[0]//2,nA.shape[1]//2,2]);th=.05;s.grid(Al+nA*th,SH,uv,flip=nA is None or True);s.grid(Al-nA*th,SH,uv+[70,0],flip=False)
for sl,fl in(((0,slice(None)),False),((-1,slice(None)),True),((slice(None),0),True),((slice(None),-1),False)):s.grid(np.stack([(Al+nA*th)[sl],(Al-nA*th)[sl]]),SH,np.stack([uv[sl],uv[sl]+[0,.1]]),flip=fl)
s.finish()
