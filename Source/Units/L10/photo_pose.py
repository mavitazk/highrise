"""Solves the camera of photo IMG_8704 from the four corners of the desktop, then reads positions on the floor from pixels. Copy and change the points for another photo. Needs PYTHONPATH as in look.sh."""
import numpy as np
c=np.array([2856.,2142.]);W3=dict(FL=(-73.65,36.8),FR=(73.65,36.8),BR=(73.65,-36.8),BL=(-73.65,-36.8));P2=dict(FL=(862,808),FR=(4379,508),BR=(3599,226),BL=(908,381))
def rod(r):
    t=np.linalg.norm(r)+1e-12;k=r/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(q,X):r=rod(q[:3])@X.T+q[3:6,None];return (q[6]*r[:2]/r[2]).T+c
X=np.array([(*W3[k],0.) for k in W3]);Y=np.array([P2[k] for k in W3],float)
def lm(fun,q,n=400):
    l=1e-2;r=fun(q);
    for _ in range(n):
        J=np.stack([(fun(q+np.eye(len(q))[i]*1e-5*max(1,abs(q[i])))-r)/(1e-5*max(1,abs(q[i]))) for i in range(len(q))],1);A=J.T@J;d=np.linalg.solve(A+l*np.diag(np.diag(A)+1e-9),-J.T@r);n2=fun(q+d)
        if n2@n2<r@r:q,r,l=q+d,n2,l*.4
        else:l*=4
        if l>1e12:break
    return q,r
best=None                                                  # x right, y toward the sitter, z up is left-handed; use (x,-y,z)
X[:,1]*=-1
fpr=3960.
fun=lambda q:np.concatenate([(proj(q,X)-Y).ravel(),[(q[6]-fpr)*.05]])
for a in(1.6,2.0,2.4,2.8):
    for b in(-.6,0,.6):
        try:q,r=lm(fun,np.array([a,b,0,0,0,250.,fpr]))
        except Exception:continue
        if q[5]>0 and (best is None or r@r<best[1]@best[1]):
            C=-rod(q[:3]).T@q[3:6]
            if C[2]>0:best=(q,r)
q,r=best;R=rod(q[:3]);C=-R.T@q[3:6];print('camera',C.round(1),'f',q[6].round(),'px error',r.round(1))
def at(p,z):d=R.T@np.array([(p[0]-c[0])/q[6],(p[1]-c[1])/q[6],1.]);t=(z-C[2])/d[2];s=C+t*d;return np.array([s[0],-s[1]])   # back to y toward the sitter
L=[(1371,2496),(1489,2472)];Rr=[(3979,1961),(4058,1944)];post=[(3506,1494),(3573,1560),(3654,1545)]
for H in range(66,80,2):
    a,b=[at(p,-H) for p in L],[at(p,-H) for p in Rr];g=[at(p,-H+4.5) for p in post];print('drop',H,'left foot tip x %.1f..%.1f y %.1f'%(a[0][0],a[1][0],(a[0][1]+a[1][1])/2),'| right x %.1f..%.1f y %.1f'%(b[0][0],b[1][0],(b[0][1]+b[1][1])/2),'| sum',round((a[0][0]+a[1][0]+b[0][0]+b[1][0])/2,1),'| post back-in, front-in, front-out',[z.round(1).tolist() for z in g])
