"""Step 3: ground maps from the streets and buildings. -> work/T_Ext_Near.png (1 m per pixel, 4 km) and T_Ext_Far.png (4.4 m, 18 km): R paving, G street light, B trees and grass, A bright yards (port, stadiums).
T_Ext_Traffic.png (near only): R,G direction along the street as cos/sin of a 64 m repeat, B position across the street, A how busy. Also work/new_Trees_*.npz"""
import numpy as np,cv2,pickle,sys,math
sys.path.insert(0,'../Units/U02');import geo_u02 as G,osm
from city import ground,height_grid,SEA
W=osm.ways();ST=pickle.load(open('work/streets.pkl','rb'))
X=[('1st',[(47.5980,-122.3343),(47.5400,-122.3343)],15,2),('4th',[(47.5985,-122.3290),(47.5400,-122.3290)],17,2),('6th',[(47.5960,-122.3262),(47.5500,-122.3262)],10,1),('air',[(47.5960,-122.3240),(47.5850,-122.3213),(47.5700,-122.3200),(47.5480,-122.3170)],13,2),('occ',[(47.5920,-122.3331),(47.5600,-122.3331)],9,1),
 ('hol',[(47.5862,-122.3400),(47.5862,-122.3180)],12,2),('lan',[(47.5797,-122.3400),(47.5797,-122.3210)],12,2),('spo',[(47.5715,-122.3220),(47.5713,-122.3420),(47.5705,-122.3620)],24,3),('roy',[(47.5924,-122.3390),(47.5924,-122.3270)],14,2),('hor',[(47.5770,-122.3380),(47.5770,-122.3215)],10,1),('bri',[(47.5895,-122.2950),(47.5895,-122.2560),(47.5850,-122.2300)],26,3),
 ('520',[(47.6445,-122.3215),(47.6440,-122.3050),(47.6405,-122.2600),(47.6360,-122.2350)],24,3),('ell',[(47.6190,-122.3585),(47.6260,-122.3700),(47.6330,-122.3760),(47.6550,-122.3762),(47.6900,-122.3762)],16,2),('eas',[(47.6400,-122.3255),(47.6300,-122.3283)],12,2)]
def water():       # lakes and canal: faces of the terrain that use its water material; 5 m per pixel, row 0 = +y
    Z=np.load('work/new_Terrain.npz');T=Z['v'][Z['t'][Z['m']==1]][:,:,:2];M=np.zeros((3600,3600),np.uint8);T=T[np.abs(T).max((1,2))<9000];q=np.round(np.stack([(T[:,:,0]+9000)*.2,(9000-T[:,:,1])*.2],2)*16).astype(np.int32)
    for a in q:cv2.fillConvexPoly(M,a,255,shift=4)
    return M
WATER=water()
def dense(L,st=20):
    p=np.array([G.xy(*q) for q in L]);o=[a+(b-a)*j/n for a,b in zip(p,p[1:]) for n in[max(2,int(np.linalg.norm(b-a)/st))] for j in range(n)];return np.array(o+[p[-1]])
ST=[(p,w,2 if w>8 and np.linalg.norm(p[-1]-p[0])>420 and np.abs(p.mean(0)).max()<1300 else min(k,2) if np.abs(p.mean(0)).max()<1300 or w>12.5 and len(p)>12 or k==3 else 1) if k<3 else (p,w,3) for p,w,k in ST]+[(dense(L),w,k) for _,L,w,k in X]
SHQ=pickle.load(open('work/shore.pkl','rb'));DK=pickle.load(open('work/decks.pkl','rb'));
def clip(L):       # the map gaps between pier sheds are not streets: end every street at Alaskan Way
    o=[];wl=SHQ['wall'];rd=SHQ['road']
    for p,w,k in L:
        q=np.concatenate([a+(b-a)*np.arange(m)[:,None]/m for a,b in zip(p,p[1:]) for m in[max(1,int(np.linalg.norm(b-a)/8))]]+[p[-1:]]);c=q.mean(0)
        if not(wl[0,0]-200<c[0]<wl[-1,0]+200 and -1500<c[1]<-250):o.append((p,w,k));continue
        dr=np.sqrt(((q[:,None]-rd[None])**2).sum(2)).min(1);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;g=np.gradient(rd,axis=0);g/=np.linalg.norm(g,axis=1)[:,None];par=np.abs((t*g[((q[:,None]-rd[None])**2).sum(2).argmin(1)]).sum(1))>.9
        ok=((q[:,1]>np.interp(q[:,0],wl[:,0],wl[:,1])+30)|(q[:,0]>wl[-1,0]))&~(par&(dr<34));i=np.flatnonzero(ok)
        for r in np.split(i,np.flatnonzero(np.diff(i)>1)+1):
            if len(r)>4:o.append((q[r],w,k))
    return o
ST=clip(ST);ST.append((SHQ['road'],22,2))      # Alaskan Way
def maps(R,N,near):
    s=N/(2*R);px=lambda p:np.round((np.stack([p[:,0]+R,R-p[:,1]],1)*s-.5)*16).astype(np.int32)     # image row 0 = +y (north side), matches Unreal V when y is flipped
    pave=np.zeros((N,N),np.uint8);lamp=np.zeros((N,N),np.float32);soft=np.zeros((N,N),np.float32);tr=np.zeros((N,N,4),np.float32);rg=np.random.default_rng(3)
    for p,w,k in sorted(ST,key=lambda a:a[2]):
        q=px(p)
        if (q.max(0)<0).any() or (q.min(0)>N*16).any():continue
        cv2.polylines(pave,[q],False,255,max(1,int(round(w*1.25*s))),shift=4,lineType=cv2.LINE_AA)
        amp=(.42,.85,1.)[k-1];cv2.polylines(soft,[q],False,amp,max(1,int(round(w*1.1*s))),shift=4)
        if near:
            d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=int(d[-1]/ (26 if k>1 else 34));side=1
            for i in range(n):
                t=(i+.5)*d[-1]/n;j=min(np.searchsorted(d,t),len(p)-1);j=max(j,1);e=p[j]-p[j-1];e/=np.linalg.norm(e)+1e-9;c=p[j-1]+e*(t-d[j-1])+np.array([-e[1],e[0]])*side*w*.5;side=-side
                a=int((c[0]+R)*s),int((R-c[1])*s)
                if 0<=a[0]<N and 0<=a[1]<N:cv2.circle(lamp,a,3 if k>1 else 2,amp*float(rg.uniform(.7,1.2)),-1)
            for a,b,da,db in zip(p,p[1:],d,d[1:]):
                L=np.linalg.norm(b-a);
                if L<.5:continue
                e=(b-a)/L;nrm=np.array([-e[1],e[0]]);m=max(1,int(L));hw=max(w*.5,3.5)
                g=np.stack(np.meshgrid(np.arange(0,L,.7),np.arange(-hw,hw+.1,.7)),-1).reshape(-1,2);c=a+g[:,:1]*e+g[:,1:]*nrm;ij=np.stack([(c[:,0]+R)*s,(R-c[:,1])*s],1).astype(int);ok=((ij>=0)&(ij<N)).all(1);ij=ij[ok];ph=(da+g[ok,0])*2*math.pi/64.;off=g[ok,1]/hw
                tr[ij[:,1],ij[:,0]]=np.stack([.5+.5*np.cos(ph),.5+.5*np.sin(ph),.5+.5*off,np.full(len(ph),(.35,.75,1.)[k-1])],1)
    if near:light=cv2.GaussianBlur(lamp,(0,0),5*s)*2.6+cv2.GaussianBlur(soft,(0,0),7*s)*.5+cv2.GaussianBlur(soft,(0,0),22*s)*.35
    else:light=soft*.8+cv2.GaussianBlur(soft,(0,0),1.6)*.55
    # buildings and trees
    b=np.zeros((N,N),np.uint8)
    for p,t,_ in W:
        if np.abs(p).max()<R:cv2.fillPoly(b,[px(p)],255,shift=4)
    dens=cv2.GaussianBlur((b>0).astype(np.float32),(0,0),60*s);H=cv2.resize(height_grid(),None,fx=1,fy=1);n=len(H);c0=int((9000-R)/18000*n);H=cv2.resize(H[c0:n-c0,c0:n-c0],(N,N),interpolation=cv2.INTER_LINEAR)[::-1];land=(H>SEA+2.2)&~cv2.warpAffine(WATER,np.float32([[N/(2*R)/.2,0,N/2-1800*N/(2*R)/.2],[0,N/(2*R)/.2,N/2-1800*N/(2*R)/.2]]),(N,N),flags=cv2.INTER_LINEAR).astype(np.float32).__gt__(110)
    y,x=np.mgrid[0:N,0:N].astype(np.float32);xm=x/s-R;ym=R-y/s;e=(xm-19.28)*G.C+(ym-19.2)*G.S;no=-(xm-19.28)*G.S+(ym-19.2)*G.C;lat=no/111200+47.6088;lon=e/75050+-122.335
    sh=np.zeros((N,N),np.uint8);cv2.polylines(sh,[px(SHQ['road']+(0,14))],False,255,int(94*s),shift=4);land|=sh>0;dk=np.zeros((N,N),np.uint8);[cv2.fillPoly(dk,[px(d_)],255,shift=4) for d_ in DK]
    flat=((lat<47.598)&(lon<-122.320)&(lon>-122.366)&(H<SEA+14))|((lat>47.627)&(lat<47.645)&(lon<-122.374)&(lon>-122.392)&(H<SEA+9))
    noise=lambda sc,seed:cv2.resize(np.random.default_rng(seed).random((max(3,int(2*R/sc)),)*2).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
    core=np.exp(-((xm+60)**2+(ym+20)**2)/(1500.**2));tree=np.clip(.30+.9*(noise(70,1)-.45)+.5*(noise(400,2)-.4),0,1);tree=np.where(dens<.035,.9,tree)*(1-np.clip(core*1.35,0,.93));tree=np.where(flat|(H<SEA+5),0,tree)*land;tree=np.where((pave>90)|(b>0),0,tree);tree=cv2.GaussianBlur(tree.astype(np.float32),(0,0),max(.6,2.5*s))
    pr=np.zeros((N,N),np.uint8);cv2.polylines(pr,[px(SHQ['prom']+(0,9))],False,255,max(1,int(5*s)),shift=4);tree=np.where((pr>0)&(b==0)&(pave<90),np.maximum(tree,.55),tree)      # trees along the promenade
    yard=np.zeros((N,N),np.float32)
    for la,lo,r_,a in((47.5820,-122.3490,620,.9),(47.5770,-122.3500,560,.8),(47.5800,-122.3600,420,.9),(47.5915,-122.3405,330,.7),(47.5914,-122.3325,170,1.),(47.5952,-122.3316,170,1.),(47.6310,-122.3830,420,.65),(47.6385,-122.3790,420,.4),(47.6215,-122.3540,190,.7),(47.6063,-122.3415,170,.8),(47.6022,-122.3385,170,.8)):
        cx,cy=G.xy(la,lo);yard=np.maximum(yard,a*np.clip(1.6-1.6*np.hypot(xm-cx,ym-cy)/r_,0,1))
    yard*=land*np.where(b>0,.35,1)*np.clip(noise(48,5)*1.7-.35,0,1);yard=cv2.GaussianBlur(yard.astype(np.float32),(0,0),max(.7,4*s))
    k=lambda a:(np.clip(a,0,1)*255).astype(np.uint8);name='Near' if near else 'Far';light=np.where(land,light,light*(pave>0));light=np.maximum(light,cv2.GaussianBlur((dk>0).astype(np.float32),(0,0),max(.8,3*s))*.55)
    cv2.imwrite(f'work/T_Ext_{name}.png',np.dstack([k(tree),k(np.sqrt(np.clip(light/1.6,0,1))),np.where(land|(pave>0),pave,0),np.maximum(k(yard),2)]))        # BGRA; alpha never 0, Unreal's importer repaints pixels that are fully transparent
    if near:cv2.imwrite('work/T_Ext_Traffic.png',np.dstack([k(tr[:,:,2]),k(tr[:,:,1]),k(tr[:,:,0]),np.maximum(k(tr[:,:,3]),2)]))
    return tree,land,H,s,pave,b
def trees(tree,H,s,R,count,f,seed,hmul=1.,lim=None):
    rg=np.random.default_rng(seed);N=len(tree);P=[]
    while sum(map(len,P))<count:
        q=rg.integers(0,N,(count*3,2));r=np.hypot(q[:,0]-N/2,q[:,1]-N/2)/s;w=tree[q[:,1],q[:,0]]*np.clip(1.15-r/7500,.12,1);ok=(rg.random(len(q))<w*.8)&((r<lim) if lim else True);P.append(q[ok]+rg.random((ok.sum(),2)))
    q=np.concatenate(P)[:count];x=q[:,0]/s-R;y=R-q[:,1]/s;z=np.maximum(ground(np.stack([x,y],1)),SEA+1);n=len(x);ev=rg.random(n)<(.5 if lim is None and R>5000 else .22);h=np.where(ev,rg.uniform(9,24,n),rg.uniform(6,14,n))*hmul;w=np.where(ev,h*rg.uniform(.16,.24,n),h*rg.uniform(.32,.48,n));m=4;a=rg.random(n)*6.28
    ring=lambda f_,zz:[np.stack([x+w*f_*np.cos(a+i*2*np.pi/m),y+w*f_*np.sin(a+i*2*np.pi/m),z+h*zz],1) for i in range(m)]
    lo=[np.where(ev[:,None],A,B) for A,B in zip(ring(1.,.12),ring(.7,.22))];hi=[np.where(ev[:,None],A,B) for A,B in zip(ring(.55,.52),ring(1.,.62))];top=np.stack([x,y,z+h],1);bot=np.stack([x,y,z],1);F=[]
    for i in range(m):j=(i+1)%m;F+=[np.stack([lo[i],lo[j],hi[j]],1),np.stack([lo[i],hi[j],hi[i]],1),np.stack([hi[i],hi[j],top],1),np.stack([lo[j],lo[i],bot],1)]
    F=np.concatenate(F);u1=np.zeros((len(F),3,2));u1[:,:,0]=np.tile(np.where(ev,22,23)+rg.uniform(.01,.98,n),4*m)[:,None];u1[:,:,1]=F[:,:,2]-np.tile(z,4*m)[:,None];np.savez(f,p=F.astype('f'),u0=F[:,:,:2].astype('f'),u1=u1.astype('f'));print(f,n,len(F))
if __name__=='__main__':
    t,l,H,s,p,b=maps(2048.,4096,True);trees(t,H,s,2048.,16000,'work/new_Trees_Near.npz',1,.68)
    t,l,H,s,p,b=maps(9000.,4096,False);trees(t,H,s,9000.,130000,'work/new_Trees_Far.npz',2)
