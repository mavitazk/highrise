"""Step 1 of the new city: every wall gets floors and window bays, every building a style. work/*.npz -> work/new_<name>.npz (triangle soup + 2 UV sets + material).
UV0 = (window bays along the wall, floors above the street); UV1 = (style + random 0..1, metres above the street). Walls too narrow for a window get bay = -1. Roofs: UV0 = metres.
python city.py main | low NE ..."""
import numpy as np,sys,os,pickle,cv2,math
sys.path.insert(0,'../Units/U02');import geo_u02 as G,osm
SEA=G.SEA;WK='work/'
def height_grid():
    f=WK+'height.npy'
    if os.path.exists(f):return np.load(f)
    Z=np.load(WK+'new_Terrain.npz');v,t=Z['v'],Z['t'];N=3600;R=9000.;H=np.full((N,N),SEA,np.float32);p=np.round((v[:,:2]+R)/(2*R)*N*16).astype(np.int32)
    T=v[t];z=T[:,:,2].mean(1);ok=(np.abs(T[:,:,:2]).min((1,2))<R)
    for q,h in zip(p[t[ok]],z[ok]):cv2.fillConvexPoly(H,q,float(h),shift=4)
    H=cv2.GaussianBlur(H,(0,0),1.2);np.save(f,H);return H
def ground(xy):
    H=height_grid();N=len(H);c=np.clip((np.asarray(xy)+9000)/18000*N,0,N-1).astype(int);return np.maximum(H[c[...,1],c[...,0]],SEA+1.)
def comps(v,t):
    _,w=np.unique((v*50).round().astype(np.int64),axis=0,return_inverse=True);w=w.ravel();e=w[np.concatenate([t[:,:2],t[:,1:]])];l=np.arange(w.max()+1)
    while True:
        q=l.copy();mn=np.minimum(l[e[:,0]],l[e[:,1]]);np.minimum.at(q,e[:,0],mn);np.minimum.at(q,e[:,1],mn);q=q[q]
        if (q==l).all():break
        l=q
    return np.unique(l[w],return_inverse=True)[1].ravel()
# styles: 0 black glass, 1 green-blue glass, 2 pale glass, 3 beige grid, 4 white grid, 5 ribbon concrete, 6 balcony tower, 7 brick, 8 old terracotta, 9 brown granite, 10 shop/low commercial, 11 house, 12 apartments, 13 shed or pier, 14 parking, 15 vertical fins
BAY=np.array([1.6,1.6,1.6,3.2,3.0,1.6,3.4,2.9,2.8,1.6,4.2,3.4,3.2,7.0,8.0,1.5]);FH=np.array([3.95,3.9,3.7,3.9,3.4,3.9,3.05,3.5,3.6,3.95,4.2,2.9,3.0,6.0,3.2,3.95])
NAMED={'1201 Third Avenue':3,'JPMorganChase Center':1,'Qualtrics Tower':15,'West Edge Tower':1,'Century Square':3,'Seattle Tower':7,'Fifteen Twenty-One Second Avenue':0,'1000 Second Avenue':0,'Helios':0,'The Emerald':2,'Harbor Steps Southwest Tower':12,'Newmark Tower':12,'Henry M. Jackson Federal Building':9,
 'U.S. Bank Centre':9,'520 Pike Tower':5,'Westlake Center':3,'Qwest Plaza':0,'Nordstrom':8,'The Westin Seattle':3,'The Tower Building':3,'Amazon.com Doppler':0,'Escala':6,'1505 5th Avenue':8,'First Light Seattle':1,'Benaroya Hall':10,'Sorreano Parking Garage':14,'West Edge Garage':14,'Olympic Garage':14,
 'Rainier Tower':4,'Financial Center':5,'Safeco Plaza':0,'Fairmont Olympic Hotel':8,'W Hotel Seattle':5,'901 Fifth':9,'Fourth and Madison Building':2,'Docusign Tower':9,'5th and Madison Condos':6,'Madison Centre':1,'Columbia Center':0,'Seattle Municipal Tower':9,'800 Fifth Avenue':2,'Kimpton Hotel Monaco Seattle':12,'Madison Tower/Hotel 1000':12,
 'Pacific Telephone and Telegraph Co':7,'Ovation Towers':6,'Crowne Plaza Seattle Downtown':5,'Renaissance Seattle Hotel':5,'Park Place':9,'Coliseum Theater Building':8,'First & Stewart Building':7,'Kress Building':8,'Harold Poll Building':7}
def analyse(v,t,name):
    l=comps(v,t);n=l.max()+1;lo=np.full((n,3),1e9);hi=-lo
    for a in range(3):np.minimum.at(lo[:,a],l,v[:,a]);np.maximum.at(hi[:,a],l,v[:,a])
    return l,n,lo,hi
def build(name,out,low):
    Z=np.load(WK+name+'.npz');v,t=Z['v'].astype(np.float64),Z['t'];l,n,lo,hi=analyse(v,t,name);rng=np.random.default_rng(7);c=(lo+hi)/2;ext=hi-lo
    T=v[t];cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(cr,axis=1);keep=A>1e-6;t,T,cr,A=t[keep],T[keep],cr[keep],A[keep];nn=cr/A[:,None];cp=l[t[:,0]]
    foot=np.bincount(cp,np.maximum(cr[:,2],0)/2,n);street=ground(c[:,:2])
    grp=np.arange(n);nm=['']*n;tags=[{}]*n
    if not low:                       # stacked parts of one building share floors and style
        W=[w for w in osm.ways() if np.abs(w[0].mean(0)).max()<9000];ar=np.array([np.ptp(w[0][:,0])*np.ptp(w[0][:,1]) for w in W]);bb=np.array([[*w[0].min(0),*w[0].max(0)] for w in W])
        best=np.full(n,-1)
        for i in np.argsort(-ar):     # smaller buildings overwrite larger ones only when named
            p=W[i][0];q=np.flatnonzero((c[:,0]>bb[i,0])&(c[:,0]<bb[i,2])&(c[:,1]>bb[i,1])&(c[:,1]<bb[i,3]))
            for k in q:
                if (best[k]<0 or 'name' in W[i][1] and ar[i]<2.5*foot[k]+3000) and cv2.pointPolygonTest(p.astype(np.float32).reshape(-1,1,2),(float(c[k,0]),float(c[k,1])),False)>=0:best[k]=i
        for k in range(n):
            if best[k]>=0:nm[k]=W[best[k]][1].get('name','');tags[k]=W[best[k]][1];grp[k]=n+best[k]
        grp=np.unique(grp,return_inverse=True)[1].ravel()
    g=grp.max()+1;gb=np.full(g,1e9);gt=-gb.copy();np.minimum.at(gb,grp,np.maximum(lo[:,2],street-6));np.maximum.at(gt,grp,hi[:,2]);gb=np.minimum(gb,gt-2.5);H=(gt-gb)[grp];gr=rng.random(g)[grp];d=np.hypot(c[:,0],c[:,1]);q=rng.random(g)[grp]
    s=np.full(n,10)
    pick=lambda opts:np.array(opts)[(q*len(opts)).astype(int)]
    h=H;s=np.where(h>=60,np.where(d<900,pick([0,0,1,2,3,5,5,9,9,15]),pick([0,1,2,6,6,6,12,12,1,15])),s)
    s=np.where((h>=22)&(h<60),np.where(d<1200,pick([7,8,8,5,5,3,12,12,10,2]),pick([12,12,12,7,2,2,6,5])),s);s=np.where((h>=10.5)&(h<22),pick([12,12,12,7,10,8,5]),s)
    s=np.where(h<10.5,np.where(foot<330,11,np.where(foot<1200,pick([10,12,10,13]),13)),s)
    s=np.where((h<10.5)&(foot<330)&(d<1500)&(~np.bool_(low)),10,s);over=c[:,2]*0+ (street<SEA+1.5);s=np.where((over>0)&(h<25),13,s)
    for k in range(n):
        if nm[k] in NAMED:s[k]=NAMED[nm[k]]
        elif 'parking' in tags[k].get('building','')+tags[k].get('amenity',''):s[k]=14
        elif tags[k].get('building:material')=='brick' and h[k]<120:s[k]=7
    # wall bays
    wall=np.abs(nn[:,2])<.35;w=np.flatnonzero(wall);cw=cp[w];az=np.arctan2(nn[w,1],nn[w,0]);tx=np.stack([-np.sin(az),np.cos(az)],1);off=(T[w,:,:2].mean(1)*np.stack([np.cos(az),np.sin(az)],1)).sum(1)
    key=np.stack([cw,np.round(np.degrees(az)/3).astype(int)%120,np.round(off/.6).astype(int)],1);_,sg=np.unique(key,axis=0,return_inverse=True);sg=sg.ravel();m=sg.max()+1
    a0=np.zeros(m);a0[sg]=az;tg=np.stack([-np.sin(a0),np.cos(a0)],1);S=(T[w][:,:,:2]*tg[sg][:,None,:]).sum(2);smin=np.full(m,1e9);smax=-smin;np.minimum.at(smin,sg,S.min(1));np.maximum.at(smax,sg,S.max(1));wd=smax-smin;sc=np.zeros(m,int);sc[sg]=cw
    bay=BAY[s];cnt=np.bincount(sc,minlength=n);nb=np.round(wd/bay[sc]);curved=(cnt>=14)&(ext[:,:2].max(1)>12);cu=curved[sc]
    order=np.lexsort((a0,sc));cum=np.zeros(m);ww=wd[order];cs=np.cumsum(ww)-ww;first=np.zeros(n);fi=np.unique(sc[order],return_index=True);first[fi[0]]=cs[fi[1]];cum[order]=cs-first[sc[order]]
    U=np.where(cu[sg][:,None],(cum[sg][:,None]+S-smin[sg][:,None])/bay[cw][:,None],(S-smin[sg][:,None])/np.maximum(wd[sg],.01)[:,None]*np.maximum(nb[sg],1)[:,None])
    U=np.where((~cu[sg]&(wd[sg]<bay[cw]*.55))[:,None],-1.,U)
    uv0=T[:,:,:2].copy();uv1=np.zeros_like(uv0);nf=np.maximum(np.round((gt-gb)[grp]/FH[s]),1);fh=H/nf;uv0[w,:,0]=U;uv0[w,:,1]=(T[w][:,:,2]-gb[grp][cw][:,None])/fh[cw][:,None]
    uv1[:,:,0]=(s+np.clip(gr,.002,.998))[cp][:,None];uv1[:,:,1]=T[:,:,2]-street[cp][:,None]
    P,U0,U1=[T],[uv0],[uv1];rep=dict(parts=n,styles=np.bincount(s,minlength=16).tolist())
    # longest wall of each part gives its direction
    od=np.argsort(wd);dirn=np.zeros(n);dirn[sc[od]]=a0[od]
    def add(F,ua,ub):P.append(F);U0.append(ua);U1.append(ub)
    ca,sa=np.cos(dirn),np.sin(dirn)
    def obb(k):
        lx,ly=np.full(n,1e9),np.full(n,1e9);hx,hy=-lx,-ly;X=v[:,0]*ca[l]+v[:,1]*sa[l];Y=-v[:,0]*sa[l]+v[:,1]*ca[l]
        np.minimum.at(lx,l,X);np.maximum.at(hx,l,X);np.minimum.at(ly,l,Y);np.maximum.at(hy,l,Y);return lx,hx,ly,hy
    lx,hx,ly,hy=obb(0);wx,wy=hx-lx,hy-ly;box=wx*wy
    def world(k,x,y,z):return np.stack([x*ca[k]-y*sa[k],x*sa[k]+y*ca[k],z],-1)
    # pitched roofs on houses
    k=np.flatnonzero((s==11)&(foot>35)&(foot/np.maximum(box,1)>.62)&(np.minimum(wx,wy)>4)&(np.maximum(wx,wy)<32))
    if len(k):
        swap=wy[k]>wx[k];x0,x1,y0,y1=lx[k]-.4,hx[k]+.4,ly[k]-.4,hy[k]+.4;z=hi[k,2]-.05;rise=np.minimum(wx,wy)[k]*(.28+.2*q[k]);ym,xm=(y0+y1)/2,(x0+x1)/2;hip=np.where(gr[k]<.35,.3,0)*np.minimum(wx,wy)[k]
        a=world(k,x0,y0,z);b=world(k,x1,y0,z);cc=world(k,x1,y1,z);dd=world(k,x0,y1,z);e=np.where(swap[:,None],world(k,xm,y0+hip,z+rise),world(k,x0+hip,ym,z+rise));f=np.where(swap[:,None],world(k,xm,y1-hip,z+rise),world(k,x1-hip,ym,z+rise))
        sw=swap[:,None,None];F=np.concatenate([np.where(sw,np.stack([b,cc,f],1),np.stack([a,b,f],1)),np.where(sw,np.stack([b,f,e],1),np.stack([a,f,e],1)),np.where(sw,np.stack([dd,a,e],1),np.stack([cc,dd,e],1)),np.where(sw,np.stack([dd,e,f],1),np.stack([cc,e,f],1)),np.where(sw,np.stack([a,b,e],1),np.stack([b,cc,f],1)),np.where(sw,np.stack([cc,dd,f],1),np.stack([dd,a,e],1))])
        kk=np.tile(k,6);u1=np.zeros((len(F),3,2));u1[:,:,0]=(s+np.clip(gr,.002,.998))[kk][:,None];u1[:,:,1]=F[:,:,2]-street[kk][:,None];ua=F[:,:,:2].copy();add(F,ua,u1);rep['house roofs']=len(k)
    # plant rooms on larger flat roofs: a big one and a few small ones
    up=np.flatnonzero(nn[:,2]>.9);up=up[np.argsort(cp[up],kind='stable')];us=np.searchsorted(cp[up],np.arange(n+1))
    def over(kk,c,z):                # is each corner above a piece of that building's own top roof?
        ok=np.zeros(len(kk),bool)
        for m_,k_ in enumerate(kk):
            t=T[up[us[k_]:us[k_+1]]];t=t[t[:,:,2].min(1)>z[m_]-.6][:,:,:2]
            if not len(t):continue
            a_,b_,c_=t[:,0],t[:,1],t[:,2];cr=lambda o,e,q_:(e[:,0]-o[:,0])*(q_[1]-o[:,1])-(e[:,1]-o[:,1])*(q_[0]-o[:,0]);ok[m_]=all(np.any((lambda x,y,w_:((x>=-1e-6)&(y>=-1e-6)&(w_>=-1e-6))|((x<=1e-6)&(y<=1e-6)&(w_<=1e-6)))(cr(a_,b_,e),cr(b_,c_,e),cr(c_,a_,e))) for e in c[m_])
        return ok
    k0=np.flatnonzero((h>14)&(hi[:,2]>gt[grp]-1.)&(foot>250)&(foot/np.maximum(box,1)>.5)&(~np.isin(s,[13])));B=[]
    for j in range(6):
        k=k0 if j==0 else k0[(d[k0]<2600)&(rng.random(len(k0))<.75)];r=lambda a,b:a+(b-a)*rng.random(len(k))
        if j==0:fx,fy,zz=r(.25,.5),r(.25,.55),r(3,6);px,py=r(.38,.62),r(.38,.62)
        else:fx,fy,zz=2.2/np.maximum(wx[k],8)*r(1,2.6),2.2/np.maximum(wy[k],8)*r(1,2.6),r(1,2.4);px,py=r(.15,.85),r(.15,.85)
        z=hi[k,2];good=np.zeros(len(k),bool);R0=np.zeros((len(k),4))
        for t_ in range(9 if j==0 else 1):       # does not fit on this roof: try other spots, then a smaller one
            i_=np.flatnonzero(~good)
            if not len(i_):break
            m=k[i_];sc=1-.09*t_;cx_,cy_=(px[i_],py[i_]) if t_==0 else (rng.uniform(.3,.7,len(m)),rng.uniform(.3,.7,len(m)))
            q4=np.stack([lx[m]+wx[m]*(cx_-fx[i_]*sc/2),lx[m]+wx[m]*(cx_+fx[i_]*sc/2),ly[m]+wy[m]*(cy_-fy[i_]*sc/2),ly[m]+wy[m]*(cy_+fy[i_]*sc/2)],1)
            g_=over(m,np.stack([world(m,x,y,z[i_])[:,:2] for x,y in((q4[:,0],q4[:,2]),(q4[:,1],q4[:,2]),(q4[:,1],q4[:,3]),(q4[:,0],q4[:,3]))],1),z[i_]);R0[i_[g_]]=q4[g_];good[i_[g_]]=True
        k,zz,z,(X0,X1,Y0,Y1)=k[good],zz[good],z[good],R0[good].T;p=[world(k,x,y,zz_) for zz_ in(z-.1,z+zz) for x,y in((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1))]
        if j==0:rep['big plant rooms']=len(k)
        for i in((4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)):
            F=np.stack([p[q_] for q_ in i],1);u0=F[:,:,:2].copy()
            if i[0]!=4:u0[:]=-1
            u1=np.zeros((len(F),3,2));u1[:,:,0]=(s+np.clip(gr,.002,.998))[k][:,None];u1[:,:,1]=F[:,:,2]-street[k][:,None];add(F,u0,u1)
    rep['plant rooms']=len(k0)
    P=np.concatenate(P).astype(np.float32);np.savez(WK+out+'.npz',p=P,u0=np.concatenate(U0).astype(np.float32),u1=np.concatenate(U1).astype(np.float32))
    if not low:pickle.dump(dict(name=nm,s=s,lo=lo,hi=hi,foot=foot,grp=grp,gt=gt,gb=gb,street=street,dirn=dirn,l=l),open(WK+'main.pkl','wb'))
    print(out,len(P),rep)
if __name__=='__main__':
    height_grid()
    a=sys.argv[1]
    if a=='main':build('City_Buildings_v4','new_City',False)
    elif a=='low':build('City_LowRise_%s_v1'%sys.argv[2],'new_Low_'+sys.argv[2],True)
