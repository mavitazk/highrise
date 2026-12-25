# --- v2 additions (2026-11-01): reuse U02 meshes (linked duplicates) for round fixtures, mirror strips, towel bars, reveals, pantry.
import math
from mathutils import Matrix, Vector
REF={  # name list, ref back dir, ref wall point (x,y) at the item's centre
 "toilet":(["Tank","TankLid","Pedestal","Bowl","Seat"],"+Y",(9.69,9.65)),
 "basin":(["Vanity1_Basin0","Vanity1_Faucet0","Vanity1_Spout0"],"+Y",(7.66,9.65)),
 "showerhead":(["Shower1_Head","Shower1_Valve"],"+X",(10.12,7.53)),
 "mirror":(["Vanity1_Mirror","Vanity1_Mirror_Strip"],"+Y",(8.20,9.65)),   # mirror 7.27..9.13 -> length 1.86
 "towelbar":(["Bath1_TowelBar"],"+X",(10.12,8.545)),
}
_ANG={"+Y":-math.pi/2,"-Y":math.pi/2,"+X":math.pi,"-X":0.0}   # angle of v (into room) for each back dir
def place_ref(kind,F,uc,name,scale_u=1.0):
    names,back,(rx,ry)=REF[kind]
    th=_ANG[F.back]-_ANG[back]
    pt=Vector((F.ox+F.u[0]*uc, F.oy+F.u[1]*uc, 0))
    # ref u axis direction (for scaling along the wall)
    ru={"+Y":(1,0),"-Y":(1,0),"+X":(0,1),"-X":(0,1)}[back]
    S=Matrix.Identity(4)
    if abs(scale_u-1)>1e-6:
        S[0][0]=scale_u if ru[0] else 1; S[1][1]=scale_u if ru[1] else 1
    M=Matrix.Translation(pt)@Matrix.Rotation(th,4,'Z')@S@Matrix.Translation(Vector((-rx,-ry,0)))
    out=[]
    for k,n in enumerate(names):
        src=bpy.data.objects[n]; nm="%s_%s_%d"%(PFX,name,k)
        if "_Strip" in n: nm+="_Mirror_Strip"
        old=bpy.data.objects.get(nm)
        if old: bpy.data.objects.remove(old)
        o=bpy.data.objects.new(nm,src.data); o.matrix_world=M@src.matrix_world; COL.objects.link(o); out.append(o)
    return out
def toilet(F,uc):
    i=_n(); place_ref("toilet",F,uc,"%d_Toilet"%i)
def vanity(F,u0,u1,basins):
    i=_n(); p="%d_Vanity_"%i; B=F.box
    _mk(p+"Cab",B(u0,u1,0,0.52,0.12,0.84),"Cabinet"); _mk(p+"Top",B(u0-0.005,u1+0.005,0,0.52,0.84,0.87),"Countertop")
    _mk(p+"Toekick",B(u0+0.02,u1-0.02,0.04,0.48,0,0.12),"Dark_Accent")
    for k,b in enumerate(basins): place_ref("basin",F,b,"%d_Basin%d"%(i,k))
    L=(u1-u0)-0.06
    place_ref("mirror",F,(u0+u1)/2,"%d_Mirror"%i,scale_u=L/1.86)
def shower(F,u0,u1,depth,head_u,glass_sides):
    i=_n(); p="%d_Shower_"%i; B=F.box
    _mk(p+"Tray",B(u0,u1,0,depth,0,0.03),"Tile"); _mk(p+"WallTile",B(u0,u1,0,0.03,0,2.3),"Tile")
    place_ref("showerhead",F,head_u,"%d_ShowerHead"%i)
    if "front" in glass_sides: _mk(p+"Glass_front",B(u0,u1,depth-0.01,depth,0.03,2.1),"Shower_Glass")
    if "u0" in glass_sides: _mk(p+"Glass_u0",B(u0,u0+0.01,0,depth,0.03,2.1),"Shower_Glass")
    if "u1" in glass_sides: _mk(p+"Glass_u1",B(u1-0.01,u1,0,depth,0.03,2.1),"Shower_Glass")
def towelbar(F,uc):
    i=_n(); place_ref("towelbar",F,uc,"%d_TowelBar"%i)
def pantry(F,u0,u1):
    i=_n(); B=F.box
    _mk("%d_Kit_Pantry"%i,B(u0,u1,0,0.62,0,3.05),"Cabinet")
    _mk("%d_Kit_PantryReveal"%i,B((u0+u1)/2-0.003,(u0+u1)/2+0.003,0.62,0.625,0.1,2.4),"Dark_Accent")
_counter_v1=counter
def counter(F,u0,u1,sink=None,dw=None,rng=None,uppers=True):
    _counter_v1(F,u0,u1,sink=sink,dw=dw,rng=rng,uppers=uppers)
    i=CNT[0]; B=F.box
    skip=[]
    if dw is not None: skip.append((dw-0.01,dw+0.61))
    if rng is not None: skip.append((rng-0.01,rng+0.77))
    n=max(1,round((u1-u0)/0.6)); k=0
    for j in range(1,n):
        u=u0+(u1-u0)*j/n
        if any(a<u<b for a,b in skip): continue
        _mk("%d_Kit_Reveal_%d"%(i,k),B(u-0.003,u+0.003,0.59,0.595,0.1,0.88),"Dark_Accent"); k+=1
