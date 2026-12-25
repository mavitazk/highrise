import sys,json,numpy as np,cv2
from scipy.optimize import differential_evolution,minimize
from scipy.ndimage import map_coordinates
from PIL import Image
n=sys.argv[1];F=1533.;C=np.array([829.5,1106.]);Z=np.load('pts_c.npz');S,M=Z['S'],Z['M'];base=(M!='M_B_Boucle')&(S[:,2]<11.25);SS=S[~base][::3]
def cam(p):                                                  # azimuth, elevation, distance, looked-at point x,y,z, roll
    az,el,D,x,y,z,ro=p;f=-np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]);at=np.array([x,y,z]);eye=at-f*D;r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);d=np.cross(f,r);c,s=np.cos(ro),np.sin(ro);R=np.stack([r*c+d*s,-r*s+d*c,f]);return R,-R@eye
def P_(c,X):Y=X@c[0].T+c[1];z=np.maximum(Y[:,2],1);return np.c_[Y[:,0]/z*F,Y[:,1]/z*F]+C
pts=np.array({'8735':[(97,665),(130,632),(240,607),(400,596),(560,594),(860,610),(1150,650),(1330,690),(1430,790),(1452,880),(1430,990),(1380,1080),(1270,1158),(170,880),(240,1040),(320,1230),(420,1330),(515,1377),(560,1320),(740,1306),(1000,1245)],
 '8736':[(218,950),(240,800),(330,660),(480,560),(700,478),(900,480),(1100,545),(1300,640),(1430,750),(1466,850),(1440,960),(1310,1032),(1150,1300),(985,1560),(1033,1640),(990,1685),(800,1592),(560,1400),(340,1200),(250,1050)]}[n],float)
k=.2;w,h=332,443;pad=60;poly=np.round(pts*k)
def loss(p,X=SS,thr=40.):
    a=np.round(P_(cam(p),X)*k).astype(int)+pad;g=(a>=0).all(1)&(a[:,0]<w+2*pad)&(a[:,1]<h+2*pad);m=np.zeros((h+2*pad,w+2*pad),np.uint8);m[a[g,1],a[g,0]]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    if m.sum()<300:return 900.
    d=cv2.distanceTransform(m,2,3)+cv2.distanceTransform(1-m,2,3)-1;v=map_coordinates(d,[pts[:,1]*k+pad,pts[:,0]*k+pad],order=1,mode='nearest')/k
    bb=np.array([a[g].min(0)-pad,a[g].max(0)-pad])/k-np.array([pts.min(0),pts.max(0)]);return float(np.minimum(v,200).mean()+.15*np.abs(bb).mean())
R=np.radians;B={'8735':[(R(-70),R(5)),(R(5),R(35)),(35,75),(-6,6),(-6,6),(12,26),(R(-4),R(4))],'8736':[(R(-80),R(60)),(R(35),R(75)),(35,75),(-10,10),(-10,10),(8,24),(R(-8),R(8))]}[n]
r=differential_evolution(loss,B,popsize=10,maxiter=45,tol=1e-6,seed=2,polish=False);r=minimize(loss,r.x,method='Nelder-Mead',options=dict(maxiter=350,initial_simplex=r.x+np.r_[[np.zeros(7)],np.diag([.03,.03,1.5,.6,.6,.6,.01])]));p=r.x;c=cam(p)
def tips(b,k_):return np.array([[15.0*np.cos(b+a),15.0*np.sin(b+a),z] for a,z in k_])
turn=0.
if n=='8735':
    U=np.array([(300,1487),(1177,1507),(690,1838)],float);best=(1e9,0)
    for b in np.arange(0,2*np.pi,.01):
        e=np.abs(P_(c,tips(b,((-np.pi/2,.8),(np.pi/2,.8),(0,.8))))-U).mean()
        if e<best[0]:best=(e,b)
    turn=best[1]-np.pi/4;print('base miss px',round(best[0],1))
print(n,'loss',round(r.fun,1),'az el',np.degrees(p[:2]).round(1),p[2:].round(2),'turn',round(np.degrees(turn),1));json.dump(dict(R=c[0].tolist(),t=c[1].tolist(),turn=float(turn)),open(f'ref/own_{n}.json','w'))
def rot(X,a):q,s=np.cos(a),np.sin(a);return np.c_[X[:,0]*q-X[:,1]*s,X[:,0]*s+X[:,1]*q,X[:,2]]
im=np.array(Image.open(f'ref/p{n}.png').convert('RGB').resize((1659,2212)))
for X in(S[~base],rot(S[base],turn)):
    m=np.zeros((2212,1659),np.uint8);a=np.round(P_(c,X)).astype(int);g=(a>=0).all(1)&(a[:,0]<1659)&(a[:,1]<2212);m[a[g,1],a[g,0]]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((21,21),np.uint8));q,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,[z for z in q if len(z)>200],-1,(255,0,0),4)
Image.fromarray(im).save(f'ref/ofit_{n}.png')
