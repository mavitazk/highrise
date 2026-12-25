"""Step 0: the true downtown seawall and pier decks. SM_U02_Terrain.npz -> work/new_Terrain.npz, work/decks.pkl (deck outlines, city metres), work/shore.pkl (seawall line, promenade and Alaskan Way).
The first shoreline was a dozen hand-typed points about 40 m too far out. The pier sheds in the map data all start at the seawall, so their landward ends give the line."""
import numpy as np,cv2,pickle,sys,math
sys.path.insert(0,'../Units/U02');import geo_u02 as G,osm
SEA=G.SEA;S=np.array([G.xy(*q) for q in G.SHORE])
HB=np.array([G.xy(*q) for q in G.HARBOR]);WS=np.array([G.xy(*q) for q in G.WEST])
MID=[(-3009,-1345),(-2700,-1238),(-2383,-1148),(-2150,-1068),(-1960,-1008),(-1760,-957),(-1640,-962),(-1540,-968),(-1400,-940),(-1270,-903),(-1120,-858),(-905,-793),(-620,-697),(-330,-598),(-75,-522),(0,-514),(200,-514),(400,-514),(630,-516),(700,-540),(800,-607),(900,-696)]
NEW=np.array([tuple(p) for p in S[:4]]+MID+[tuple(p) for p in S[15:]],float);WALL=np.array(MID,float)
def dense(p,st):
    o=[];[o.extend(a+(b-a)*np.arange(max(1,int(np.linalg.norm(b-a)/st)))[:,None]/max(1,int(np.linalg.norm(b-a)/st))) for a,b in zip(p,p[1:])];return np.array(o+[p[-1]])
def normals(p):          # towards the land, which is on the +y side here
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return np.stack([-t[:,1],t[:,0]],1)
def off(p,d):return p+normals(p)*d
def seaward(q):          # seaward of the new wall, for x between its ends
    return q[...,1]<np.interp(q[...,0],WALL[:,0],WALL[:,1])
X0,Y0,NX,NY=-3100,-1500,4100,1150          # 1 m raster of the waterfront
def raster(polys):
    M=np.zeros((NY,NX),np.uint8)
    for p in polys:cv2.fillPoly(M,[np.round((np.asarray(p)-(X0,Y0))*8).astype(np.int32)],255,shift=3)
    return M
def earclip(p):
    p=np.asarray(p,float);a=lambda i,j,k:(p[j,0]-p[i,0])*(p[k,1]-p[i,1])-(p[j,1]-p[i,1])*(p[k,0]-p[i,0]);I=list(range(len(p)))
    if sum(p[i-1,0]*p[i,1]-p[i,0]*p[i-1,1] for i in I)<0:I=I[::-1]
    T=[]
    while len(I)>3:
        for n in range(len(I)):
            i,j,k=I[n-1],I[n],I[(n+1)%len(I)]
            if a(i,j,k)<=1e-9:continue
            if any(a(i,j,q)>=0 and a(j,k,q)>=0 and a(k,i,q)>=0 for q in I if q not in(i,j,k)):continue
            T.append((i,j,k));I.pop(n);break
        else:I.pop(0)
    return T+[tuple(I)]
def decks():
    yy,xx=np.mgrid[0:NY,0:NX];sea=seaward(np.stack([xx+X0,yy+Y0],-1).astype(float))&(xx+X0<905);B=[]
    for p,t,_ in osm.ways():
        c=p.mean(0)
        if not(-3100<c[0]<1000 and -1500<c[1]<-400) or len(p)<4:continue
        if seaward(p).mean()>.15:B.append(p)
    m=raster(B)
    m[(m>0)&~sea]=0;m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    hand=[[(-478,-640),(-352,-598),(-398,-690),(-520,-728)],[(-66,-510),(24,-508),(-6,-572),(-92,-584)],[(396,-505),(640,-505),(615,-620),(545,-655),(455,-625),(420,-600)],[(-925,-782),(-880,-780),(-948,-908),(-1015,-937),(-1044,-916),(-1000,-872),(-975,-876)],[(742,-560),(846,-636),(776,-764),(672,-692)],
          [(-604,-690),(-592,-688),(-603,-800),(-742,-842),(-745,-831),(-613,-791)],[(-3170,-1560),(-3060,-1500),(-2850,-1345),(-2858,-1330),(-3070,-1482),(-3180,-1545)]]
    m=np.maximum(m,raster(hand));m[~sea&(cv2.distanceTransform((~sea).astype(np.uint8),cv2.DIST_L2,5)>3)]=0;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    C,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);out=[]
    for c in C:
        if cv2.contourArea(c)<60:continue
        a=cv2.approxPolyDP(c,1.6,True)[:,0].astype(float)+(X0,Y0)
        if len(a)>=3:out.append(a)
    return out
def terrain():
    Z=np.load('work/SM_U02_Terrain.npz');v,t,m=Z['v'].astype(float),Z['t'],Z['m'];r=np.abs(v[:,2,None]-SEA-np.array([-3,2.6,2.7])).min(1)<.02;assert r[t[-76:]].all() and not r[t[-160:-76]].all(1).all()
    t,m=t[:-76],m[:-76];g=np.unique(t[m==0]);q=v[g];k=(q[:,0]>-3009)&(q[:,0]<905)&((q[:,1]>-741)|(q[:,0]<700))&(q[:,1]>-1700)&(np.hypot(q[:,0],q[:,1])<6000);s=seaward(q[:,:2]);d=np.interp(q[:,0],WALL[:,0],WALL[:,1])
    a=k&(q[:,1]<d+12);q[a,2]=np.minimum(q[a,2],SEA-3);b=k&(q[:,1]>=d+12)&(q[:,1]<d+130);q[b,2]=np.maximum(q[b,2],SEA+2.4);v[g]=q;print('lowered',a.sum(),'kept as land',b.sum())
    c=v[t].mean(1);w=(m==1)&(c[:,2]>SEA+1.2)&(c[:,2]<SEA+6)&(c[:,0]>-3100)&(c[:,0]<3600)&(c[:,1]<-380)&(c[:,1]>-4300);m=m.copy();m[w]=0;print('water left on raised ground, now ground:',w.sum())
    VV,FF,o=[],[],len(v)
    def wall(p,n):       # p: line on the water's edge, n: unit normals towards the land
        nonlocal o;V=[];F=[]
        for a_,q_ in zip(p,n):V+=[(*a_,SEA-3),(*a_,SEA+2.6),(*(a_+q_*14),SEA+2.62),(*(a_+q_*95),SEA+2.72)]
        for i in range(len(p)-1):
            j=4*i
            for x in range(3):F+=[(j+x,j+4+x,j+5+x),(j+x,j+5+x,j+1+x)]
        V=np.array(V);F=np.array(F);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);u=np.repeat((np.arange(len(p)-1)),6);flat=np.abs(N[:,2])>np.linalg.norm(N[:,:2],axis=1);w=np.where(flat,N[:,2],-(N[:,:2]*n[u]).sum(1));F[w<0]=F[w<0][:,::-1];VV.append(V);FF.append(F+o);o+=len(V)
    p=dense(NEW,60.);wall(p,normals(p))
    for P,close in((HB,True),(WS,False)):       # the coarse ground there ends in saw teeth up to 25 m long: a straight quay just outside covers them
        p=dense(np.vstack([P,P[:1]]) if close else P,50.);n=normals(p);c=HB.mean(0) if close else None
        if close:n=n*np.sign(((c-p)*n).sum(1))[:,None]
        else:
            z=lambda s_:sum(np.abs(q[:,:2]-(a+b*60*s_)).max(1).min()<40 and q[np.abs(q[:,:2]-(a+b*60*s_)).max(1).argmin(),2]>SEA+1 for a,b in zip(p,n));n=n*(1 if z(1)>z(-1) else -1)
        wall(p-n*24,n)
    V,F=np.concatenate(VV),np.concatenate(FF);F=F-len(v)
    np.savez('work/new_Terrain.npz',v=np.concatenate([v,V]).astype('f'),t=np.concatenate([t,F+len(v)]),m=np.concatenate([m,np.zeros(len(F),m.dtype)]))
if __name__=='__main__':
    terrain();D=decks();pickle.dump(D,open('work/decks.pkl','wb'));w=dense(WALL,14.);pickle.dump(dict(wall=w,prom=off(w,7.),road=off(w,33.)),open('work/shore.pkl','wb'));print('decks',len(D),'points',sum(map(len,D)))
