import sys,json,numpy as np,cv2
from scipy.optimize import least_squares;from scipy.ndimage import map_coordinates
from PIL import Image
F=1533.;n=sys.argv[1]
def P_(q,X):R,_=cv2.Rodrigues(np.array(q[:3],float));Y=X@R.T+q[3:6];return np.c_[Y[:,0]/Y[:,2]*F,Y[:,1]/Y[:,2]*F]+C
def cam0(eye,at):                                            # x right, y down, z forward
    f=np.array(at,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);d=np.cross(f,r);R=np.stack([r,d,f]);return np.r_[cv2.Rodrigues(R)[0][:,0],-R@np.array(eye,float)]
if n in('8654','8651'):
    C=np.array([1106.,829.5]);t=np.linspace(0,2*np.pi,2000);c,s=np.cos(t),np.sin(t);O=np.stack([15*np.sign(c)*abs(c)**(2/3.47),30*np.sign(s)*abs(s)**(2/3.47)],1);T=np.c_[O,np.full(2000,12)];B=np.c_[O,np.full(2000,11.23)]
    if n=='8654':
        X=[(7.8,-19,0),(7.8,-16.6,0),(7.8,16.6,0),(7.8,19,0)];U=[(530,1601),(616,1593),(1805,1557),(1887,1555)];ct=[(107,1213),(200,1097),(400,1010),(650,955),(1000,940),(1350,936),(1650,938)];cb=[(300,1310),(600,1333),(1100,1329),(1700,1302),(2000,1278)];e0=[52,2,34]
    else:
        X=[(7.8,-19,0),(7.8,-16.6,0),(7.8,16.6,0),(7.8,19,0),(-7.8,-19,0),(-7.8,-16.6,0),(-7.8,16.6,0),(-7.8,19,0)];U=[(533,1266),(607,1266),(1656,1258),(1731,1258),(695,1102),(751,1100),(1541,1092),(1598,1093)];ct=[(200,912),(300,860),(450,826),(1000,798),(1400,793),(1900,810),(2074,875)];cb=[(400,960),(1000,963),(1600,944),(1900,922)];e0=[62,2,24]
    X,U=np.array(X,float),np.array(U,float)
    def res(q):
        r=[(P_(q,X)-U).ravel()]
        for K,Z in((ct,T),(cb,B)):p=P_(q,Z);r.append(np.array([np.sign(1)*np.sqrt(((p-k)**2).sum(1).min()) for k in K]))
        return np.concatenate(r)
    r=least_squares(res,cam0(e0,[0,0,8]),loss='soft_l1',f_scale=8);q=r.x;print(n,'mean miss px of 2212:',round(float(np.abs(res(q)).mean()),1),'max',round(float(np.abs(res(q)).max()),1));json.dump(list(q),open(f'ref/own_{n}.json','w'))
    im=np.array(Image.open(f'ref/p{n}.png').convert('RGB').resize((2212,1659)))
    for Z in(T,B):cv2.polylines(im,[P_(q,Z).round().astype(int).reshape(-1,1,2)],True,(255,0,0),2)
    for a,b in zip(P_(q,X),U):cv2.circle(im,tuple(a.round().astype(int).tolist()),7,(255,0,0),2)
    Image.fromarray(im).save(f'ref/ofit_{n}.png')
    if n=='8654':
        k=20;gy,gx=np.meshgrid(np.arange(-30,30,1/k),np.arange(-15,15,1/k));G=P_(q,np.c_[gx.ravel(),gy.ravel(),np.full(gx.size,12)])*(5712/2212);G=G.reshape(*gx.shape,2).astype(np.float32);big=np.array(Image.open('ref/p8654.png').convert('RGB'));Image.fromarray(cv2.remap(big,G[...,0],G[...,1],cv2.INTER_AREA)).save('ref/top_rect.png')
else:
    C=np.array([829.5,1106.]);Z=np.load('pts_c.npz');S,M=Z['S'],Z['M'];base=(M!='M_B_Boucle')&(S[:,2]<11.25)
    D={'8735':([(97,665),(130,632),(240,607),(560,594),(860,610),(1150,650),(1330,690),(1430,790),(1452,880),(1430,990),(1270,1158),(170,880),(240,1040),(320,1230),(420,1330),(515,1377),(740,1306),(1000,1245)],[((15.05,1),(303,1488)),((15.05,2),(1176,1505)),((15.05,0),(690,1845)),((0,0),(737,1440))],[-42,-40,40],30),
       '8736':([(218,950),(240,800),(330,660),(480,560),(700,478),(900,480),(1100,545),(1300,640),(1430,750),(1466,850),(1440,960),(1310,1032),(1150,1300),(985,1560),(1033,1640),(990,1685),(800,1592),(560,1400),(340,1200),(250,1050)],[],[-14,-40,72],0)}[n]
    pts,leg,e0,_=D;pts=np.array(pts,float);w,h=415,553;k=.25
    def turn(X,a):c,s=np.cos(a),np.sin(a);return np.c_[X[:,0]*c-X[:,1]*s,X[:,0]*s+X[:,1]*c,X[:,2]]
    SS=S[~base][::2]
    def res(q):                                              # seat kept still, base turned by q[6]
        p=P_(q,SS)*k;m=np.zeros((h+80,w+80),np.uint8);a=np.round(p).astype(int)+40;g=(a>=0).all(1)&(a[:,0]<w+80)&(a[:,1]<h+80);m[a[g,1],a[g,0]]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
        if m.sum()<500:return np.full(len(pts)+2*len(leg),500.)
        d=cv2.distanceTransform(m,2,5)+cv2.distanceTransform(1-m,2,5)-1;y=pts*k+40;v=map_coordinates(d,[y[:,1],y[:,0]],order=1,mode='nearest')/k;r=[v]
        for (rr,i),u in leg:
            if rr:a_=q[6]+np.pi/2*(i-1)-np.pi/4-np.pi/2;X=np.array([[rr*np.cos(a_),rr*np.sin(a_),.9]])
            else:X=np.array([[0,0,3.1]])
            r.append((P_(q,X)[0]-u)*.7)
        return np.concatenate(r)
    best=None
    for az in np.radians([-60,-35,-10,15] if n=='8735' else [-60,-35,-10,20,45]):
        for b0 in((0,.5,1.0,-.5) if leg else(0,)):
            R=np.hypot(e0[0],e0[1]);q0=np.r_[cam0([R*np.sin(az),-R*np.cos(az),e0[2]],[0,0,14]),b0+az];r=least_squares(res,q0,loss='soft_l1',f_scale=15,diff_step=2e-3,x_scale=np.r_[.1,.1,.1,3,3,3,.2],max_nfev=14)
            if best is None or r.cost<best.cost:best=r
    r=least_squares(res,best.x,loss='soft_l1',f_scale=6,diff_step=1e-3,x_scale=np.r_[.1,.1,.1,3,3,3,.2],max_nfev=30);q=r.x;e=res(q);print(n,'mean miss px of 1659:',round(float(np.abs(e).mean()),1),'max',round(float(np.abs(e).max()),1),q.round(2));json.dump(list(q),open(f'ref/own_{n}.json','w'))
    im=np.array(Image.open(f'ref/p{n}.png').convert('RGB').resize((1659,2212)));X=np.r_[S[~base],turn(S[base],q[6])]
    m=np.zeros((2212,1659),np.uint8);a=np.round(P_(q,X)).astype(int);g=(a>=0).all(1)&(a[:,0]<1659)&(a[:,1]<2212);m[a[g,1],a[g,0]]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8));c,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,[z for z in c if len(z)>150],-1,(255,0,0),3);Image.fromarray(im).save(f'ref/ofit_{n}.png')
