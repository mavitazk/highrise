"""Door leaves and stops from the owner's photos of 2026-12-24 (IMG_8879 to 8890). Reads plan.json (openings.py). All models of one run in one Blender: blender -b --factory-startup -P door_models.py
Origin of every model: the outer hinge corner on the floor. X runs along the closed leaf to the latch; the door opens to +Y ('R') or -Y ('L'). centimetres."""
import os,sys,json
_h=os.path.dirname(os.path.abspath(__file__)).replace('\\','/');_f=__file__;__file__=_h+'/../U02/g_rooms.py';exec(open(__file__,encoding='utf-8').read().split("\nif __name__=='__main__'")[0]);__file__=_f;OUT=_h+'/fbx';os.makedirs(OUT,exist_ok=True)
PL=json.load(open(os.environ.get('DOORPLAN') or _h+'/plan.json'));T=4.2;GAP=.3;HZ=(24.,155.,206.);LEV=104.;HM='S_U02_SteelDark';BK='S_U02_BlackPlastic'   # hinge heights read from IMG_8881
def stadium(w,h,n=10):                                      # outline (a,z) with round ends
    r=w/2;return [(r*cos(t),h/2-r+r*sin(t)) for t in[pi*k/n for k in range(n+1)]]+[(r*cos(t),-h/2+r+r*sin(t)) for t in[pi+pi*k/n for k in range(n+1)]]
def slab(s,P,place,m,smooth=False):                         # closed outline extruded; place(a,z,side 0|1) -> x,y,z in cm
    n=len(P);v=[place(a,z,q) for q in(0,1) for a,z in P];s.raw([(x*K,-y*K,z*K) for x,y,z in v],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,smooth)
def screw(s,x,y,z,ax,g):                                    # small recessed-looking head: bright ring, dark middle
    e=(g,0) if ax=='x' else (0,g)
    for a,q,m in((.42,.03,ST),(.2,.05,BK)):s.r([(x,y,z,a),(x+e[0]*q,y+e[1]*q,z,a)],m,14)
def arm(s,p0,p1,z0,z1,r=.62):                               # flat link with a round knuckle at p1
    dx,dy=p1[0]-p0[0],p1[1]-p0[1];l=math.hypot(dx,dy);dx/=l;dy/=l;P=[(p0[0]-dy*r,p0[1]+dx*r),(p0[0]+dy*r,p0[1]-dx*r)]+[(p1[0]+r*1.15*(dy*cos(t)+dx*sin(t)),p1[1]+r*1.15*(-dx*cos(t)+dy*sin(t))) for t in[pi*k/12 for k in range(13)]]
    s.poly(P,z0,z1,HM,.06)
def leaf(n,q):
    s=R('SM_B_Leaf2_'+n);w,top,h,e=q['w'],q['top'],q['h'],q['entry'];Y=lambda y:-h*y                    # y: depth from the face on the opening side
    b_=lambda x0,x1,y0,y1,z0,z1,m,bv=.1:s.b(x0,x1,Y(y0),Y(y1),z0,z1,m,bv)
    b_(0,w,0,T,1,top,'S_U02_EntryDoor' if e else 'S_U02_Door',.12);x=w-4.
    for f,g in((0,-1),(T,1))[:1 if q.get('closet') else 2]:                               # both faces: square rose, flat lever, square key plate right under it
        A=lambda x0,x1,o0,o1,z0,z1,m=ST,bv=.12:b_(x0,x1,f+g*o0,f+g*o1,z0,z1,m,bv)
        A(x-2.6,x+2.6,-.02,.8,LEV-2.6,LEV+2.6);A(x-1,x+1,.6,5.2,LEV-1,LEV+1,bv=.3);A(x-12.6,x+1,3.9,5.2,LEV-1,LEV+1,bv=.4)
        if q.get('closet'):continue                         # closets: a lever on the room side only, no key plate, no lock
        A(x-2.6,x+2.6,-.02,.7,LEV-9.2,LEV-4.);s.r([(x,Y(f+g*.6),LEV-6.6,.75),(x,Y(f+g*.85),LEV-6.6,.75)],HM,20)
        if e:
            i=(12,w-12,14,top-14)
            for a in((i[0],i[1],i[2],i[2]+.7),(i[0],i[1],i[3]-.7,i[3]),(i[0],i[0]+.7,i[2],i[3]),(i[1]-.7,i[1],i[2],i[3])):b_(a[0],a[1],f-.12,f+.12,a[2],a[3],'S_U02_LedgeEdge',0)
            s.r([(w/2,Y(f-g*.1),152,.9),(w/2,Y(f+g*.4),152,.9)],ST,16)
    for z in HZ:                                            # leaf half of the hidden hinge; the link disappears into the jamb when the door shuts
        slab(s,stadium(2.5,10),lambda a,c,k:(.05-.13*k,Y(T/2+a),z+c),HM);[screw(s,-.08,Y(T/2),z+c,'x',-1) for c in(-3.9,3.9)]
        s.b(-.12,-.02,Y(T/2-.8),Y(T/2+.8),z-2.4,z+2.4,BK,0);arm(s,(.1,Y(1.75)),(-1.6,Y(1.75)),z+.05,z+1.35)
    if q.get('closet'):s.finish();return
    z=LEV-6;slab(s,stadium(2.2,19),lambda a,c,k:(w-.05+.1*k,Y(T/2+a),z+c),ST);[screw(s,w+.05,Y(T/2),z+c,'x',1) for c in(-8,8)];s.b(w,w+.09,Y(T/2-.7),Y(T/2+.7),z+4.5,z+7.5,BK,0);s.b(w,w+.09,Y(T/2-.7),Y(T/2+.7),z-5,z-1.5,BK,0)
    s.finish()
def stop(n,q):
    s=R('SM_B_DoorStop_'+n);w,top,h,e,D,pair=(q[k] for k in('w','top','h','entry','depth','pair'));Y=lambda y:-h*y;m='S_U02_EntryFrame' if e else 'S_U02_Trim';x0,x1,zt=-GAP,w+(GAP/2 if pair else GAP),top+GAP;P_=1.2;g0,g1=T+.2,T+1.;far=D-(.3 if e else 1.1)
    b_=lambda a,c,y0,y1,z0,z1,m,bv=.12:s.b(a,c,Y(y0),Y(y1),z0,z1,m,bv)
    for a,c in[(x0-.1,x0+P_)]+([] if pair else [(x1-P_,x1+.1)]):b_(a,c,g1,far,0,zt+.1,m)
    b_(x0+P_-.02,x1-(0 if pair else P_-.02),g1,far,zt-P_,zt+.1,m)
    k=.95                                                   # black seal in the corner of the rebate
    for a,c in[(x0-.05,x0+k)]+([] if pair else [(x1-k,x1+.05)]):b_(a,c,g0,g1+.05,0,zt,BK,.2)
    b_(x0+k-.1,x1-(0 if pair else k-.1),g0,g1+.05,zt-k,zt+.05,BK,.2)
    for z in HZ:                                            # frame half of the hinge
        slab(s,stadium(2.5,10),lambda a,c,j:(x0-.05+.13*j,Y(T/2+a),z+c),HM);[screw(s,x0+.08,Y(T/2),z+c,'x',1) for c in(-3.9,3.9)]
        s.b(x0+.02,x0+.12,Y(T/2-.8),Y(T/2+.8),z-2.4,z+2.4,BK,0);arm(s,(x0-.1,Y(1.6)),(1.75,Y(1.6)),z-1.35,z-.05)
    if not pair:
        z=LEV-6;slab(s,stadium(2.2,16),lambda a,c,j:(x1+.05-.13*j,Y(T/2+a),z+c),ST);[screw(s,x1-.08,Y(T/2),z+c,'x',-1) for c in(-6.6,6.6)];s.b(x1-.12,x1-.02,Y(T/2-.6),Y(T/2+.6),z-3,z+3,BK,0)
    s.finish()
for n,q in PL['leaves'].items():leaf(n,q)
for n,q in PL['frames'].items():stop(n,q)
print('BUILT all',len(PL['leaves']),len(PL['frames']))
