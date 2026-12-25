"""L: owner fixes to v8 - cabinets over the fridge, white trim and door frames, toilets, pampas, felt basket, stool lamp.
blender -b --factory-startup -P l_models.py -- NAME ...   New mesh names, so Main_U02_v8 keeps its own models."""
import os,sys
D=os.path.dirname(os.path.abspath(__file__));_w=sys.argv;exec(open(D+'/k_models.py',encoding='utf-8').read().split('\nALLK=dict(')[0])
TR,PU='S_U02_Trim','S_U02_Putty'
srcof=lambda f,a,e:open(D+'/'+f,encoding='utf-8').read().split(a)[1].split(e)[0]
def swap(t,*P):
    for a,c in P:assert a in t,a;t=t.replace(a,c)
    return t
# ------------------------------------------------------------------ kitchen: every tall door in one plane (8647)
def kitcab4():
    g=dict(globals());old=kleft
    def kl(q):return swap(old(q),('F3=-529.8','F3=-531.9'),("'S_U02_Wall'","'S_U02_Putty'"))
    g['kleft']=kl;t=swap(srcof('k_models.py','def kitcab3():','def kleft('),("'SM_B_KitCab3'","'SM_B_KitCab4'"),("run('def kk():'+t,'kk')","exec('def kk():'+t,g_);g_['kk']()"));g['g_']=g;exec('def k4():'+t,g);g['k4']()
# ------------------------------------------------------------------ trim: one continuous, mitred baseboard per run; door casings; grilles
BH,BT=10.2,1.3;CW,CT=7.5,1.8
def strip(s,P,m=TR,h=BH,t=BT):                             # P: points on the wall face, room on the left hand while walking along P
    n=len(P);d=[((c[0]-a[0]),(c[1]-a[1])) for a,c in zip(P,P[1:])];d=[(x/math.hypot(x,y),y/math.hypot(x,y)) for x,y in d];N=[(y,-x) for x,y in d];Q=[]
    for i,(x,y) in enumerate(P):
        a,c=N[max(0,i-1)],N[min(n-2,i)];k=1+a[0]*c[0]+a[1]*c[1];Q.append((x+t*(a[0]+c[0])/k,y+t*(a[1]+c[1])/k) if k>.01 else (x+t*a[0],y+t*a[1]))
    e=.25;R=[]
    for (px,py),(qx,qy) in zip(P,Q):
        ux,uy=(qx-px),(qy-py);f=1-e/t;R.append([(px*K,-py*K,0),(qx*K,-qy*K,0),(qx*K,-qy*K,(h-e)*K),((px+ux*f)*K,-(py+uy*f)*K,h*K),(px*K,-py*K,h*K)])
    s.rings(R,m,(True,True),smooth=False)
RUNS=[[(20.32,-536),(20.32,-21.8),(373.75,-21.8),(373.75,-73.98),(435.4,-73.98),(435.4,-21.8),(789.6,-21.8),(789.6,-395.5),(1085.4,-395.5)],
 [(478.9,-595.1),(514.3,-595.1)],[(620.7,-595.1),(635,-595.1),(635,-500.7),(913.4,-500.7)],[(1019.9,-500.7),(1030.5,-500.7),(1030.5,-1026.9),(1035.4,-1026.9)],
 [(1138.1,-1026.9),(1193.8,-1026.9),(1193.8,-732.1)],[(1193.8,-534.3),(1193.8,-397)],
 [(1085.4,-381),(1081.3,-381),(1081.3,-293.9),(1072.1,-293.9)],[(874.2,-293.9),(804.1,-293.9),(804.1,-21.8),(1157.5,-21.8),(1157.5,-74),(1193.8,-74),(1193.8,-379.5)],
 [(514.3,-613.2),(20.32,-613.2),(20.32,-966.7),(431.8,-966.7),(431.8,-897),(446.3,-897),(446.3,-966.6),(700.3,-966.6),(700.3,-904.5)],
 [(700.3,-798),(700.3,-740.2),(446.3,-740.2),(446.3,-805.5),(431.8,-805.5),(431.8,-714.8),(635,-714.8),(635,-613.2),(620.7,-613.2)]]
RUNS=[P[::-1] if i in(1,2,3,4,5,8,9) else P for i,P in enumerate(RUNS)]      # room always on the same hand
def door(s,ax,a,c,w0,w1,top,m=TR,sides=(1,1,1,1),cw=CW):   # opening a..c along the wall, wall faces w0<w1; sides: casing left/right on face w0, then w1
    def B(u0,u1,o0,o1,z0,z1):s.b(*((u0,u1,o0,o1) if ax=='x' else (o0,o1,u0,u1)),z0,z1,m,.18)
    j=2.                                                    # proud of the shared DoorFrames_Upper piece on every visible side (its lining is 1.5, its casing 5.5 x 1.5)
    B(a,a+j,w0,w1,0,top);B(c-j,c,w0,w1,0,top);B(a+j,c-j,w0,w1,top-j,top)
    for f,(l,r) in((-1,sides[:2]),(1,sides[2:])):
        o0,o1=(w0-CT,w0+.02) if f<0 else (w1-.02,w1+CT)
        if l:B(a-cw,a+j,o0,o1,0,top-j)
        if r:B(c-j,c+cw,o0,o1,0,top-j)
        B(a-cw*l,c+cw*r,o0,o1,top-j,top+cw)
def vents(s):
    DKG='S_U02_LedgeEdge'
    def vent(ax,p,sd,a,c,z0,z1):
        f=lambda o0,o1,e,g,h,i,m,bv=.05:s.b(*((p+sd*o0,p+sd*o1,e,g) if ax=='x' else (e,g,p+sd*o0,p+sd*o1)),h,i,m,bv)
        f(-.1,.35,a+2,c-2,z0+2,z1-2,DKG,0)
        for q in((a,a+2.6,z0,z1),(c-2.6,c,z0,z1),(a+2.5,c-2.5,z0,z0+2.6),(a+2.5,c-2.5,z1-2.6,z1)):f(-.1,1.1,*q,TR,.12)
        n=max(3,int((z1-z0-6)/3.2));h=(z1-z0-5.6)/n
        for k in range(n):f(.35,1.,a+2.5,c-2.5,z0+2.8+k*h+.6,z0+2.8+k*h+h*.55+.6,TR,.05)
    vent('y',-293.9,1,940,990,246,266);vent('x',431.8,-1,-876,-842,249,267);vent('y',-560.5,1,140,204,273,295);vent('x',789.55,-1,-208,-144,273,295)
    s.b(1045,1075,-477,-434,256.5,257.02,DKG,0)              # hall ceiling grille
    for q in((1043,1046,-479,-432),(1074,1077,-479,-432),(1045.9,1074.1,-479,-476),(1045.9,1074.1,-435,-432)):s.b(*q,255.9,257.05,TR,.1)
    for k in range(9):s.b(1047.6+k*3.05,1048.9+k*3.05,-476.1,-434.9,256.1,256.7,TR,.05)
def trim():
    s=C_('SM_B_Trim')
    for P in RUNS:strip(s,P)
    door(s,'x',521.79,613.23,-613.23,-595.09,233.68);door(s,'x',1092.9,1184.4,-395.5,-381.,233.68)
    door(s,'x',920.9,1012.4,-515.3,-500.7,233.68,sides=(1,0,1,1));door(s,'y',-897.,-805.5,700.3,714.8,233.68)
    s.finish()
    s=C_('SM_B_EntryFrame');m='S_U02_EntryFrame';t=243.8     # the entry door's own frame is dark, like the door (8670)
    for q in((1035.4,1043.4,0,t-2),(1130.1,1138.1,0,t-2),(1035.4,1138.1,t-2,t+6)):s.b(q[0],q[1],-1026.9,-1025.1,q[2],q[3],m,.15)
    for q in((1041.4,1043.4,0,t),(1130.1,1132.1,0,t),(1043.3,1130.2,t-2,t)):s.b(q[0],q[1],-1052.3,-1026.5,q[2],q[3],m,.05)
    s.finish();s=C_('SM_B_Vents');vents(s);s.finish()
def bathfloors():                                           # tile bases run up to the new door frames
    s=C_('SM_B_Bath2_Floor2');s.b(741.4,1012.4,-664,-515.3,0,.55,TF,0);s.b(921,1012.3,-515.4,-504.5,0,1.1,'S_U02_Quartz',.25);skirt(s,[(742,881,-664,-662.8),(742,913.4,-516.5,-515.3),(1011.2,1012.4,-611,-516)]);s.finish()
    s=C_('SM_B_Bath1_Floor2');s.b(714.9,1012.3,-966.6,-806.4,0,.55,TF,0);s.b(714.9,853,-806.5,-700.4,0,.55,TF,0);s.b(703.5,714.9,-896.8,-805.7,0,1.1,'S_U02_Quartz',.25)
    skirt(s,[(920,1012.3,-966.6,-965.4),(1011.1,1012.3,-965.4,-808),(714.9,852.6,-701.5,-700.3),(714.9,716.1,-798,-701.6),(714.9,716.1,-913,-904.5),(851.5,852.7,-809,-701.6)]);s.finish()
def fittings3():                                            # no switch on the short wall behind the bedroom door; the pair sits next to the frame with an outlet below (8744)
    t=swap(srcof('j_models.py','def fittings2():','\ndef ceilbits('),("exec('def fx():'+src,g)","exec('def fx():'+fitl(src),g)"));g=dict(globals())
    g['fitl']=lambda q:swap(q,('SM_B_Fittings2','SM_B_Fittings3'),("('x',635,-1,-664,112,1),",""),("('y',-613.2,-1,498,112,2)","('y',-613.2,-1,504.5,112,2),('y',-613.2,-1,504.5,38,0)"),("c,D=7.5,'S_U02_Door'","c,D=7.5,'S_U02_Trim'"),("'S_U02_Wall'","'S_U02_Putty'"));exec('def ft():'+t,g);g['ft']()
# ------------------------------------------------------------------ toilet (8671, 8672, 8673, 8698): tapered tank, flat closed lid, skirted foot. cm from the wall
def egg(a,yc,yf,ab,yb,rc,n=26,e=2.12):                     # half width a at yc, round front to yf, back edge ab wide at yb; right half, then mirrored
    H=[(a*max(0,math.sin(t))**(2/e),yc+(yf-yc)*max(0,cos(t))**(2/e)) for t in[pi/2*k/n for k in range(n+1)]];y1=yb+rc
    for k in range(1,15):t=k/14;w=t*t*(3-2*t);H.append((a+(ab-a)*w,yc+(y1-yc)*t))
    H+=[(ab-rc+rc*cos(t),y1-rc*math.sin(t)) for t in[pi/2*k/7 for k in range(1,8)]]+[((ab-rc)*(1-k/4),yb) for k in range(1,5)]
    return H+[(-x,y) for x,y in H[1:-1]][::-1]
def toilet2(nm,cx,yw):
    s=C_(nm);m='S_U02_Ceramic';Y=lambda L:[(( cx+x)*K,-(yw+y)*K,z*K) for x,y,z in L];E=lambda z,*q:Y([(x,y,z) for x,y in egg(*q)])
    B=[(0,12.2,41,58.2,11.2,4),(.5,12.5,41,58.6,11.4,3.8),(1.4,12.4,41,58.4,11.3,3.8),(6,11.7,41,57.4,10.9,3.6),(12,11.5,41.5,57.2,10.8,3.3),(18,12.1,42,58.6,11,3),(23,13.3,43,61.2,11.6,2.7),(28,15.2,44,65,12.7,2.3),(32,16.9,44.6,68.3,13.9,2),(34.5,17.7,45,70,14.8,1.8),(36.5,18.1,45,70.7,15.4,1.6),(39.4,18.2,45,70.9,15.8,1.5),(40.1,18.,45,70.6,15.7,1.6),(40.5,17.5,45,70,15.3,2)]
    s.rings([E(z,a,yc,yf,ab,yb,2.4) for z,a,yc,yf,ab,yb in B],m)
    def plate_(z0,z1,d,r0,r1,crown=0):                      # seat and lid: a crisp slab with softly rounded edges
        q=lambda d,z:E(z,18.55-d,45.6,71.6-d,14.6-d,24.4+d,2.6);L=[q(d+r0,z0)]+[q(d+r0*(1-math.sin(t)),z0+r0*(1-cos(t))) for t in(pi/6,pi/3,pi/2)]+[q(d+r1*(1-cos(t)),z1-r1*(1-math.sin(t))) for t in(0,pi/8,pi/4,3*pi/8,pi/2)]
        L+=[q(d+r1+k,z1+crown*(1-(1-k/14)**2)) for k in(1.2,3,6,9.5)];s.rings(L,m)
    plate_(40.75,42.75,.35,.25,.35);plate_(43.0,45.3,0,.3,.75,.22)
    s.b(cx-11.2,cx+11.2,yw+22.2,yw+25.2,40.4,43.6,m,.7)      # hinge block under the back of the lid
    def tank(w,yf,bow,rb,rf,z,yb=1.):                      # flat back, softly bowed front, rounded front corners
        P=[(x*0+px,py) for x,(px,py) in enumerate(rrect(-w,w,yb,yf,rf,8))];o=[]
        for a,c in zip(P,P[1:]+P[:1]):
            k=14 if abs(a[0]-c[0])>w else 1
            for i in range(k):x,y=a[0]+(c[0]-a[0])*i/k,a[1]+(c[1]-a[1])*i/k;g=(y-yb)/(yf-yb);o.append((x,y-bow*(x/w)**2*g*g,z))
        return Y(o)
    s.rings([tank(15.4,19.,1.6,1,2.6,39.6),tank(16.1,19.6,1.7,1,2.8,40.8),tank(16.5,19.7,1.8,1,2.8,43),tank(17.5,20.1,2.1,1,2.8,56),tank(18.7,20.6,2.4,1,2.8,73.2),tank(18.3,20.2,2.4,1,2.6,73.7)],m)
    T=lambda d,z:tank(19.7-d,21.7-d,2.6,1,max(.7,3.-d*.5),z,.6+d*.4);s.rings([T(.35,73.9),T(.08,74.05),T(0,74.4),T(0,77.1)]+[T(.95*(1-cos(t)),77.1+.95*math.sin(t)) for t in(pi/8,pi/4,3*pi/8,pi/2)]+[T(4,78.12),T(9,78.18)],m)
    N='S_U02_Nickel';s.l([(2.75,-.2),(2.75,.12),(2.6,.28),(2.35,.3),(2.3,.16),(.01,.16)],N,cx,yw+10.5,78.18,48)       # two-part flush button, split by an S line
    s.l([(2.2,.1),(2.18,.34),(2.05,.42),(.01,.46)],N,cx,yw+10.5,78.18,48);s.r([(cx+2.1*(u*2-1),yw+10.5+.75*math.sin(2*pi*u),78.66,.055) for u in[k/20 for k in range(21)]],'S_U02_LedgeEdge',6)
    x=cx-20.5;s.cy((x,yw+.1,20),(0,1,0),[(2.6,0),(2.5,.35),(1.1,.5),(1.0,4.2),(.01,4.2)],N,28);s.cy((x,yw+3.2,19),(0,0,1),[(1.0,0),(1.0,3.4),(.6,3.6),(.6,5)],N,20);s.cy((x,yw+4.1,20),(0,1,0),[(.6,0),(.6,1),(1.5,1.1),(1.5,1.9),(.01,2)],N,20)
    s.r([(x,yw+3.2,23.5,.5),(x-.4,yw+3.4,29,.5),(x+2.4,yw+5,35,.5),(x+6.5,yw+7,39.8,.5)],'M_B_CoverGrey',10);s.finish()
def toilets():toilet2('SM_B_Bath2_Toilet3',841,-664);toilet2('SM_B_Bath1_Toilet3',969,-966.7)
# ------------------------------------------------------------------ dried pampas grass (8694, 8757): airy plumes made of fine drooping strands
def pampas(s,at,V,part):                                    # part 0: stems and a soft inner body (casts the shadow); part 1: the loose strands
    """at: (dx,dy,dz) in room cm from the vase foot -> mesh inches. V: vase profile height."""
    rng=random.Random(12);U=lambda v:Vector(at(*v))-Vector(at(0,0,0));gold=2.39996
    for si,(tx,ty,h,fat,mm) in enumerate(((2.6,10.5,57,1.,0),(1.2,5.2,53,.95,1),(3.8,1.2,46,.8,0),(2.2,-6.8,47,.72,1),(3.4,-3.4,38,.66,0))):
        o=Vector((rng.uniform(-.8,.8),ty*.12,V-9));e=Vector((tx,ty,V+h));mid=o.lerp(e,.5)+Vector((0,-ty*.16,0));st=lambda t:o*(1-t)**2+mid*2*t*(1-t)+e*t*t
        if not part:
            s.rod([(*at(*st(k/16)),(.17*(1-.8*k/16))*K) for k in range(17)],'M_B_PampasStem',7);R=[]
            for j in range(41):
                q=j/40;p=st(.2+.77*q);w=(.12+1.25*math.sin(pi*min(1,.10+q*.80))**.9)*(1-q**6)*fat;R.append([tuple(at(*(p+Vector((cos(a_)*.8,math.sin(a_),0))*max(.05,w*(1+.55*_n.noise(Vector((cos(a_)*1.6+si*3,math.sin(a_)*1.6,q*13)))))))) for a_ in[2*pi*i_/18 for i_ in range(18)]])
            s.rings(R,'M_B_Pampas3');continue
        v=[];f=[];hv=[[],[]];hf=[[],[]]
        def hair(p,d,L,r,b_):
            d=d.normalized();a=d.cross(Vector((.31,.17,.93))).normalized();c=d.cross(a);o_=len(hv[b_])
            for k in range(3):q=2*pi*k/3;hv[b_].append(at(*(p+(a*cos(q)+c*math.sin(q))*r)))
            hv[b_].append(at(*(p+d*L)));hf[b_]+=[(o_,o_+1,o_+3),(o_+1,o_+2,o_+3),(o_+2,o_,o_+3)]
        nb=150
        for i in range(nb):
            t=.17+.83*(i/(nb-1))**.93;p0=st(t);ax=(st(min(1,t+.02))-st(t-.02)).normalized();a=i*gold+rng.uniform(-.4,.4);s1=ax.cross(Vector((1,0,0))).normalized();s2=ax.cross(s1);rad=s1*cos(a)+s2*math.sin(a)
            q=(t-.17)/.83;L=(4.5+9.5*math.sin(pi*min(1,.18+q*.62)))*(1-q**5*.72)*fat*rng.uniform(.75,1.2);op=math.radians(rng.uniform(15,33));d0=ax*cos(op)+rad*math.sin(op);dr=rng.uniform(.02,.16)
            B=lambda u:p0+d0*L*u+rad*L*.14*u*u-Vector((0,0,1))*L*dr*u*u
            for k in range(5):hair(B(k/5),B(k/5+.26)-B(k/5),L*.27,.05,1)
            for k in range(int(L*7)):
                u=rng.uniform(.05,1)**.85;p=B(u);tg=(B(u+.03)-p).normalized();w=Vector((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1)));w=(w-tg*w.dot(tg)).normalized();hair(p,tg*.86+w*rng.uniform(.25,.8)-Vector((0,0,.12)),rng.uniform(1.1,2.9)*(1.1-.45*u),.05,(k+mm)%4==0)
        for k in range(2600):                              # short down close to the stem, so the inner body never shows
            q=rng.random();p0=st(.19+.80*q);ax=(st(min(1,.2+.8*q))-st(.17+.8*q)).normalized();a=rng.uniform(0,2*pi);s1=ax.cross(Vector((1,0,0))).normalized();rad=s1*cos(a)+ax.cross(s1)*math.sin(a)
            w=(.12+1.25*math.sin(pi*min(1,.10+q*.80))**.9)*(1-q**6)*fat;hair(p0+rad*w*rng.uniform(.5,1.5),ax*.8+rad*rng.uniform(.2,.9)+Vector((rng.gauss(0,.25),rng.gauss(0,.25),0)),rng.uniform(1.4,3.2)*(1-.5*q**4),.06,k%3==0)
        for b_ in(0,1):
            H=[Vector(z) for z in hv[b_]];x0=at(-7.1,0,0)[0]             # nothing may pass into the panel behind (room x = 2.6)
            H=[Vector((x0+abs(z.x-x0)*.35,z.y,z.z)) if z.x<x0 else z for z in H];s.raw([tuple(z) for z in H],hf[b_],('M_B_Pampas2','M_B_Pampas3')[b_],False)
def decor3():
    for part in(0,1):decorpart(part)
def decorpart(part):
    src=open(D+'/b_build.py',encoding='utf-8').read().split('def decor():')[1].split('def paramount():')[0];src=src[:src.index('    q=W(222,-352')].replace("'SM_B_Decor'","'SM_B_Decor3'");a=src.index('    p=W(10,-268,z)');e=src.index('    for y,k in((-446');assert 'Pampas' in src[a:e]
    new="""    p=W(9.7,-268,z);vase(s,p,1,0,'Porcelain',[(1.45,0),(1.75,.1),(2.1,1.0),(2.45,2.6),(2.62,4.4),(2.6,6.0),(2.38,7.9),(2.0,9.6),(1.68,10.8),(1.6,11.05),(1.5,11.1),(1.42,11.0),(1.5,10.4),(1.75,9)])
    s.__class__=C_;pampas(s,lambda dx,dy,dz:W(9.7+dx,-268+dy,z+dz),28.,0)
"""
    if part:src=src.replace("SM_B_Decor3","SM_B_Pampas");new="    s.__class__=C_;pampas(s,lambda dx,dy,dz:W(9.7+dx,-268+dy,z+dz),28.,1)\n";e=len(src)
    g=dict(globals());exec('def dd():'+src[:a]+new+src[e:]+'    s.finish()\n',g);g['dd']()
# ------------------------------------------------------------------ Muuto Restore basket, 20.5 in across and 9 in high, Grey Melange felt; three square pillows standing in it (8651, 8654)
RH=22.9;RO=lambda z:19.6+6.4*(max(0,z)/RH)**.82
def basket():
    s=C_('SM_B_Restore');th=.75;fe,ed='M_B_FeltMelange','M_B_FeltEdge';rr=6.4
    def rim(a):                                             # two halves with round shoulders that meet in a notch, front and back
        d=min(abs((a-q+pi)%(2*pi)-pi) for q in(pi/2,3*pi/2))*26;return RH-(rr-math.sqrt(max(0,rr*rr-(rr-d)**2)) if d<rr else 0)
    A=[]
    for q in(pi/2,3*pi/2):
        A+=[q+x for x in(0,.003,.012,.027,.05,.08,.12,.17,.22,.25)]+[q+.25+(pi-.5)*k/44 for k in range(1,45)]+[q+pi-x for x in(.22,.17,.12,.08,.05,.027,.012,.003)]
    A=sorted(set(round(a%(2*pi),6) for a in A));n=len(A);NZ=26
    def loop_(off):
        R=[]
        for j in range(NZ+1):
            r=[]
            for a in A:
                H=rim(a);q=j/NZ;z=.02+off*th+(H-.02-off*th)*q if off else H*q;zz=z;fr=RO(z)-off*th;fil=2.4-off*th*.6;zb=off*th
                if z-zb<fil:fr-=fil-math.sqrt(max(0,fil*fil-(fil-(z-zb))**2))
                r.append((fr*cos(a),fr*math.sin(a),zz))
            R.append(r)
        return R
    O,I_=loop_(0),loop_(1);cen=lambda R,z:[[(x*k,y*k,z) for x,y,_ in R[0]] for k in(.02,.5)];L=cen(O,0.)+O+I_[::-1]+cen(I_,th+.02)[::-1]
    for r in(O[-1],):pass
    o=s.rings([[(x*K,-y*K,z*K) for x,y,z in r] for r in L],fe,(True,True));k0=2+NZ                       # the cut edge is paler
    o.data.materials.append(M(ed));[setattr(p,'material_index',1) for p in o.data.polygons[k0*n:(k0+1)*n]];b.context.view_layer.update()
    for sg in(1,-1):                                        # hand holes, 9 x 3 cm, cut right through
        P=[(sy*3.0+1.45*cos(t),1.45*math.sin(t)) for sy,t0 in((1,-pi/2),(-1,pi/2)) for t in[t0+pi*k/14 for k in range(15)]];m=len(P);v=[(x*IN*K,-y*IN*K,(z+17.0)*IN*K) for x in(sg*17.,sg*30.) for y,z in P]
        f=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)];c=mesh_ob('hand',v,f);bm=bmesh.new();bm.from_mesh(c.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(c.data);bm.free();c.data.materials.append(M(ed))
        d=o.modifiers.new('h','BOOLEAN');d.object=c;d.operation='DIFFERENCE';d.solver='EXACT';d.material_mode='TRANSFER'
    dg=b.context.evaluated_depsgraph_get();me=b.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;print('B basket faces',len(me.polygons),[m_.name for m_ in me.materials])
    for c in[q for q in b.data.objects if q.name.startswith('hand')]:b.data.objects.remove(c)
    e2=b.data.objects.new('edge',me.copy());C.objects.link(e2)
    for q,keep_ in((o,0),(e2,1)):                          # one object per material
        bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=keep_],context='FACES');bm.to_mesh(q.data);bm.free();q.data.materials.clear();q.data.materials.append(M((fe,ed)[keep_]))
        for w_ in q.data.polygons:w_.material_index=0
    s.o.append(e2)
    Rin=lambda z:RO(z)-th-.5+max(0,z-RH)*1.3
    def pil(w,y,z0,lean,yaw,t,mat,seed,dash=None):         # standing on its lower edge; corners fold in where the basket narrows
        N=48;v0,f,ix=cushion_net(w*.01,w*.01,N);v=plump(ix,N,w*.01,w*.01,t*.01,seed=seed,pull=.05);M_=Matrix.Translation((0,-y,z0+w/2))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(lean),4,'X');o_=[]
        for q in v:
            q=M_@(q*100);c=max(6,math.sqrt(max(36,Rin(q.z)**2-min(abs(q.y),Rin(q.z)-6)**2)));x=q.x/(1+(abs(q.x)/c)**7)**(1/7);sq_=abs(q.x-x)
            g=.35*_n.noise(Vector((q.x*.16,q.y*.2,q.z*.14+seed)))+min(1,sq_/4)*.55*math.sin(q.z*.9+q.y*.4+seed);r=Vector((x,q.y+math.copysign(1,(q-M_.translation).dot(M_.to_3x3()@Vector((0,1,0))))*g,q.z+sq_*.10));o_.append(r)
        s.cl([Vector((q.x,q.y,q.z))*.01 for q in o_],f,mat,[('SUBSURF',dict(levels=1,render_levels=1))]);V=[Vector((q.x,q.y,q.z))*K for q in o_]
        if dash:                                            # running stitch in rows, as on the sofa pillow
            hv=[];hf=[]
            def at(sg,x,y):
                i,j=min(N-1,int(x)),min(N-1,int(y));a,c=x-i,y-j;q=lambda i,j:V[ix[(0 if i in(0,N) or j in(0,N) else sg,i,j)]];return (q(i,j)*(1-a)+q(i+1,j)*a)*(1-c)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*c
            for sg in(-1,1):
                for i in range(15):
                    for j in range(9,30):
                        x,yy=N*(.05+.9*i/14),N*(.03+.94*(j+.5)/30);h=N*.0085;p0,p1,px=at(sg,x,yy-h),at(sg,x,yy+h),at(sg,x+.5,yy);u=(p1-p0).normalized();e=px-(p0+p1)/2;e=(e-u*e.dot(u)).normalized();nn=e.cross(u)*(-sg)*-1
                        M4=Matrix((e,u,nn)).transposed().to_4x4();M4.translation=(p0+p1)/2;L_=(p1-p0).length/2;s.box(-.075,-L_,-.045,.075,L_,.05,dash,0,M4)
    pil(45,-10.6,6.5,-5,3,14.5,'M_B_PillowDark',3);pil(45,1.4,3.6,-2,-4,13.5,'M_B_PillowInk',8,'M_B_CoverWhite');pil(43,12.2,7.5,5,5,12.5,'M_B_Boucle',5);s.finish()
# ------------------------------------------------------------------ stool lamp: the perforated shades become their own part, which glows softly and casts no dotted shadow
def bedstool3():
    t='def bs():'+srcof('j_models.py','def bedstool2():','def orb2():');i=t.index('    s=C_(')if '    s=C_(' in t else 0;t=swap(t,('SM_B_BedStool2','SM_B_BedStool3'))
    a=t.index("s.l([(.01,60.6)");e=t.index("    perf(s,0,y-4.7");bulb=t[a:e];sh=t[e:].replace(';s.finish()','').split('\n')[0]
    run(t[:a].rstrip().rstrip(';')+';s.finish()\n','bs')
    u="def sh():\n    s=C_('SM_B_StoolShade');m='M_B_ShadeGlow';y=-6.5;"+bulb.strip().replace("'L_CanLens'","'M_B_HueGlow'")+'\n'+sh+';s.finish()\n';run(u,'sh')
ALLL=dict(kitcab4=kitcab4,trim=trim,bathfloors=bathfloors,fittings3=fittings3,toilets=toilets,decor3=decor3,basket=basket,bedstool3=bedstool3)
if __name__=='__main__':
    for k in(_w[_w.index('--')+1:] if '--' in _w else ALLL):ALLL[k]()
