"""Boucle with depth: rounded loops stamped at random, as in photo 8735. python loops.py [loop length mm=4.6] [height mm=1.5]
Writes T_BoucleLoops (grey, dark between the loops), T_BoucleLoops_N (normal map, Unreal's green direction) and T_BoucleLoops_NGL (the same for Blender). Seamless, 24 cm wide."""
import os,sys,numpy as np,cv2
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/textures/';N=2048;MM=N/240;LN=float(sys.argv[1]) if len(sys.argv)>1 else 4.6;HT=float(sys.argv[2]) if len(sys.argv)>2 else 1.5
rng=np.random.default_rng(5);sp=LN*.50;n=int(240/sp);g=np.stack(np.meshgrid(np.arange(n),np.arange(n)),-1).reshape(-1,2)+.0;g[:,0]+=.5*(g[:,1]%2);p=(g+rng.uniform(-.42,.42,g.shape))*N/n
H=np.zeros((N,N),np.float32);C=np.zeros((N,N),np.float32)
for x,y in p:
    a=LN*rng.uniform(.40,.58)*MM;b=a*rng.uniform(.58,.85);t=rng.normal(.5,.75);h=rng.uniform(.62,1.);r=int(a)+2;X,Y=np.meshgrid(np.arange(-r,r+1),np.arange(-r,r+1));X=X-(x%1);Y=Y-(y%1);u=X*np.cos(t)+Y*np.sin(t);v=-X*np.sin(t)+Y*np.cos(t)
    q=h*np.sqrt(np.maximum(0,1-(u/a)**2-(v/b)**2));q=q*(1+.05*np.sin(v/MM*5.5+u/MM*1.5));yy=(int(y)+np.arange(-r,r+1))%N;xx=(int(x)+np.arange(-r,r+1))%N;I=np.ix_(yy,xx);m=q>H[I];H[I]=np.where(m,q,H[I]);C[I]=np.where(m,rng.normal(1,.045),C[I])
wrap=lambda a,s:cv2.GaussianBlur(np.pad(a,64,mode='wrap'),(0,0),s)[64:-64,64:-64]
H=wrap(H,1.6);z=H*HT*MM;gx=(np.roll(z,-1,1)-np.roll(z,1,1))/2;gy=(np.roll(z,-1,0)-np.roll(z,1,0))/2;nn=np.stack([-gx,gy,np.ones_like(z)],-1);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
gl=np.clip(nn*127.5+127.5,0,255).astype(np.uint8);dx=gl.copy();dx[...,1]=255-dx[...,1];Image.fromarray(gl).save(D+'T_BoucleLoops_NGL.png');Image.fromarray(dx).save(D+'T_BoucleLoops_N.png')
c=np.clip(.76+.28*H/np.percentile(H,85),.76,1.05)*np.where(C>0,C,1);c=wrap(c.astype(np.float32),1.);Image.fromarray(np.clip(c*188,0,255).astype(np.uint8)).convert('RGB').save(D+'T_BoucleLoops.png');print('loops',len(p),'mean',round(float((c*188).mean())),'slope',round(float(np.degrees(np.arccos(nn[...,2])).mean())))
