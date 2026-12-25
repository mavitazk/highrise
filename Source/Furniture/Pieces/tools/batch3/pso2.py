import numpy as np,json,cv2
from scipy.optimize import least_squares
W,H=5712,4284;k=W/1900
nm=dict(yc=-31,ya=-3,yr=-3,t=4,ha=26,hb=8,cw=34,xl=-51,xr=51);sg=dict(yc=2,ya=2,yr=1,t=1.5,ha=1,hb=1,cw=1.5,xl=.1,xr=1.5);N=list(nm)
def pts(v):
    d=dict(zip(N,v));xl,xr=d['xl'],d['xr'];ci=xl+d['cw']
    return dict(cFLb=(xl,d['yc'],d['hb']),cFRb=(ci,d['yc'],d['hb']),legFL=(xl+.5,d['yc']+.5,0),legFR=(ci-.5,d['yc']+.5,0),aFb=(xl,d['ya'],d['hb']),aFt=(xl,d['ya'],d['ha']),aBt=(xl,31,d['ha']),aBb=(xl,31,d['hb']),aIt=(xl+d['t'],d['ya'],d['ha']),rFt=(xr,d['yr'],d['ha']),rFb=(xr,d['yr'],d['hb']),rleg=(xr-.5,d['yr']+.5,0))
U=dict(cFLb=(790,1232),cFRb=(1362,812),legFL=(812,1348),legFR=(1328,936),aFb=(380,808),aFt=(283,462),aBt=(92,328),aBb=(206,612),aIt=(366,478),rFt=(1604,114),rFb=(1553,345),rleg=(1530,425))
q0=json.load(open('ref/hcam_p8640.json'));R=np.array(q0['R']);r0=cv2.Rodrigues(R)[0].ravel();t0=-R@np.array(q0['eye'])
def pr(q,X):p=np.atleast_2d(X)@cv2.Rodrigues(q[:3])[0].T+q[3:6];return np.c_[p[:,0]/p[:,2]*q[6]+950,p[:,1]/p[:,2]*q[6]+712.5]
def err(q):
    P=pts(q[7:]);u=pr(q,[P[a] for a in U])-np.array(list(U.values()));return np.r_[u.ravel()/4,(q[6]/1900-.72)/.02,[(q[7+i]-nm[a])/sg[a]*1.5 for i,a in enumerate(N)]]
s=least_squares(err,np.r_[r0,t0,.72*1900,list(nm.values())],x_scale=np.r_[[.1]*3,[5]*3,200,[1]*len(N)],loss='soft_l1');q=s.x;print({a:round(v,1) for a,v in zip(N,q[7:])},'f',q[6]/1900);print({a:tuple(np.round(e*4,1)) for a,e in zip(U,err(q)[:24].reshape(-1,2))})
R=cv2.Rodrigues(q[:3])[0];json.dump(dict(R=R.tolist(),eye=(-R.T@q[3:6]).tolist(),lens=36*q[6]/1900,sh=(0,0),res=(1400,1050)),open('ref/hcam_p8640.json','w'))
def ray(u,v,ax,val):
    d=R.T@np.array([(u-950)/q[6],(v-712.5)/q[6],1]);e=-R.T@q[3:6];return (e+d*(val-e[ax])/d[ax]).round(1)
yc=q[7]
for n,u,v in[('top piping front L',780,1020),('bottom piping front L',790,1118),('top piping front R',1392,622),('cushion bottom R',1380,718)]:print(n,ray(u,v,1,yc))
for n,u,v in[('tuft a',823,805),('tuft b',712,722),('tuft c',615,660),('tuft d',535,606),('e',466,563),('f',408,518),('b2',1005,710),('b3',885,643),('b4',780,585),('b5',692,546),('b6',628,511),('b7',565,474),('b8',508,440),('c2',1160,628),('c3',1032,572),('c4',925,528),('c5',838,492),('c6',768,463),('c7',705,430),('c8',640,398),('s1',1020,372),('s2',1108,341),('s3',1192,312),('s4',945,350),('s5',1030,322),('s6',1108,297),('s7',870,330)]:print(n,ray(u,v,2,17.2))
for n,u,v in[('cushL top left',165,205),('cushL top right',690,145),('cushM left top',685,125)]:print(n,ray(u,v,1,20))
