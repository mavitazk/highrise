"""Street centre lines worked out from the saved buildings: outside downtown from odd and even house numbers, downtown from the straight gaps between blocks. -> work/streets.pkl [(points Nx2, width m, class)]  class 2 main, 1 street, 3 freeway"""
import numpy as np,cv2,re,pickle,collections,math,sys
sys.path.insert(0,'.');sys.path.insert(0,'../Units/U02');import osm,geo_u02 as G
W=osm.ways();print('ways',len(W));c=np.array([w[0].mean(0) for w in W])
S=[];by=collections.defaultdict(list)
for i,(p,t,_) in enumerate(W):
    m=re.match(r'\d+',t.get('addr:housenumber',''));s=t.get('addr:street')
    if m and s:by[s.lower()].append((c[i,0],c[i,1],int(m.group())))
MAIN=re.compile(r'\b(aurora|mercer|denny|rainier avenue|broadway|madison|15th avenue (west|northwest|east)|elliott|western|fauntleroy|california|delridge|1st avenue|4th avenue south|airport|beacon|martin luther|23rd|12th|boren|jackson|yesler|market|leary|westlake|eastlake|dexter|fremont|stone way|45th|50th|65th|85th|roosevelt|queen anne avenue|nickerson|union|pine|pike|olive|stewart|lake city|sand point|montlake|24th avenue|admiral|avalon|alaska|holgate|spokane|dearborn|genesee|othello|harbor)',re.I)
for name,L in by.items():
    q=np.array(L,float)
    if len(q)<6:continue
    x=q[:,:2];d=np.linalg.svd(x-x.mean(0),full_matrices=False)[2][0]
    # true street direction: the grid runs N-S and E-W away from downtown; let the data choose between its own axis and those
    s=(x-x.mean(0))@d;o=(x-x.mean(0))@np.array([-d[1],d[0]]);k=np.argsort(s);s,o,n=s[k],o[k],q[k,2]
    pts=[];par=n%2==0
    for t in np.arange(s[0]-30,s[-1]+31,30.):
        w=np.abs(s-t)<75;a,b=o[w&par],o[w&~par]
        if len(a) and len(b):
            u,v=np.median(a),np.median(b)
            if 14<abs(u-v)<75:pts.append((t,(u+v)/2))
            elif abs(u-v)<=14:continue
        elif len(a)+len(b)>1 and pts and t-pts[-1][0]<200:continue
    if len(pts)<3:continue
    P=np.array(pts);cut=np.nonzero((np.diff(P[:,0])>170)|(np.abs(np.diff(P[:,1]))>22))[0]+1
    for g in np.split(P,cut):
        if len(g)<3:continue
        y=np.convolve(np.pad(g[:,1],2,'edge'),np.ones(5)/5,'valid');y=y if np.ptp(y)>6 else np.full(len(y),y.mean())
        g=np.stack([g[:,0],y],1);g=np.concatenate([[g[0]-[45,0]],g,[g[-1]+[45,0]]])
        S.append((x.mean(0)+g[:,:1]*d+g[:,1:]*np.array([-d[1],d[0]]),13. if MAIN.search(name) else 8.,2 if MAIN.search(name) else 1))
print('address streets',len(S),'km',round(sum(np.linalg.norm(np.diff(a,axis=0),axis=1).sum() for a,_,_ in S)/1000))
# downtown: straight gaps. mask 1 px = 1 m, +-2600 m
R=2600;N=2*R;px=lambda p:np.round((np.asarray(p)+R)*8).astype(np.int32)
Z=np.load('work/City_Buildings_v4.npz');v,t=Z['v'],Z['t'];B=np.zeros((N,N),np.uint8);near=(np.abs(v[t][:,:,:2]).max((1,2))<R)
nz=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])[:,2]
for a in v[t[near&(nz>1e-3)]][:,:,:2]:cv2.fillConvexPoly(B,px(a),255,shift=3)
for p,tg,_ in W:
    if np.abs(p).max()<R:cv2.fillPoly(B,[px(p)],255,shift=3)
sea=np.zeros((N,N),np.uint8);land=[G.xy(*p) for p in G.SHORE]+[G.xy(47.570,-122.300),G.xy(47.640,-122.300)];cv2.fillPoly(sea,[px(np.clip(land,-9000,9000))],255,shift=3)
free=((B==0)&(sea>0)).astype(np.uint8)*255;cv2.imwrite('work/free.png',free)
tn=math.degrees(math.atan2(G.S,G.C));print('true east at',round(tn,1))
cand=np.zeros((N,N),np.uint8);found=[]
def lines(theta,L=150,wmin=11,wmax=46):
    m=cv2.getRotationMatrix2D((N/2,N/2),theta,1);r=cv2.warpAffine(free,m,(N,N),flags=cv2.INTER_NEAREST);op=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((1,L),np.uint8));inv=cv2.invertAffineTransform(m);out=[]
    n,lab,st,_=cv2.connectedComponentsWithStats((op>0).astype(np.uint8),connectivity=4)
    for y in range(0,N,1):pass
    # rows: run-length down each column every 20 m gives the corridor's centre and width
    seg=collections.defaultdict(list)
    for x in range(10,N,20):
        col=op[:,x]>0;e=np.flatnonzero(np.diff(np.r_[0,col.astype(np.int8),0]))
        for a,b in zip(e[::2],e[1::2]):
            if wmin<=b-a<=wmax:seg[x].append(((a+b)/2,b-a))
    act=[]
    for x in range(10,N,20):
        new=[]
        for yc,w in seg[x]:
            k=next((a for a in act if a[-1][0]==x-20 and abs(a[-1][1]-yc)<7 and a not in new),None)
            if k is None:k=[];out.append(k)
            k.append((x,yc,w));new.append(k)
        act=[a for a in new]
    for a in out:
        a=np.array(a)
        if len(a)<8:continue
        p=np.stack([a[:,0],cv2.blur(a[:,1].astype(np.float32).reshape(-1,1),(1,7),borderType=cv2.BORDER_REPLICATE).ravel(),np.ones(len(a))],1)@inv.T-R
        yield p,float(np.median(a[:,2]))
D=[]
for th in(0,90,-19,71,-13,77,tn,tn+90,tn-90 if 0 else tn):
    for p,w in lines(th):D.append((p,min(w*.62,17),2 if w>21 else 1))
keep=[]
D.sort(key=lambda a:-len(a[0]));used=np.zeros((N,N),np.uint8)
for p,w,k in D:
    ii=np.clip((p+R).astype(int),0,N-1);ov=used[ii[:,1],ii[:,0]]>0
    q=[g for g in np.split(np.arange(len(p)),np.flatnonzero(np.diff(ov.astype(int)))+1) if not ov[g[0]] and len(g)>=6]
    for g in q:keep.append((p[g],w,k));cv2.polylines(used,[px(p[g])],False,255,int(max(10,w*.8)),shift=3)
print('gap streets',len(keep))
def far_from_used(p):
    a=np.abs(p).max(1)<R-1;ii=np.clip((p+R).astype(int),0,N-1);return ~(a&(used[ii[:,1],ii[:,0]]>0))
T=[]
for p,w,k in S:
    f=np.concatenate([p[:-1]+(p[1:]-p[:-1])*j/3 for j in range(3)]);f=f[np.argsort((f-f[0])@(p[-1]-p[0]))];o=far_from_used(f)
    for g in np.split(np.arange(len(f)),np.flatnonzero(np.diff(o.astype(int)))+1):
        if o[g[0]] and len(g)>4:T.append((f[g],w,k))
I5=[(47.7300,-122.3290),(47.7000,-122.3290),(47.6750,-122.3215),(47.6600,-122.3225),(47.6500,-122.3225),(47.6420,-122.3215),(47.6340,-122.3240),(47.6270,-122.3288),(47.6200,-122.3290),(47.6150,-122.3300),(47.6110,-122.3310),(47.6080,-122.3288),(47.6045,-122.3265),(47.6010,-122.3230),(47.5965,-122.3205),(47.5900,-122.3200),(47.5800,-122.3205),(47.5700,-122.3208),(47.5600,-122.3200),(47.5450,-122.3110),(47.5300,-122.2950)]
I90=[(47.5965,-122.3205),(47.5935,-122.3130),(47.5900,-122.3000),(47.5900,-122.2880),(47.5895,-122.2600)]
AWAY=[(47.6300,-122.3800),(47.6225,-122.3650),(47.6165,-122.3560)];VIA=[(47.6130,-122.3490),(47.6085,-122.3425),(47.6045,-122.3385),(47.6005,-122.3365),(47.5960,-122.3365),(47.5900,-122.3390),(47.5800,-122.3390),(47.5700,-122.3395),(47.5500,-122.3340)]
SR99=[(47.7300,-122.3450),(47.6800,-122.3445),(47.6560,-122.3472),(47.6460,-122.3472),(47.6350,-122.3440),(47.6260,-122.3440)]
def dense(L):
    p=np.array([G.xy(*q) for q in L]);o=[]
    for a,b in zip(p,p[1:]):n=max(2,int(np.linalg.norm(b-a)/25));o+=[a+(b-a)*j/n for j in range(n)]
    o=np.array(o+[p[-1]]);k=np.ones(9)/9;s=np.stack([np.convolve(np.pad(o[:,i],4,'edge'),k,'valid') for i in(0,1)],1);s[0],s[-1]=o[0],o[-1];return s
H=[(dense(I5),34.,3),(dense(I90),30.,3),(dense(AWAY),16.,2),(dense(VIA),20.,2),(dense(SR99),22.,2)]
ALL=keep+T+H;pickle.dump(ALL,open('work/streets.pkl','wb'));print('all',len(ALL),'km',round(sum(np.linalg.norm(np.diff(a,axis=0),axis=1).sum() for a,_,_ in ALL)/1000))
V=cv2.merge([255-free//3]*3)
for p,w,k in ALL:cv2.polylines(V,[px(np.clip(p,-9000,9000))],False,((0,140,255),(0,90,255),(255,60,0))[k-1] if k<4 else 0,max(2,int(w*.7)),shift=3)
cv2.imwrite('work/streets.jpg',cv2.resize(V[::-1],(1500,1500),interpolation=cv2.INTER_AREA))
F=np.full((1800,1800,3),25,np.uint8)
for q in c[np.abs(c).max(1)<9000]:F[int((9000-q[1])/10)%1800,int((q[0]+9000)/10)%1800]=110
for p,w,k in ALL:cv2.polylines(F,[np.round(np.stack([(p[:,0]+9000)/10,(9000-p[:,1])/10],1)*8).astype(np.int32)],False,((0,200,255),(0,110,255),(255,120,40))[k-1],k if k<3 else 3,shift=3)
cv2.imwrite('work/streets-far.jpg',F)
