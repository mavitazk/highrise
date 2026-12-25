import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
W,H=5712,4284
u=lambda X,Y:(1656.5+X*1.0109,2570.4+(1.3477*Y-997)*.75)
O=dict(A=u(395,1103),B=u(561,1100),E=u(572,1098),F=u(722,1066),C=u(375,1532),D=u(537,1505),FT=u(97,848),FB=u(82,1158))
def P(d):lx,ly,g,l2=d;return dict(A=(30,-7.5,18),B=(30,-g,18),E=(30,g,18),F=(30,7.5,18),C=(30-lx,-7.5-ly,0),D=(30-lx,-g-l2,0),FT=(-30,-7.5,18),FB=(-30+lx,-7.5-ly,0))
def proj(q,X):
    C=(X-q[3:6])@Ro.from_rotvec(q[:3]).as_matrix().T;return np.c_[W/2+q[6]*C[:,0]/C[:,2],H/2+q[6]*C[:,1]/C[:,2]]
K=list(O);o=np.array([O[k] for k in K])
def res(q):
    d=q[7:11];p=P(d);return np.r_[(proj(q,np.array([p[k] for k in K],float))-o).ravel()/3,(q[6]-3950)/100,(d[0])*.3,(d[2]-.3)*5,(d[1]-1)*.3,(d[3]-1)*.3]
best=None
for ex in(110,150):
    for ey in(-70,-30,0):
        e=np.array([ex,ey,65.]);z=(np.array([20,40,40.])-e);z=z/np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);y=np.cross(z,x);R=np.array([x,y,z])
        s=least_squares(res,np.r_[Ro.from_matrix(R).as_rotvec(),e,3950,0,1,.3,1],x_scale=np.r_[.1,.1,.1,20,20,20,100,1,1,.2,1],max_nfev=600)
        if best is None or s.cost<best.cost:best=s
print('cost',best.cost,'eye',best.x[3:6].round(1),'f',best.x[6].round(),'lx,ly,g,l2',best.x[7:].round(2));p=P(best.x[7:]);print((proj(best.x,np.array([p[k] for k in K],float))-o).round(1).tolist());np.save('bench_cam.npy',best.x)
