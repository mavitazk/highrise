"""flycheck.py shot out.jpg : clearance of a camera path in shots.json over the buildings, drawn on the city map."""
import numpy as np,cv2,json,sys,math
K=np.array(json.load(open('shots.json'))[sys.argv[1]]['keys'],float);s=.5;X0,Y0,X1,Y1=-1900,-1100,600,400
H=np.full((int((Y1-Y0)*s),int((X1-X0)*s)),-260.,np.float32)
for f in('new_City2','new_Low_NW','new_Low_SW','new_Extras'):
    P=np.load(f'work/{f}.npz')['p'];z=P[:,:,2].max(1);P=P[:,:,:2];k=(P[:,:,0].max(1)>X0)&(P[:,:,0].min(1)<X1)&(P[:,:,1].max(1)>Y0)&(P[:,:,1].min(1)<Y1);P,z=P[k],z[k]
    for i in np.argsort(z):cv2.fillPoly(H,[np.round((P[i]-(X0,Y0))*s*16).astype(np.int32)],float(z[i]),shift=4)
import importlib.util,re
src=open('movie.py').read();a=src.index("def track");b=src.index("F=[None]");C=json.load(open('shots.json'))[sys.argv[1]];K_=K;ns=dict(K=K.tolist(),C=C);exec(src[a:b],ns);F=[ns['track'](j) for j in range(1,8)]
im=cv2.applyColorMap(np.clip((H+260)*1.0,0,255).astype(np.uint8),cv2.COLORMAP_BONE);pv=None;out=[]
for t in np.arange(K[0,0],K[-1,0]+.01,.1):
    x,y,z,yaw=[f(t) for f in F[:4]];X,Y,Z=x/100,-y/100,(z+3046)/100-0;c=((X-X0)*s,(Y-Y0)*s);i=np.array(c).astype(int);m=H[max(i[1]-7,0):i[1]+8,max(i[0]-7,0):i[0]+8].max() if math.hypot(X,Y)>45 else -260
    p=tuple(i);col=(0,0,255) if Z<m+6 else (0,220,0)
    if pv:cv2.line(im,pv,p,col,3)
    if abs(t-round(t))<.05:cv2.putText(im,str(round(t)),(p[0]+5,p[1]),0,.5,(0,255,255),1);cv2.line(im,p,(int(p[0]+30*math.cos(math.radians(yaw))),int(p[1]-30*math.sin(math.radians(yaw)))),(255,200,0),1);sp=0 if pv is None else math.dist((x,y,z),q0)/100/max(t-t0,.1);q0,t0=(x,y,z),t;out.append((round(t),round(Z),round(float(m)),round(sp)))
    pv=p
cv2.imwrite(sys.argv[2],im[::-1] if False else cv2.flip(im,0));print('t, height, tallest within 14 m, m/s',out)
