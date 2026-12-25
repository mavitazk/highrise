import json,numpy as np,cv2
from scipy.optimize import least_squares
out={}
for n in('8651','8654'):q=json.load(open(f'ref/own_{n}.json'));out[n]=dict(R=cv2.Rodrigues(np.array(q[:3]))[0].tolist(),t=q[3:6],lens=36*1533/2212,sh=[0,0],turn=0,seat=0,res=[1100,825],ref=f'p{n}')
for n in('8735','8736'):q=json.load(open(f'ref/own_{n}.json'));out[n]=dict(R=q['R'],t=q['t'],lens=36*1533/2212,sh=[0,0],turn=q['turn'],seat=0,res=[825,1100],ref=f'p{n}')
for n in('c0','c1','c2','c3','c5','c6'):
    D,H,f,cx,cy,pt,ps,be=json.load(open(f'ref/cam_{n}.json'));c,s=np.cos(pt),np.sin(pt);R=np.array([[1,0,0],[0,-s,-c],[0,c,-s]]);out[n]=dict(R=R.tolist(),t=(-R@np.array([0,-D,H])).tolist(),lens=36*f/384,sh=[(192-cx)/384,(cy-192)/384],turn=be,seat=ps,res=[1000,1000],ref=n)
def cam0(eye,at):f=np.array(at,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);R=np.stack([r,np.cross(f,r),f]);return np.r_[cv2.Rodrigues(R)[0][:,0],-R@np.array(eye,float)]
T={'t7':([(-7.8,-19,0),(-7.34,-19,0),(7.34,-19,0),(7.8,-19,0),(-7.8,16.6,0),(-7.34,16.6,0),(7.34,16.6,0),(7.8,16.6,0)],[(437,1386),(467,1386),(1442,1387),(1466,1387),(533,1144),(555,1144),(1337,1146),(1356,1146)],[0,-160,28]),
 't3':([(7.8,-19,0),(7.8,-16.6,0),(-7.6,-19,0),(-7.6,-16.6,0),(-7.6,16.6,0),(-7.6,19,0),(7.8,16.6,0),(7.8,19,0)],[(685,1203),(751,1195),(366,1151),(429,1146),(1225,1062),(1288,1060),(1551,1102),(1614,1102)],[140,-90,22])}
for n,(X,U,e) in T.items():
    X,U=np.array(X,float),np.array(U,float)
    def pr(q):Y=X@cv2.Rodrigues(q[:3])[0].T+q[3:6];return Y[:,:2]/Y[:,2:]*q[6]*1000+960
    r=least_squares(lambda q:(pr(q)-U).ravel(),np.r_[cam0(e,[0,0,8]),5.5],x_scale=np.r_[.1,.1,.1,5,5,10,.3],loss='soft_l1',f_scale=5);q=r.x;print(n,'miss px of 1920',np.abs(pr(q)-U).mean().round(1),'f',q[6].round(2));out[n]=dict(R=cv2.Rodrigues(q[:3])[0].tolist(),t=q[3:6].tolist(),lens=36*q[6]*1000/1920,sh=[0,0],turn=0,seat=0,res=[1000,1000],ref=n)
json.dump(out,open('ref/cams.json','w'))
