"""Where the owner stood for each photo: feet, front corner seams and the outline of the fitted shell. -> own_cams.json (rvec, tvec, focal in 1800x2400 pixels) and an overlay."""
import numpy as np,json,cv2,sys
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
S="C:/Users/you/AppData/Local/Temp/claude/s/030324583095/scratchpad";O=json.load(open('own.json'));L=json.load(open('legs.json'))['legs'];H=np.load('shell.npy');NR,NU,_=H.shape
from fit import basis
def sv(tv,tu):TU=[t%NU for t in tu];return (basis(tv,TU,NR)@H.reshape(-1,3)).reshape(len(tv),len(tu),3)
P=sv(np.arange(1.,9.6,.1),np.arange(0,NU,.25)).reshape(-1,3);m=np.array([-1,1,1])
c0=sv([4.],[18.05])[0,0];n0=sv([3.],[7.9])[0,0];s=1 if c0[0]>0 else -1;c0=c0*[s,1,1];n0=n0*[1 if n0[0]>0 else -1,1,1];G_=float(sys.argv[1]) if len(sys.argv)>1 else .6;FR=np.array([L[0],L[1],0.])+(np.array(L[3:6])-np.array(L[0:3]))/11.6*G_;RR=np.array([L[6],L[7],0.]);X3=dict(FL=FR*m,FR=FR,RR=RR)
KP={}
for v,d in O.items():
    k=[(X3[a],p,1.) for a,p in d['feet'].items()]+[(c0*m,d['BL'][-1],.6),(c0,d['BR'][-1],.6 if v in('8870','8866') else .02)] if v!='8871' else [(X3[a],p,1.) for a,p in d['feet'].items()]+[(c0,d['BR'][-1],.6)]
    k+=[(n0*m,d['AL'][0],.02),(n0,d['AR'][0],.02)];KP[v]=k
def pr(q,f,X):return cv2.projectPoints(X.reshape(-1,1,3),q[:3],q[3:6],np.array([[f,0,900],[0,f,1200],[0,0,1.]]),None)[0].reshape(-1,2)
ON={}
for v,d in O.items():
    o=np.array(d['out']);t=np.roll(o,-1,0)-np.roll(o,1,0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[t[:,1],-t[:,0]];a=np.sum(o[:,0]*np.roll(o[:,1],-1)-o[:,1]*np.roll(o[:,0],-1));n*=np.sign(a);ON[v]=(o,n,t)
def outl(v,p):
    o,n,t=ON[v];r=np.empty(len(o))
    for i in range(len(o)):
        e=p-o[i];a=abs(e@t[i])<7;b=e[a]@n[i];b=b[abs(b)<110];r[i]=b.max() if len(b) else 60
    return r
def res(z,vs,w=1):
    f=z[0]*1664;r=[(z[0]-1)*30]
    for j,v in enumerate(vs):
        q=z[1+6*j:7+6*j]
        for X,p,k in KP[v]:r+=list(k*(pr(q,f,X)[0]-p))
        if w:r+=list(np.clip(outl(v,pr(q,f,P)),-60,60)*.5)
    return np.array(r)
if __name__=='__main__':
    vs=list(O);Z=[1.];K=np.array([[1664,0,900],[0,1664,1200],[0,0,1.]])
    for v in vs:
        A=np.array([x for x,_,_ in KP[v]]);B=np.array([p for _,p,_ in KP[v]],float);best=None
        for fl in((cv2.SOLVEPNP_EPNP,cv2.SOLVEPNP_SQPNP) if len(A)>4 else (cv2.SOLVEPNP_AP3P,cv2.SOLVEPNP_SQPNP)):
            ok,rv,tv=cv2.solvePnP(A,B,K,None,flags=fl)
            if ok:
                q=np.r_[rv.ravel(),tv.ravel()];a=least_squares(lambda y:res(np.r_[1,y],[v],1),q,loss='soft_l1',f_scale=5,diff_step=1e-4,max_nfev=60,x_scale=np.r_[np.ones(3)*.1,np.ones(3)*5])
                if best is None or a.cost<best.cost:best=a
        print(v,'alone',round(best.cost,1),'key points',[np.round(pr(best.x,1664,x)[0]-p,1).tolist() for x,p,_ in KP[v]]);Z+=list(best.x)
    Z=np.r_[Z,1,1,1];SC=np.r_[.02,np.tile(np.r_[np.ones(3)*.1,np.ones(3)*5],len(vs)),.02,.02,.02];C0=np.array([0,19,13.]);aff=lambda X,z:C0+(X-C0)*z[-3:]   # the shell may be a little wider, deeper or taller against the legs than fitted
    for it in range(40):                                     # pair every traced outline point with the surface point that makes the outline there, solve, pair again
        M=[]
        for j,v in enumerate(vs):
            p=pr(Z[1+6*j:7+6*j],Z[0]*1664,aff(P,Z));o,n,t=ON[v];K_=[]
            for i in range(len(o)):
                e=p-o[i];w=np.where((abs(e@t[i])<10)&(abs(e@n[i])<130))[0]
                if len(w):K_.append((i,w[(e[w]@n[i]).argmax()]))
            M.append(np.array(K_))
        def fx(z):
            r=[(z[0]-1)*60,*((z[-3:]-1)*100)]
            for j,v in enumerate(vs):
                q=z[1+6*j:7+6*j];o,n,t=ON[v]
                for X,p,k in KP[v]:r+=list(k*(pr(q,z[0]*1664,X if k==1 else aff(X,z))[0]-p))
                r+=list(((pr(q,z[0]*1664,aff(P[M[j][:,1]],z))-o[M[j][:,0]])*n[M[j][:,0]]).sum(1)*.6)
            return np.array(r)
        r=least_squares(fx,Z,loss='soft_l1',f_scale=6,max_nfev=15,x_scale=SC);d=abs((r.x-Z)/SC).max();Z=r.x
        if d<2e-4:break
    print('rounds',it,'cost',round(r.cost));z=r.x;f=z[0]*1664;C={'f':f,'scale':z[-3:].tolist()};W=[];print('shell scale',z[-3:].round(3));PA=aff(P,z)
    for j,v in enumerate(vs):
        q=z[1+6*j:7+6*j];C[v]=q.tolist();p=pr(q,f,PA);e=outl(v,p);R=cv2.Rodrigues(q[:3])[0];print(v,'outline median %.1f p90 %.1f px'%(np.median(abs(e)),np.percentile(abs(e),90)),'camera at',np.round(-R.T@q[3:6],1),'keys',[np.round(pr(q,f,x if k_==1 else aff(x,z))[0]-y,1).tolist() for x,y,k_ in KP[v]])
        i=cv2.imread(f'{S}/own/IMG_{v}.jpg')
        for x,y in p[::3]:
            if 0<x<1800 and 0<y<2400:cv2.circle(i,(int(x),int(y)),1,(0,0,255),-1)
        for x,y in O[v]['out']:cv2.circle(i,(int(x),int(y)),6,(0,255,0),-1)
        W.append(cv2.resize(i,(900,1200)))
    json.dump(C,open('own_cams.json','w'));print('focal',round(f));cv2.imwrite(S+'/own/cam.jpg',np.vstack([np.hstack(W[:2]),np.hstack(W[2:])]))
