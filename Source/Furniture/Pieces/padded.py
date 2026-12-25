"""Upholstered panels: a sheet given as a grid of middle points, padded to a thickness, with a rolled edge and stitched seams (from swivel_chair.py, made general)."""
from common import *
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def normals(P):
    a=np.gradient(P,axis=1);b=np.gradient(P,axis=0);return nz(np.cross(a,b))
def bent(th0,th1,lf,bend,L=40.,n=1600):                      # level cut of a bent panel: heading turns slowly to th0 at arc lf, then by th1 over the bend. Arrays over height -> tables X,Y (nz,n)
    l=np.linspace(0,L,n);th0,th1,lf,bend=[np.atleast_1d(np.asarray(v,float))[:,None] for v in(th0,th1,lf,bend)]
    h=th0*np.clip(l/(lf-bend/2),0,1)+(th1-th0)*sm((l-(lf-bend/2))/bend);d=l[1]-l[0];c=lambda f:np.concatenate([np.zeros((f.shape[0],1)),np.cumsum((f[:,1:]+f[:,:-1])/2*d,1)],1);return l,c(np.cos(h)),-c(np.sin(h))
class Panel:                                                 # zt: heights of the tables; yc(z): middle of the back
    def __init__(p,zt,th0,th1,lf,bend,yc,L=40.):p.zt=np.asarray(zt,float);p.l,p.X,p.Y=bent(th0,th1,lf,bend,L);p.yc=yc
    def at(p,l,z):
        a=np.abs(l);fz=np.clip(np.interp(z,p.zt,np.arange(len(p.zt))),0,len(p.zt)-1.0001);fl=np.clip(a/p.l[1],0,len(p.l)-1.0001);i,j=fz.astype(int),fl.astype(int);u,v=fz-i,fl-j
        g=lambda T:(T[i,j]*(1-u)+T[i+1,j]*u)*(1-v)+(T[i,j+1]*(1-u)+T[i+1,j+1]*u)*v
        return np.stack([np.sign(l)*g(p.X),p.yc(z)+g(p.Y),z],-1)
    def end(p,z,y):                                          # arc at which the panel reaches depth y
        k=np.linspace(0,p.l[-1],4000);Y=p.at(k,np.full(4000,float(z)))[:,1];return float(np.interp(-y,-Y,k))
def padded(s,MID,Nn,T,m,L2,seam=None,rim=None,SQ=2.4,puff=.05,flip=False,uv0=(0,0),rimp=.74):
    """MID[j][i]: middle sheet, Nn: normals toward the outside face, L2[j][i]: (arc,height) in inches for the weave. seam: groove depth per grid point on the inside and outside (two arrays), rim: strength of the seam along the edge (per grid point)"""
    h=T/2;nj,ni=MID.shape[:2];z0=np.zeros((nj,ni));si,so=(z0,z0) if seam is None else seam;w=np.linspace(-1,1,nj)[:,None];q=np.linspace(-1,1,ni)[None];pf=puff*(1-w**4)*(1-q**6)
    U=np.asarray(L2,float);s.grid(MID+Nn*(h+pf-so)[...,None],m,U+uv0,flip=not flip);s.grid(MID-Nn*(h+pf-si)[...,None],m,U+np.array(uv0)+[90,0],flip=flip)
    lp=[(0,i) for i in range(ni)]+[(j,ni-1) for j in range(1,nj)]+[(nj-1,i) for i in range(ni-2,-1,-1)]+[(j,0) for j in range(nj-2,0,-1)]
    J=np.array([p[0] for p in lp]);K=np.array([p[1] for p in lp]);B,N=MID[J,K],Nn[J,K];tan=nz(np.roll(B,-1,0)-np.roll(B,1,0))
    for _ in range(6):tan=nz(tan+.5*(np.roll(tan,1,0)+np.roll(tan,-1,0)))
    E=nz(np.cross(N,tan));E=-E if ((B-MID.reshape(-1,3).mean(0))*E).sum()<0 else E;arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]
    ph=np.sort(np.r_[np.linspace(-np.pi/2,np.pi/2,25),rimp+np.array([-.1,-.06,-.03,.03,.06,.1])]);R=[];f=np.zeros(len(B)) if rim is None else rim[J,K]
    for p in ph:
        c,v=np.cos(p)**(2/SQ),np.sign(p)*abs(np.sin(p))**(2/SQ);g=(so if p>0 else si)[J,K]+f*(.06*np.exp(-((p-rimp)/.045)**2)+.02*np.exp(-((p-rimp)/.2)**2));R.append(B+E*(c*(h-np.maximum(g,0)))[:,None]+N*(v*(h-g)+np.sign(v)*pf[J,K])[:,None])
    R=np.array(R);uv=np.stack([np.broadcast_to(arc,(len(ph),len(arc))),np.broadcast_to((ph*h)[:,None],(len(ph),len(arc)))],-1)+np.array(uv0)+[0,60]
    R=np.concatenate([R,R[:,:1]],1);uv=np.concatenate([uv,uv[:,-1:]+[.2,0]],1);s.grid(R,m,uv,flip=not flip)
def leaf(P,lo,hi,yend,nw=45,nu=151,keep=9.,extra=()):        # grid on a Panel: heights lo..hi (functions of arc and depth), ends where the depth table yend=(z list,y list) says
    w=np.sin(np.linspace(-np.pi/2,np.pi/2,nw));u=np.linspace(-1,1,nu);zz=lambda l,y,v:(lo(l,y)+hi(l,y))/2+(hi(l,y)-lo(l,y))/2*v
    Le=[]
    for v in w:
        z=20.
        for _ in range(8):l=P.end(z,np.interp(z,*yend));z=float(zz(l,np.interp(z,*yend),v))
        Le.append(l)
    Lm=max(Le);u=np.unique(np.r_[u,[g*(e/Lm) for g in(-1,1) for e in extra]]);u=u[np.r_[True,np.diff(u)>.0012]];D=np.empty((nw,len(u)));Z=np.empty_like(D)
    for j,v in enumerate(w):a=np.abs(u*Lm);k0=min(Lm-keep,Le[j]-2);D[j]=np.sign(u)*np.where(a>k0,k0+(a-k0)*(Le[j]-k0)/(Lm-k0),a)
    Z[:]=20.
    for _ in range(6):Q=P.at(D,Z);Z=zz(np.abs(D),Q[...,1],w[:,None])
    return P.at(D,Z),D,Z
groove=lambda d,a=.07:a*np.exp(-(d/.06)**2)+a*.35*np.exp(-(d/.5)**2)
def old_part(s,fbx,mats,move=(0,0,0),rename=None):           # take the faces of some materials from an earlier model as they are
    import bpy as b_
    k=set(b_.data.objects);b_.ops.import_scene.fbx(filepath=fbx);o=[x for x in b_.data.objects if x not in k and x.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);uvl=me.uv_layers[0].data;nm=[q.name.split('.')[0] for q in me.materials];V=[]
    for a in mats:
        ids={};P=[];F=[];UV=[];M=(rename or {}).get(a,a)
        for f in me.polygons:
            if nm[f.material_index]!=a:continue
            F.append([ids.setdefault(i,len(ids)) for i in f.vertices]);UV.append([(uvl[l].uv[0],uvl[l].uv[1]) for l in f.loop_indices])
        P=np.empty((len(ids),3))
        for i,j in ids.items():P[j]=np.array(me.vertices[i].co)/I+move
        o0=len(s.V);s.V.extend(map(tuple,P));s.mats.append(M) if M not in s.mats else None
        for f,q in zip(F,UV):s.F.append([o0+i for i in f]);s.M.append(s.mats.index(M));s.sharp.append(40);s.UV.append(q)
        V.append(P)
    b_.data.objects.remove(o);return V
