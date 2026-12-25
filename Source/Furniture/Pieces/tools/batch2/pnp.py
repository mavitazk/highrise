import json,numpy as np
from scipy.optimize import least_squares
s=384/1920;FX,BX=11.0,11.85;FY,BY=-12.15,12.25
def proj(q,P):
    D,H,k,cx,cy,pt,yaw=q;f=k*D;c,s=np.cos(yaw),np.sin(yaw);X=P[:,0]*c-P[:,1]*s;Y=P[:,0]*s+P[:,1]*c;c,s=np.cos(pt),np.sin(pt)
    g=lambda X,y,z:(X/(y*c-z*s),(y*s+z*c)/(y*c-z*s));u,v=g(X,Y+D,P[:,2]-H);u0,v0=g(0,D,21-H);return cx+f*(u-u0),cy-f*(v-v0)
f=lambda x,y:((FX if y<0 else BX)*x,FY if y<0 else BY,.3)
V=dict(h3=(0,[(f(-1,-1),514,1825),(f(1,-1),1417,1825),((0,21.3,42),None,92)]),
 h4=(90,[(f(-1,1),594.5,1814),(f(-1,-1),1618,1814),(f(1,1),692,1620),(f(1,-1),1538,1620),((0,21.4,42),247,135),((0,-14.4,14),1657,None)]),
 h1=(36,[(f(-1,1),393,1606),(f(-1,-1),948,1839),(f(1,-1),1602,1676),(f(1,1),1063,1478),((0,21.3,42),None,83)]),
 h0=(140,[(f(-1,1),922,1809),(f(-1,-1),1650,1671),(f(1,1),425,1653),(f(1,-1),1137,1557),((0,21.3,42),None,115)]))

for n in V:
    P=np.array([p[0] for p in V[n][1]])
    def res(q):
        u,v=proj(q,P);r=[]
        for i,(p,a,b) in enumerate(V[n][1]):
            if a is not None:r.append((u[i]/s-a)/4)
            if b is not None:r.append((v[i]/s-b)/4)
        return np.r_[r,(q[0]-122)/12,(q[1]-36)/8,(q[5]-.13)/.06]
    r=least_squares(res,[122,36,7.5,200,175,.13,np.radians(V[n][0])],x_scale=[20,5,.2,5,5,.05,.1],loss='soft_l1');print(n,r.x.round(3),(res(r.x)*4).round(0)[:-3]);json.dump(list(map(float,r.x)),open(f'ref/hcam_{n}.json','w'))
