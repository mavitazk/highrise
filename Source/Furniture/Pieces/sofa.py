"""BluDot-style Paramount sectional (102 x 62 x 32 in) from the maker's drawing and the owner's photos 8632, 8636, 8637, 8639, 8640, 8748.
blender -b --factory-startup -P sofa.py -> fbx/SM_B_Paramount2.fbx ; and fbx/SM_B_Textiles_v5.fbx = the approved pillows, with the throw raised to the real back height (26 in, was 22).
Measured in photo 8640 (camera solved, a few pixels off): left arm 28 in deep, tufts every 7.2 to 9 in, cushion 13.2 to 17.6 in high."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import *;from cushion import *;from padded import old_part
D_=os.path.dirname(os.path.abspath(__file__));LB,BL='M_B_LibbyWeave','M_B_Steel'
bpy.ops.wm.read_factory_settings(use_empty=True);s=Mesh('SM_B_Paramount2')
def tufted(TX,TY,seed,P=1.35):                                # full squares between stitched lines, pulled down at every crossing
    TX,TY=np.array(TX),np.array(TY);r_=np.random.default_rng(seed);amp=r_.uniform(.86,1.12,(len(TY)+1,len(TX)+1));ph=r_.uniform(0,6.28,(len(TY),len(TX)));w1,w2=bumps(seed+20,5,1.1,3.2),bumps(seed+21,5,1.4,4.)
    def f(x,y,d):
        ax=x[...,None]-TX;ay=y[...,None]-TY;ix,iy=np.abs(ax).argmin(-1),np.abs(ay).argmin(-1);dx=np.take_along_axis(ax,ix[...,None],-1)[...,0];dy=np.take_along_axis(ay,iy[...,None],-1)[...,0];r=np.hypot(dx,dy);th=np.arctan2(dy,dx)
        e=1-np.exp(-d/1.5);cell=amp[(ay>0).sum(-1),(ax>0).sum(-1)];fade=np.clip(d/3.5,0,1)**.7;sx,sy=np.exp(-np.abs(dx)/1.0),np.exp(-np.abs(dy)/1.0);dip=(sx**3+sy**3)**(1/3)
        z=P*e*(1+(cell-1)*(1-dip)*fade)-.62*dip*(.35+.65*fade)*(.42+.58*np.exp(-r/2.0))-1.0*np.exp(-(r/1.05)**.9)-.035*(np.exp(-(dx/.055)**2)+np.exp(-(dy/.055)**2))*np.clip(d/.4,0,1)
        z+=.075*np.exp(-r/1.6)*np.clip(r/.35,0,1)*np.cos(6*th+ph[iy,ix])+.028*w1(y*1.+.25*x+3*ix)*np.exp(-(np.abs(dx)-2.2)**2/3)*fade+.02*w2(x-.3*y+5*iy)*fade;return z
    return f
def edge_wave(TX,TY,x0,x1,y0,y1,a=.17):                      # the stitched lines pull the piping down a little where they meet it
    def f(x,y):
        g=lambda v,T:np.exp(-(np.abs(v[...,None]-np.array(T)).min(-1)/1.5)**2);return a*np.where(np.minimum(y-y0,y1-y)<np.minimum(x-x0,x1-x),g(x,TX),g(y,TY))
    return f
ZE,ZB=17.55,13.25;SX=-16.55
# chaise cushion: runs the full 62 in, cut away for the arm
TX,TY=[-42.4,-33.7,-25.1],[-22.7,-14.9,-7.3,0,6.6,13.4,20.4];X=axis(-51,SX-.08,TX);Y=axis(-31,26.6,TY);sm=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
cushion(s,LB,X,Y,tufted(TX,TY,3),ZE,ZB,left=lambda y:3.95*sm((y-2.1)/.55),wave=edge_wave(TX,TY,-51,SX,-31,26.6),seed=1)
# sofa cushion
TX2,TY2=[-6.4+8.45*k for k in range(6)],[5.9,12.9,20.0];TX2=[v+.6 for v in TX2];X=axis(SX+.08,47.05,TX2);Y=axis(-3,26.6,TY2)
cushion(s,LB,X,Y,tufted(TX2,TY2,11),ZE,ZB,wave=edge_wave(TX2,TY2,SX,47,-3,26.6),seed=5,uv0=(100,0))
# frame: base boxes, back in two modules, arms
pbox(s,LB,-50.72,SX-.12,-30.72,27.5,8,13.2,puff=.07,seed=1);pbox(s,LB,SX+.12,47.3,-2.72,27.5,8,13.2,puff=.07,seed=2,uv0=(200,0))
pbox(s,LB,-51,SX-.05,27.2,31,8,26,puff=.12,seed=3,uv0=(0,120),pipe=.1);pbox(s,LB,SX+.05,51,27.2,31,8,26,puff=.12,seed=4,uv0=(200,120),pipe=.1)
for x0,x1,y0,k in((-51,-47.15,2.7,5),(47.15,51,-3,6)):
    pbox(s,LB,x0,x1,y0,27.35,8,26,puff=.12,seed=k,uv0=(k*100,240),pipe=.1)
    for x in(x0+.12,x1-.12):tube(s,[(x,y0+.12,z) for z in np.linspace(8.15,25.85,16)],.095,LB,closed=False)
# loose back cushions, leaning back a little; each one different
def back(xc,W,seed,lean,z0,yb,H=15.2,T=5.4):
    X=axis(-W/2,W/2,st=.5);Y=axis(0,H,st=.42);w=bumps(seed,7,1.2,3.4);w2=bumps(seed+1,4,12,30);w3=bumps(seed+2,6,1.6,4.5);w4=bumps(seed+3,4,6,15);r=np.random.default_rng(seed);dx,dy=r.uniform(-4,4),r.uniform(6,9)
    def front(x,y,d):
        t=H-y;b=y;e=1-np.exp(-(d/3.7)**1.2);sag=1+.10*np.clip((H*.5-y)/H,-1,1)
        z=3.55*e*sag*(1-.10*((x-dx)/(W/2))**2)-.16*np.exp(-(((x-dx)/9)**2+((y-dy)/3.5)**2))
        z+=.19*w(x+.12*y)*np.exp(-t/2.4)*np.clip(d/.35,0,1)+.07*w3(x-.2*y)*np.exp(-b/1.4)*np.clip(d/.35,0,1)+.07*w4(y*1.4+.5*x)*np.clip(d/4,0,1)+.09*w3(y*1.1+4)*np.exp(-np.minimum(x+W/2,W/2-x)/1.8)*np.clip(d/.35,0,1)
        for cx,cy,q0 in((-W/2,0,0),(W/2,0,1.5),(-W/2,H,3),(W/2,H,4.4)):R=np.hypot(x-cx,y-cy);A=np.arctan2(np.abs(y-cy),np.abs(x-cx));z+=.15*np.sin(9*A+q0)*np.exp(-R/3.4)*np.clip(d/.5,0,1)
        return z
    rear=lambda x,y,d:1.5*(1-np.exp(-d/2.6));c,q=math.cos(lean),math.sin(lean)
    ear=lambda x,y:0*x
    def xf(P):
        x,y,z=P[:,0],P[:,1],P[:,2];u=np.abs(x)/(W/2);top=np.clip(y/H,0,1);y=y-(.24*w2(x)+.38*(1-u**2)*0)*top**2+.15*top**3*u**6-.0*x;x=x*(1-.012*(1-np.abs(2*top-1)**2)*1);return np.c_[xc+x,yb-z*c+y*q,z0+y*c+z*q]
    cushion(s,LB,X,Y,front,T/2,-T/2,xf=xf,rc=2.3,bulge=.42,two=rear,seed=seed,uv0=(xc+300,seed*30),pipe=.075)
back(-31.65,30.6,31,math.radians(7),17.75,22.1,H=15.4);back(.05,31.4,47,math.radians(6),17.75,22.3);back(31.6,30.8,63,math.radians(7),17.75,22.2)
# square steel legs at the corners
for x,y in((-50.25,-30.25),(SX-.75,-30.25),(-50.25,30.25),(SX+.75,-2.25),(50.25,-2.25),(50.25,30.25),(SX+.75,30.25),(SX-.75,30.25)):
    s.solid([(x-.5,y-.5),(x+.5,y-.5),(x+.5,y+.5),(x-.5,y+.5)],lambda p:(p[0],p[1],0),lambda p:(p[0],p[1],8.1),BL,.05)
s.finish()
# ---------------------------------------------------------------- pillows and throw
bpy.ops.wm.read_factory_settings(use_empty=True);t=Mesh('SM_B_Textiles_v5');F=D_+'/../../Units/U02/fbx-b/SM_B_Textiles_v4.fbx'
old_part(t,F,['M_B_Velvet','M_B_Ivory','Ink','M_B_Boucle'],rename={'Ink':'M_B_CoverInk'});o=len(t.V);old_part(t,F,['M_B_Throw2','M_B_ThrowBand','M_B_ThrowFringe'])
V=np.array(t.V[o:]);V[:,2]+=4.05*np.clip((V[:,2]-1.)/16.,0,1)**1.0;t.V[o:]=[tuple(v) for v in V];t.finish()
