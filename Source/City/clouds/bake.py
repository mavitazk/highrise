"""Data for the low clouds trial. Frame: the city's own metres (x, y), heights above the sea.
python bake.py field | city      -> data/field.bin (2048^2 float16 RGBA, one tile of 4096 m), data/towers.bin (1024^2 float16 RG, 2 m a pixel), data/city.bin"""
import numpy as np,cv2,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)));SEA=-259.76;N=2048;PX=2.
wrap=lambda a,k:np.pad(a,k,mode='wrap')
def blur(a,s):k=int(s*3)+2;return cv2.GaussianBlur(wrap(a.astype('f'),k),(0,0),s)[k:-k,k:-k]
def noise(rng,cells,ax=1.,ang=0.):
    """tiling smooth noise -1..1 of a given number of features across, stretched along ang"""
    f=np.fft.fftfreq(N,1/N);fx,fy=np.meshgrid(f,f);c,s=np.cos(ang),np.sin(ang);u=(c*fx+s*fy)*ax;v=(-s*fx+c*fy);r=np.hypot(u,v);amp=np.exp(-((r-cells)/(cells*.45))**2);amp[0,0]=0
    z=np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*amp).real;return z/z.std()/2.2
def splat(H,x,y,z,r,sy,ax,ang):
    """raise H to a rounded cap: centre height z, radius r, height r*sy, long side ax times r along ang"""
    R=int(r*max(ax,1)/PX)+2;ix,iy=int(x/PX),int(y/PX);g=np.arange(-R,R+1);dx,dy=np.meshgrid((g+ix)*PX-x,(g+iy)*PX-y);c,s=np.cos(ang),np.sin(ang);q=((c*dx+s*dy)/ax)**2+(-s*dx+c*dy)**2;m=q<r*r;h=np.where(m,z+sy*np.sqrt(np.maximum(r*r-q,0)),-1e9)
    X=(g+ix)%N;Y=(g+iy)%N;I=np.ix_(Y,X);H[I]=np.maximum(H[I],h)
def field():
    g=np.random.default_rng(5);T=N*PX;WIND=1.75   # off the Sound toward the building; rolls lie across it
    swell=noise(g,7)*11+noise(g,20,.4,WIND+1.57)*11+noise(g,44,.45,WIND+1.57)*5;H=swell.copy();lively=np.clip(.5+.8*noise(g,9),0,1)
    for n,r0,r1,sy,k in((900,60,150,.34,.75),(5200,24,62,.5,.7),(17000,9,26,.62,.6)):
        B=H.copy()
        for i in range(n):
            x,y=g.random(2)*T;l=lively[int(y/PX)%N,int(x/PX)%N]
            if g.random()>.25+.75*l:continue
            r=r0+(r1-r0)*g.random()**1.7;splat(H,x,y,B[int(y/PX)%N,int(x/PX)%N]-r*sy*(1-k*(.35+.65*l)),r,sy,1+1.3*g.random()*(r>40),WIND+1.57+.5*g.standard_normal())
    # soft where the cloud has aged: there the billows melt together
    soft=np.clip(.42+.75*noise(g,11)+.35*noise(g,27),0,1);soft=soft*soft*(3-2*soft)
    a,b,c=blur(H,2.2),blur(H,9),blur(H,20);H=a*(1-soft)+(b*.8+c*.2)*soft
    # stir: slow eddies pull the shapes into curls
    p=noise(g,13)*20+noise(g,34)*5;gx,gy=(np.roll(p,-1,1)-np.roll(p,1,1)),(np.roll(p,-1,0)-np.roll(p,1,0));yy,xx=np.mgrid[:N,:N].astype('f');S=11.
    for A in 'Hs':
        Z=(H if A=='H' else soft).astype('f');k=80;Z=cv2.remap(wrap(Z,k),(xx+gy*S+k).astype('f'),(yy-gx*S+k).astype('f'),cv2.INTER_CUBIC)
        if A=='H':H=Z
        else:soft=np.clip(Z,0,1)
    lo,mid,hi=np.percentile(H,[1.5,50,98.5]);H=np.where(H<mid,195+(H-mid)*25/(mid-lo),195+(H-mid)*30/(hi-mid));H=np.minimum(H,226+(H-226)*.4)
    print('height',np.percentile(H,[0,2,25,50,75,98,100]).round(1),'slope',np.hypot(*np.gradient(blur(H,2),PX)).mean().round(2))
    o=np.stack([H,soft,blur(H,30),blur(H,8)],-1).astype('f2');o.tofile('data/field.bin');cv2.imwrite('data/field.jpg',np.clip((H-165)*3.6,0,255).astype('u1'))
def city():
    P=[];U=[];V=[]
    for f in('new_City2','new_Extras'):
        d=np.load('../work/%s.npz'%f);z=d['p'][:,:,2].max(1)-SEA;c=d['p'].mean(1);r=np.hypot(c[:,0]-18,c[:,1]-12);k=(z>105)&(r<6000);P.append(d['p'][k]);U.append(d['u0'][k]);V.append(d['u1'][k])
    P,U,V=map(np.concatenate,(P,U,V));P=P.copy();P[:,:,2]-=SEA;np.concatenate([P,U,V],-1).astype('f').tofile('data/city.bin')
    c=P.mean(1);near=np.hypot(c[:,0]-18,c[:,1]-12)<45;print('triangles',len(P),'top',P[:,:,2].max(),'near own building',near.sum(),P[near][:,:,2].max() if near.any() else 0)
    M=1024;F=np.zeros((M,M),'f')     # where towers stand up through the layer
    for t in P[P[:,:,2].max(1)>176]:cv2.fillPoly(F,[((t[:,:2]/2+M/2)*8).round().astype('i4')],1.,shift=3)
    print('tower ground',F.mean());w=np.array([np.cos(1.75),np.sin(1.75)]);S=lambda d:np.float32([[1,0,w[0]*d/2],[0,1,w[1]*d/2]]);at=lambda s,d:cv2.warpAffine(cv2.GaussianBlur(F,(0,0),s/2),S(d),(M,M))
    warm=np.clip(at(110,20)*6,0,1)*15   # downtown is warm: the layer sags and thins over it
    up=at(22,-34)*30;lee=at(26,30)*46+at(44,95)*34;np.stack([up-lee-warm,np.clip(at(20,0)*2.2+warm/40,0,1)],-1).astype('f2').tofile('data/towers.bin');cv2.imwrite('data/towers.jpg',np.clip(128+(up-lee)*4,0,255).astype('u1'))
{'field':field,'city':city}[sys.argv[1]]()
