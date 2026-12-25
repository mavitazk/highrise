import numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def proj(q,X,W,H):
    C=(X-q[3:6])@Ro.from_rotvec(q[:3]).as_matrix().T;z=np.maximum(C[:,2],1);return np.c_[W/2+q[6]*C[:,0]/z,H/2+q[6]*C[:,1]/z]
def dist(P,C):                                               # points to a closed drawn curve
    A=C;B=np.roll(C,-1,0);d=B-A;t=np.clip(((P[:,None]-A)*d).sum(-1)/((d*d).sum(-1)+1e-9),0,1);v=A+t[...,None]*d-P[:,None];k=(v**2).sum(-1).argmin(1);return v[np.arange(len(P)),k]
def cam(e,t,f,roll=0):
    e=np.array(e,float);z=np.array(t,float)-e;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);y=np.cross(z,x);R=np.array([x,y,z]);c,s=np.cos(roll),np.sin(roll);R=np.array([[c,-s,0],[s,c,0],[0,0,1]])@R;return np.r_[Ro.from_matrix(R).as_rotvec(),e,f]
def save(n,q,W,H,res):json.dump(dict(R=Ro.from_rotvec(q[:3]).as_matrix().tolist(),eye=q[3:6].tolist(),lens=float(q[6]/max(W,H)*36),sh=(0,0),res=res),open('ref/hcam_%s.json'%n,'w'))
th=np.linspace(0,2*np.pi,240,endpoint=False)
def ell(a,b,cx,cy,r,z):x,y=a*np.cos(th),b*np.sin(th);return np.c_[cx+x*np.cos(r)-y*np.sin(r),cy+x*np.sin(r)+y*np.cos(r),np.full(240,z)]
if __name__=='__main__':
    z3=lambda P:np.array(P,float)*1.1893+[2500,1150];z2=lambda P:np.array(P,float)*1.33333+[3000,1500];z1=lambda P:np.array(P,float)*.57692+[4700,2450]
    for n,f,S in(('console','p8634',(5712,4284)),('bench','p8670',(5712,4284))):save(f,np.load(n+'_cam.npy')[:7],*S,(1200,900))
    # mushroom table
    A=z1([(92,615),(100,660),(150,710),(250,765),(400,812),(520,835),(650,850),(780,855),(900,845),(980,825),(1050,793),(310,533),(380,524),(480,524),(540,529),(200,555),(130,585)]);B=z1([(123,1515),(140,1560),(200,1620),(300,1675),(430,1720),(560,1743),(680,1752),(780,1745),(850,1715),(885,1665)])
    def rm(q):
        g=lambda r,z:proj(q,ell(r,r,0,0,0,z),5712,4284);return np.r_[dist(A,g(7.5,16.5)).ravel()/2,dist(B,g(q[7],0)).ravel()/2,(q[6]-3950)/100]
    best=None
    for ez in(40,60,80):
        for d in(60,100,140):
            s=least_squares(rm,np.r_[cam((0,-d,ez),(-20*d/100,0,16),3950),5.5],x_scale=np.r_[.1,.1,.1,20,20,20,100,1],loss='soft_l1',max_nfev=300)
            if best is None or s.cost<best.cost:best=s
    q=best.x;print('mushroom',round(best.cost,2),'eye',q[3:6].round(1),'f',round(q[6]),'foot r',round(q[7],2),'rms px',np.sqrt((best.fun[:-1]**2).mean()).round(2)*2);np.save('mush_cam.npy',q)
    save('p8667',q,5712,4284,(1200,900))
    # side table
    O3=z3([(330,200),(420,163),(500,142),(585,134),(660,142),(720,162),(780,200),(840,258),(900,335),(960,430),(1010,520),(1050,615),(1085,710),(1110,810),(1121,900),(1112,970),(1085,1030),(1040,1070),(980,1095),(880,1113),(800,1117),(730,1103),(660,1070),(530,970),(410,840),(330,705),(270,590),(215,460)]);B3=z3([(310,775),(370,805),(415,840),(460,895)])
    O2=z2([(140,330),(150,365),(185,425),(240,480),(300,520),(370,545),(450,557),(550,560),(650,555),(760,543),(880,520),(1000,485),(1100,450),(1200,405),(1265,360),(1292,320),(1280,285),(1230,240),(1150,195),(1050,155),(950,122),(850,98),(740,83),(650,88),(560,108),(490,130)])
    B2=z2([(280,1085),(290,1130),(320,1185),(380,1250),(450,1305),(530,1345),(620,1368),(700,1372),(790,1358),(870,1325),(930,1275),(965,1215),(970,1165),(950,1110),(910,1050),(860,1005),(680,920),(590,908),(500,908),(420,925),(350,965),(300,1030)]);S2=z2([(868,522),(775,1020)])
    def outl(h,z=20):r=h[0]+sum(h[2*k-1]*np.cos((k+1)*th)+h[2*k]*np.sin((k+1)*th) for k in range(1,5));return np.c_[r*np.cos(th),r*np.sin(th),np.full(240,z)]
    def rs(v):
        q3,q2,h,b,st=v[:7],v[7:14],v[14:23],v[23:28],v[28:30];T=outl(h);Bp=ell(b[0],b[1],b[2],b[3],b[4],.35);w=T[:,:2].max(0)-T[:,:2].min(0)
        return np.r_[dist(O3,proj(q3,T,4284,5712)).ravel()/3,dist(B3,proj(q3,Bp,4284,5712)).ravel()/6,dist(O2,proj(q2,T,5712,4284)).ravel()/3,dist(B2,proj(q2,Bp,5712,4284)).ravel()/3,(proj(q2,np.array([[st[0],st[1],19.6],[st[0],st[1],.4]]),5712,4284)-S2).ravel()/6,(q3[6]-3950)/100,(q2[6]-3950)/100,(w[0]-20)*20,(w[1]-15)*2,h[2]*30,h[3:]*.5]
    best=None
    for a in np.arange(0,360,45):
        for m in(1,):
            r=np.radians(a);e=np.array([np.cos(r),np.sin(r)])*38;R3=[cam((0.1,-6,70),(0,0,20),3950,ro) for ro in np.radians(np.arange(0,360,45))]
            q2=cam((e[0],e[1],55),(-6*np.sin(r)*-1,-6*np.cos(r),14),3950)
            for c3 in R3:
                v0=np.r_[c3,q2,8.6,1.2,0,.3,0,0,0,0,0,7,5.7,0,0,0,0,0]
                s=least_squares(rs,v0,x_scale=np.r_[.1,.1,.1,10,10,10,100,.1,.1,.1,10,10,10,100,np.ones(9)*.5,1,1,1,1,.3,1,1],loss='soft_l1',max_nfev=25)
                if best is None or s.cost<best.cost:best=s;bv=(a,)
    s=least_squares(rs,best.x,x_scale=np.r_[.1,.1,.1,10,10,10,100,.1,.1,.1,10,10,10,100,np.ones(9)*.5,1,1,1,1,.3,1,1],loss='soft_l1',max_nfev=800);v=s.x
    T=outl(v[14:23]);print('swole',best.cost,'->',round(s.cost,2),'eyes',v[3:6].round(1),v[10:13].round(1),'f',v[[6,13]].round(),'size',np.ptp(T[:,:2],0).round(2),'h',v[14:23].round(3).tolist(),'base',v[23:28].round(2),'stem',v[28:30].round(2));np.save('swole.npy',v)
    save('p8638',v[7:14],5712,4284,(1200,900));save('i70',v[:7],4284,5712,(900,1200))
