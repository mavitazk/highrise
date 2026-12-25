"""Fits the upholstered shell to the maker's silhouettes: a smooth closed surface of rings (inside of the rim -> rolled edge -> seam -> outside -> bottom), symmetric, inches. -> shell.npy (control points), overlay pictures."""
import numpy as np,json,sys,cv2
from PIL import Image
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from cams import proj,P
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad"
# half loops, top centre -> front centre
E=[(0,37.8,35.1),(4.5,37.7,35.0),(8.3,37.2,34.6),(10.6,36.5,34.0),(11.9,35.6,32.7),(12.5,34.5,30.8),(13.1,32.9,27.7),(13.7,31.3,24.8),(14.2,29.8,22.4),(14.7,28.6,20.8),(15.5,27.0,19.9),(16.3,24.6,19.4),(17.1,21.5,19.2),(17.7,17.5,19.0),(17.95,13.5,18.6),(17.8,10,17.7),(17.1,6.8,16.2),(15.8,4.0,14.7),(13.3,1.9,13.6),(9.2,.7,13.15),(4.6,.1,12.95),(0,0,12.85)]
U=[(0,32.6,24),(4.4,32.5,24),(8.1,32.1,23.8),(10.4,31.6,23.6),(11.9,30.9,23.3),(12.8,30.0,22.5),(13.3,29,21),(13.7,28,19.3),(14,27.1,18),(14.3,26.2,17),(14.9,24.9,16.2),(15.6,23,15.7),(16.2,20.4,15.4),(16.8,17,15.3),(17,13.7,15.2),(16.9,10.9,14.9),(16.2,8.1,14.2),(14.8,5.6,13.4),(12.4,3.6,12.7),(8.6,2.5,12.4),(4.3,2,12.4),(0,1.9,12.4)]
Lw=[(0,28,14.2),(4.2,28,14.1),(7.6,27.6,14),(9.6,27.2,13.9),(11.2,26.6,13.8),(12.2,25.9,13.6),(12.8,25,13.3),(13.2,24.1,13),(13.5,23.1,12.8),(13.6,22,12.6),(13.8,20.7,12.4),(14,19.1,12.2),(14.2,17.3,12.1),(14.4,15.1,12),(14.3,12.9,12),(13.9,10.9,12),(13,9,12),(11.5,7.3,11.8),(9.3,6,11.7),(6.4,5.2,11.7),(3.2,4.9,11.7),(0,4.8,11.8)]
Bt=[(0,25,9.5),(3.7,24.9,9.5),(6.6,24.5,9.5),(8.2,24.1,9.5),(9.4,23.5,9.5),(10.2,22.8,9.5),(10.7,22,9.6),(11,21.2,9.7),(11.2,20.3,9.8),(11.2,19.4,9.9),(11.2,18.5,10),(11.2,17.4,10.1),(11.2,16.2,10.2),(11,14.8,10.4),(10.7,13.4,10.5),(10.1,12,10.6),(9.2,10.7,10.7),(8,9.6,10.8),(6.4,8.8,10.9),(4.4,8.4,11),(2.2,8.2,11.1),(0,8.1,11.2)]
POLE=np.array([0,15.5,9.65])
n=len(E);NU=2*n-2;mir=np.array([-1,1,1.])
full=lambda H:np.vstack([H,(np.asarray(H)[1:-1]*mir)[::-1]])
def init():
    e,u,l,b=map(full,(E,U,Lw,Bt));t=np.roll(e,-1,0)-np.roll(e,1,0);nz=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True);d=nz(e-u);k=nz(np.cross(t,d));k*=np.sign(((np.array([0,17,22])-e)*k).sum(-1,keepdims=True))
    q=POLE+(b-POLE)*.45;return np.array([e-5*d+1.6*k,e-1.7*d+1.85*k,e+.1*d+1.75*k,e+.6*d+.55*k,e,e+(u-e)*.4,u,l,b,q,np.repeat(POLE[None],NU,0)])
NAMES=['in','lip','front','edge','seam','out','U','L','B','Q','pole']
def bs(t,m,per):                                             # cubic B-spline weights on m control points
    i=int(np.floor(t));f=t-i;w=[(1-f)**3/6,(3*f**3-6*f*f+4)/6,(-3*f**3+3*f*f+3*f+1)/6,f**3/6];r={}
    for a,c in zip(w,range(i-1,i+3)):
        if per:r[c%m]=r.get(c%m,0)+a
        elif c<0:r[0]=r.get(0,0)+2*a;r[1]=r.get(1,0)-a
        elif c>m-1:r[m-1]=r.get(m-1,0)+2*a;r[m-2]=r.get(m-2,0)-a
        else:r[c]=r.get(c,0)+a
    return r
def basis(TV,TU,nr,nu=NU):
    I=[];J=[];W=[];k=0
    bu=[bs(t,nu,True) for t in TU]
    for v in TV:
        bv=bs(v,nr,False)
        for a in bu:
            for r,x in bv.items():
                for c,y in a.items():I.append(k);J.append(r*nu+c);W.append(x*y)
            k+=1
    return sp.csr_matrix((W,(I,J)),(k,nr*nu))
def views():
    c=json.load(open('spin.json'));z=np.load('masks.npz');o=[(f'spin{k:02d}',c[k],z['M'][k],z['C'][k]) for k in range(23)];e=json.load(open('cams.json'))['cams']
    for k in e:
        a=np.array(Image.open(f'{S}/ref/FD1-LNGCHA-{k}.png').convert('RGB')).astype(int);s=a.sum(-1);L=(s<705)&(s>270);L=cv2.morphologyEx(L.astype('u1'),cv2.MORPH_OPEN,np.ones((5,5)));
        nn,lab,st,_=cv2.connectedComponentsWithStats(L);L=lab==1+st[1:,4].argmax();D=s<=270;L=cv2.morphologyEx(L.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))>0;o.append((k,e[k],L|D,L))
    return o
def edges(M,C,step):
    s=M.shape[0];cs,_=cv2.findContours(C.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=len)[:,0,:].astype(float);dark=cv2.dilate((M&~C).astype('u1'),np.ones((int(s/90)|1,)*2));w=int(s/170)
    sm=lambda a:np.stack([np.convolve(np.r_[a[-w:,i],a[:,i],a[:w,i]],np.ones(2*w+1)/(2*w+1),'valid') for i in(0,1)],1)
    q=sm(c);t=np.roll(q,-3,0)-np.roll(q,3,0);nn=np.stack([t[:,1],-t[:,0]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    a=c+nn*4;a=a.round().astype(int).clip(0,s-1)
    if C[a[:,1],a[:,0]].mean()>.5:nn=-nn
    i=np.arange(0,len(c),step);i=i[dark[c[i,1].astype(int),c[i,0].astype(int)]==0];return c[i]+.5,nn[i]
if __name__=='__main__':
    X0=init();nr=len(X0);X=X0.copy();V=views();TU=np.arange(0,NU,.25);TV=np.r_[np.arange(0,5,.2),np.arange(5,nr-1.01,.25)];Bm=basis(TV,TU,nr)
    B_=[edges(M,C,max(3,M.shape[0]//220)) for _,_,M,C in V];print('edge points',sum(len(b[0]) for b in B_))
    dr=json.load(open('drawing.json'));DV=[]
    for nm,ax3 in(('side',1),('front',0)):
        q=np.array(dr[nm]);L=np.linalg.norm(np.diff(q,axis=0),axis=1);pp=[];mm=[]
        ar=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(q,np.roll(q,-1,0))) if nm=='side' else -1
        for a,b,l in zip(q,q[1:],L):
            d=(b-a)/l;m=np.array([d[1],-d[0]])*(1 if ar>0 else -1)
            for f in np.arange(.15,l,.3):pp.append(a+d*f);mm.append(m)
        DV.append((nm,ax3,np.array(pp),np.array(mm)))
    from cams import IX
    from scipy.optimize import least_squares
    LEG=np.array(json.load(open('cams.json'))['legs']);LEG0=LEG.copy();low=None;KEEP={}
    def lows():
        o=[]
        for k in range(23):M=V[k][2];y=np.where(M.any(1))[0].max();xx=np.where(M[y-3:y+1].any(0))[0];o.append((xx.mean(),y+1))
        return np.array(o)
    low=lows();FT=np.array([(g*LEG[i],LEG[i+1],0) for g in(-1,1) for i in(0,6)])
    def recam():
        nonlocal_=0
        def legs(L):                                        # the legs, from every picture; the drawing only as a weak guide
            L=np.array(L);o=[(L-LEG0)*2.]
            for i in range(23,27):
                nm=V[i][0];s0,Q=P[nm];X_=np.array([(L[IX[a]]*g,L[IX[a]+1],L[IX[a]+2]) for a,g in Q]);o.append(((proj(V[i][1],X_,1024)-np.array(list(Q.values()))/s0*1024)).ravel())
            ft=np.array([(g*L[i],L[i+1],L[i+2]) for g in(-1,1) for i in(0,6)])
            for k in range(23):q=proj(V[k][1],ft,1024);j=q[:,1].argmax();e=q[j]-low[k];e[0]*=k not in(0,16);o.append(e)
            return np.concatenate(o)
        LEG[:]=least_squares(legs,LEG,loss='soft_l1',max_nfev=40).x;FT[:]=[(g*LEG[i],LEG[i+1],LEG[i+2]) for g in(-1,1) for i in(0,6)]
        def sil(cam,K):X_,p,m=K;return ((proj(cam,X_,1024)-p)*m).sum(1)*.35
        c0=np.array(V[0][1]);c1=np.array(V[1][1]);v0=np.r_[c0[0],c1[0]-c0[0],c0[1:]];mk=lambda v,k:np.r_[v[0]+v[1]*k,v[2:]]
        def f(v):
            o=[]
            for k in range(23):
                cam=mk(v,k);q=proj(cam,FT,1024);j=q[:,1].argmax();e=(q[j]-low[k])*1.5;e[0]*=k not in(0,16);o+=[e,sil(cam,KEEP[V[k][0]])]
            return np.r_[np.concatenate(o),v[5]*2]
        r=least_squares(f,v0,loss='soft_l1',x_scale=np.maximum(np.abs(v0),.05),max_nfev=30).x
        for k in range(23):V[k]=(V[k][0],list(mk(r,k)),*V[k][2:])
        for i in range(23,27):
            nm=V[i][0];s0,Q=P[nm];X_=np.array([(LEG[IX[a]]*g,LEG[IX[a]+1],LEG[IX[a]+2]) for a,g in Q]);pq=np.array(list(Q.values()))/s0*1024
            v=np.array(V[i][1]);r2=least_squares(lambda c:np.r_[((proj(c,X_,1024)-pq)*1.5).ravel(),sil(c,KEEP[nm]),c[4]/3],v,loss='soft_l1',x_scale=np.maximum(np.abs(v),.05),max_nfev=40).x;V[i]=(nm,list(r2),*V[i][2:])
        return np.round([np.degrees(r[0]),np.degrees(r[1]),np.degrees(r[2]),*r[3:]],2)
    # symmetry: unknowns are the half net
    idx=np.array([i if i<n else NU-i for i in range(NU)]);sg=np.array([1. if i<n else -1. for i in range(NU)])
    H=lambda x:np.stack([x[...,0][:,idx]*sg,x[...,1][:,idx],x[...,2][:,idx]],-1)
    def seams():
        try:return json.load(open('seam.json'))
        except FileNotFoundError:return {}
    SE=seams();Bs=basis([4.],np.arange(0,NU,.05),nr)
    x=X[:,:n].copy();N3=nr*n*3
    def lin(rows):                                          # rows: (weights over full net as csr row, 3-vector g) -> csr over half unknowns
        pass
    D=[]                                                     # fairness on the change from the start shape, both directions, plus a little absolute smoothness
    def dd(kind):
        I=[];J=[];W=[];k=0
        for r in range(nr):
            for c in range(NU if kind=='u' else NU):
                if kind=='u':T=[(r,(c-1)%NU,1),(r,c,-2),(r,(c+1)%NU,1)]
                else:
                    if r in(0,nr-1):continue
                    T=[(r-1,c,1),(r,c,-2),(r+1,c,1)]
                for a,b,w in T:I.append(k);J.append(a*NU+b);W.append(w)
                k+=1
        return sp.csr_matrix((W,(I,J)),(k,nr*NU))
    Du,Dv=dd('u'),dd('v')
    ax=[]                                                    # full net coordinate a = Sx[a] @ half unknowns
    for a in range(3):
        I=np.arange(nr*NU);J=(np.repeat(np.arange(nr),NU)*n+np.tile(idx,nr))*3+a;W=np.tile(sg if a==0 else np.ones(NU),nr);ax.append(sp.csr_matrix((W,(I,J)),(nr*NU,N3)))
    IT=56
    for it in range(IT):
        full_=H(x).reshape(-1,3);pts=Bm@full_;A=[];R=[];T=max(9,45*.93**it);tot=[]
        for (nm,cam,M,C),(b,nn) in zip(V,B_):
            s=M.shape[0];q=proj(cam,pts,s);k=s/1024;eps=1e-3;Jp=np.stack([(proj(cam,pts+eps*np.eye(3)[a],s)-q)/eps for a in range(3)],-1)   # n,2,3
            sel=[];rr=[];gg=[];kp=[]
            for p,m in zip(b,nn):
                d=q-p;t=np.abs(d[:,0]*-m[1]+d[:,1]*m[0]);h=d@m;c=(t<5*k)&(np.abs(h)<T*k*1.3)
                if not c.any():continue
                ii=np.where(c)[0];j=ii[(h[ii]).argmax()]
                if abs(h[j])>T*k:continue
                sel.append(j);rr.append(h[j]/k);gg.append(m@Jp[j]/k);kp.append((pts[j],p/k,m))
            if not sel:continue
            KEEP[nm]=tuple(np.array(a) for a in zip(*kp))
            gg=np.array(gg);rr=np.array(rr);w=1/np.sqrt(1+(rr/2)**2);w=np.sqrt(w)*(1 if nm[0]=='s' else 1.3);Bb=Bm[sel];Jx=sum(sp.diags(w*gg[:,a])@Bb@ax[a] for a in range(3));A.append(Jx);R.append(-w*rr);tot.append((nm,len(sel),round(float(np.median(np.abs(rr))),2),round(float(np.percentile(np.abs(rr),90)),2)))
        for nm,pl in SE.items():
            cam=dict((v[0],v[1]) for v in V)[nm];s=1024;ps=Bs@full_;q=proj(cam,ps,s);Jp=np.stack([(proj(cam,ps+1e-3*np.eye(3)[a],s)-q)/1e-3 for a in range(3)],-1);tq=np.roll(q,-1,0)-np.roll(q,1,0);R3=np.array(cam[4:7]);z=((ps-R3)*np.array([-np.sin(cam[0]),np.cos(cam[0]),0])).sum(-1)
            for poly in pl:
                pp=np.array(poly,float);seg=[pp[i]+(pp[i+1]-pp[i])*f for i in range(len(pp)-1) for f in np.arange(0,1,.2)]+[pp[-1]]
                sel=[];rr=[];gg=[]
                for p in seg:
                    d=np.linalg.norm(q-p,axis=1)+np.where(z>0,z,0)*3;j=d.argmin();m=np.array([tq[j,1],-tq[j,0]]);m/=np.linalg.norm(m)+1e-9;h=(q[j]-p)@m
                    if abs(h)>40:continue
                    sel.append(j);rr.append(h);gg.append(m@Jp[j])
                if sel:gg=np.array(gg);rr=np.array(rr);w=1.6/np.sqrt(np.sqrt(1+(rr/3)**2));A.append(sum(sp.diags(w*gg[:,a])@Bs[sel]@ax[a] for a in range(3)));R.append(-w*rr);tot.append((nm+' seam',len(sel),round(float(np.median(np.abs(rr))),2),round(float(np.percentile(np.abs(rr),90)),2)))
        for nm,a3,pp,mm in DV:
            q=pts[:,[a3,2]];sel=[];rr=[];gg=[]
            for p,m in zip(pp,mm):
                d=q-p;tt=np.abs(d[:,0]*-m[1]+d[:,1]*m[0]);h=d@m;ii=np.where((tt<.3)&(np.abs(h)<3))[0]
                if not len(ii):continue
                j=ii[h[ii].argmax()]
                if abs(h[j])>1.2:continue
                g=np.zeros(3);g[a3]=m[0];g[2]=m[1];sel.append(j);rr.append(h[j]*14);gg.append(g*14)
            gg=np.array(gg);rr=np.array(rr);w=1.3/np.sqrt(np.sqrt(1+(rr/3)**2));A.append(sum(sp.diags(w*gg[:,a])@Bm[sel]@ax[a] for a in range(3)));R.append(-w*rr);tot.append(('drawing '+nm,len(sel),round(float(np.median(np.abs(rr))),2),round(float(np.percentile(np.abs(rr),90)),2)))
        if it>=8 and it%4==0 and it<IT-3:cc=recam()
        lam=30*.9**it+3.;dx=H(x)-X0
        for a in range(3):
            f=dx[...,a].ravel()
            for Dm,l in((Du,lam),(Dv,lam*.6)):A.append(l*Dm@ax[a]);R.append(-l*(Dm@f))
            l=.25;A.append(l*ax[a]);R.append(-l*f)
            m=np.zeros(nr*NU);m[-NU:]=100;A.append(sp.diags(m)@ax[a]);R.append(-m*f)
        J=sp.vstack(A).tocsr();r=np.concatenate(R);dlt=spsolve((J.T@J+1e-4*sp.eye(N3)).tocsc(),J.T@r).reshape(nr,n,3);x+=dlt*.8;x[:,0,0]=0;x[:,-1,0]=0
        if it%8==0 or it==IT-1:print(it,'step',round(float(np.abs(dlt).max()),3),'px median',np.mean([t[2] for t in tot]).round(2),'p90',np.mean([t[3] for t in tot]).round(2),'pts',sum(t[1] for t in tot))
    print('legs',np.round(LEG,2),'drawing',np.round(LEG0,2));print('turntable camera',cc);print(*tot,sep='\n');json.dump(dict(legs=list(map(float,LEG))),open('legs.json','w'));json.dump({v[0]:list(map(float,v[1])) for v in V},open('views.json','w'))
    np.save('shell.npy',H(x));pts=(Bm@H(x).reshape(-1,3)).reshape(len(TV),len(TU),3)
    im=[]
    for nm in('spin00','spin04','spin08','spin12','spin16','spin20','EV_2','EV_3'):
        cam=dict((v[0],v[1]) for v in V)[nm];f=f'{S}/ref/'+(f'{nm[:4]}_{nm[4:]}.png' if nm[0]=='s' else f'FD1-LNGCHA-{nm}.png');g=Image.open(f).convert('RGBA');w=Image.new('RGBA',g.size,'white');w.alpha_composite(g);g=np.array(w.convert('RGB').resize((1400,1400)));q=proj(cam,pts,1400)
        for r,v in enumerate(TV):
            if v in(4.0,) or abs(v-round(v))<1e-6 and round(v)>=2:cv2.polylines(g,[q[r].round().astype(int)],True,(255,0,0) if abs(v-4)<1e-6 else (0,120,255),1,cv2.LINE_AA)
        for c in range(0,len(TU),4):cv2.polylines(g,[q[10:,c].round().astype(int)],False,(0,170,0),1,cv2.LINE_AA)
        im.append(g[100:1200,150:1250] if nm[0]=='s' else g)
    im=[cv2.resize(i,(960,960),interpolation=cv2.INTER_AREA) for i in im];Image.fromarray(np.vstack([np.hstack(im[:4]),np.hstack(im[4:])])).save(S+'/fit.jpg',quality=88)
