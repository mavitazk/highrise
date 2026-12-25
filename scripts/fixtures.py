# Parametric fixture builder for new units (boxes only, same names/materials pattern as U13_Fixtures). exec() in Blender.
import bpy, bmesh
class Frame:
    """Wall frame: back in '-X','+X','-Y','+Y' = side the wall is on. (ox,oy)=point on wall face at u=0.
    u runs along the wall (+Y for X-walls, +X for Y-walls), v points away from the wall into the room."""
    def __init__(s,back,ox,oy):
        s.back=back; s.ox=ox; s.oy=oy
        s.v={"-X":(1,0),"+X":(-1,0),"-Y":(0,1),"+Y":(0,-1)}[back]
        s.u=(0,1) if back in("-X","+X") else (1,0)
    def box(s,u0,u1,v0,v1,z0,z1):
        pts=[(s.ox+s.u[0]*u+s.v[0]*v, s.oy+s.u[1]*u+s.v[1]*v) for u in(u0,u1) for v in(v0,v1)]
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        return (min(xs),min(ys),z0,max(xs),max(ys),z1)
COL=None; PFX=""; CNT=[0]
def _mk(name,b,mat):
    nm="%s_%s"%(PFX,name); old=bpy.data.objects.get(nm)
    if old: bpy.data.objects.remove(old)
    me=bpy.data.meshes.new(nm); bm=bmesh.new(); r=bmesh.ops.create_cube(bm,size=1.0)
    x0,y0,z0,x1,y1,z1=b
    for v in r["verts"]:
        v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
    bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials[mat])
    o=bpy.data.objects.new(nm,me); COL.objects.link(o); return o
def begin(U):
    global COL,PFX
    COL=bpy.data.collections["%s_Fixtures"%U]; PFX="%s"%U; CNT[0]=0
    for o in list(COL.objects): bpy.data.objects.remove(o)
def _n(): CNT[0]+=1; return CNT[0]
def counter(F,u0,u1,sink=None,dw=None,rng=None,uppers=True):
    i=_n(); p="%d_Kit_"%i; B=F.box
    _mk(p+"Base",B(u0,u1,0,0.59,0.1,0.88),"Cabinet"); _mk(p+"Toekick",B(u0,u1,0,0.53,0,0.1),"Dark_Accent")
    _mk(p+"Counter",B(u0,u1,0,0.62,0.88,0.92),"Countertop"); _mk(p+"Backsplash",B(u0,u1,0,0.01,0.92,1.45),"Tile")
    if sink is not None:
        _mk(p+"Sink",B(sink-0.28,sink+0.28,0.08,0.57,0.72,0.92),"Appliance_Steel"); _mk(p+"SinkBowl",B(sink-0.26,sink+0.26,0.1,0.55,0.70,0.93),"Dark_Accent")
        _mk(p+"Faucet",B(sink-0.015,sink+0.015,0.03,0.06,0.92,1.25),"Appliance_Steel"); _mk(p+"FaucetSpout",B(sink-0.015,sink+0.015,0.03,0.25,1.23,1.26),"Appliance_Steel")
    if dw is not None: _mk(p+"Dishwasher",B(dw,dw+0.6,0,0.62,0.1,0.87),"Appliance_Steel")
    if rng is not None:
        r0,r1=rng,rng+0.76
        _mk(p+"Range",B(r0,r1,0,0.61,0.1,0.92),"Appliance_Steel"); _mk(p+"Cooktop",B(r0+.01,r1-.01,0.02,0.59,0.92,0.93),"Dark_Accent")
        for k,(a,b) in enumerate([(0.11,0.28),(0.48,0.65)]):
            for m,(c,d) in enumerate([(0.05,0.22),(0.33,0.50)]): _mk(p+"Burner_%d"%(k*2+m),B(r0+a,r0+b,c,d,0.93,0.94),"Metal_Black")
        _mk(p+"OvenWindow",B(r0+0.08,r1-0.08,0.61,0.62,0.3,0.65),"Dark_Accent"); _mk(p+"OvenHandle",B(r0+0.06,r1-0.06,0.62,0.65,0.74,0.76),"Appliance_Steel")
        _mk(p+"Hood",B(r0,r1,0,0.48,1.62,1.75),"Appliance_Steel"); _mk(p+"HoodChimney",B(r0+0.22,r1-0.22,0,0.28,1.75,3.05),"Appliance_Steel")
    if uppers:
        segs=[(u0,u1)] if rng is None else [(u0,rng),(rng+0.76,u1)]
        for k,(a,b) in enumerate(segs):
            if b-a>0.05:
                _mk("%d_Upper%d"%(i,k),B(a,b,0,0.36,1.45,2.45),"Cabinet"); _mk("%d_Kit_UpperTop%d"%(i,k),B(a,b,0,0.36,2.45,3.05),"Wall_Paint")
def fridge(F,u0,w=0.81):
    i=_n(); p="%d_Kit_"%i; B=F.box
    _mk(p+"Fridge",B(u0,u0+w,0,0.68,0,2.1),"Appliance_Steel"); _mk(p+"AboveFridge",B(u0,u0+w,0,0.66,2.1,3.05),"Cabinet")
    _mk(p+"FridgeSplit",B(u0+w/2-.005,u0+w/2+.005,0.68,0.69,0.05,2.08),"Dark_Accent")
    _mk(p+"FridgeHandle",B(u0+w/2-.05,u0+w/2-.03,0.68,0.73,0.9,1.6),"Appliance_Steel"); _mk(p+"FridgeHandle2",B(u0+w/2+.03,u0+w/2+.05,0.68,0.73,0.9,1.6),"Appliance_Steel")
def island(x0,y0,x1,y1):
    i=_n(); p="%d_Island_"%i
    _mk(p+"Top",(x0,y0,0.88,x1,y1,0.92),"Countertop")
    _mk(p+"Base",(x0+0.04,y0+0.04,0.1,x1-0.04,y1-0.04,0.88),"Cabinet"); _mk(p+"Toekick",(x0+0.08,y0+0.08,0,x1-0.08,y1-0.08,0.1),"Dark_Accent")
def toilet(F,uc):
    i=_n(); p="%d_"%i; B=F.box
    _mk(p+"Tank",B(uc-0.2,uc+0.2,0,0.18,0.4,0.78),"Porcelain"); _mk(p+"TankLid",B(uc-0.21,uc+0.21,0,0.19,0.78,0.81),"Porcelain")
    _mk(p+"Pedestal",B(uc-0.12,uc+0.12,0.13,0.58,0,0.3),"Porcelain"); _mk(p+"Bowl",B(uc-0.18,uc+0.18,0.18,0.67,0.3,0.4),"Porcelain")
    _mk(p+"Seat",B(uc-0.185,uc+0.185,0.19,0.69,0.4,0.43),"Porcelain")
def vanity(F,u0,u1,basins):
    i=_n(); p="%d_Vanity_"%i; B=F.box
    _mk(p+"Cab",B(u0,u1,0,0.53,0.12,0.84),"Cabinet"); _mk(p+"Top",B(u0,u1,0,0.54,0.84,0.87),"Countertop")
    _mk(p+"Mirror",B(u0+0.06,u1-0.06,-0.005,0.005,1.05,2.05),"Mirror")
    for k,b in enumerate(basins):
        _mk(p+"Basin%d"%k,B(b-0.2,b+0.2,0.11,0.41,0.75,0.87),"Porcelain")
        _mk(p+"Faucet%d"%k,B(b-0.012,b+0.012,0.04,0.06,0.87,1.05),"Appliance_Steel"); _mk(p+"Spout%d"%k,B(b-0.01,b+0.01,0.05,0.17,1.03,1.05),"Appliance_Steel")
def shower(F,u0,u1,depth,head_u,glass_sides):
    """F on the head/valve wall; tray from wall out to depth. glass_sides subset of 'front','u0','u1'."""
    i=_n(); p="%d_Shower_"%i; B=F.box
    _mk(p+"Tray",B(u0,u1,0,depth,0,0.03),"Tile"); _mk(p+"WallTile",B(u0,u1,0,0.04,0,2.3),"Tile")
    _mk(p+"Head",B(head_u-0.12,head_u+0.12,0,0.24,2.05,2.08),"Appliance_Steel"); _mk(p+"Valve",B(head_u-0.05,head_u+0.05,0,0.1,1.1,1.14),"Appliance_Steel")
    if "front" in glass_sides: _mk(p+"Glass_front",B(u0,u1,depth-0.01,depth,0.03,2.1),"Shower_Glass")
    if "u0" in glass_sides: _mk(p+"Glass_u0",B(u0,u0+0.01,0,depth,0.03,2.1),"Shower_Glass")
    if "u1" in glass_sides: _mk(p+"Glass_u1",B(u1-0.01,u1,0,depth,0.03,2.1),"Shower_Glass")
def hvac(x0,y0,x1,y1): i=_n(); _mk("%d_HVAC"%i,(x0,y0,0,x1,y1,2.2),"Cabinet")
def wd(F,u0):
    i=_n(); p="%d_"%i; B=F.box
    _mk(p+"Washer",B(u0,u0+0.69,0,0.69,0,0.86),"Porcelain"); _mk(p+"Dryer",B(u0,u0+0.69,0,0.69,0.88,1.74),"Porcelain")
    _mk(p+"Washer_Door",B(u0+0.145,u0+0.545,0.69,0.72,0.18,0.58),"Dark_Accent"); _mk(p+"Dryer_Door",B(u0+0.145,u0+0.545,0.69,0.72,1.06,1.46),"Dark_Accent")
def tub(x0,y0,x1,y1):
    i=_n(); _mk("%d_Tub"%i,(x0,y0,0,x1,y1,0.56),"Porcelain"); _mk("%d_TubWater"%i,(x0+0.07,y0+0.07,0.50,x1-0.07,y1-0.07,0.561),"Dark_Accent")
