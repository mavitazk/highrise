# Unit U03 (upper plate, west facade between U02 and U05, slot of the old W0304 block) clean walls v3 (Blender world metres).
# Plan unrotated: plan left (glass) -> west glass, plan top -> +Y (toward 04/U05), plan right -> corridor.
# Fit on the embedded image (1641x1511): S = 0.00662 m/px (36" doors = 138 px). Glass line px 93.
# v3 (11-17, the owner): full plan depth; corridor wall stays on x 9.47 (clears U02's entry vestibule), so the glass sits at x -0.553,
# about 0.57 m outside the building's west facade. South outer face (plan py 1474) at y 10.564, just above U02's vestibule.
IN=0.0254
H_INT=92*IN; H_EXT=96*IN
S=0.00662; SX=S
XG=round(9.47-(1607-93)*S,3)   # glass plane x (-0.553): unit sticks out past the facade (the owner, 11-17)
def X(px): return round(XG+(px-93)*S,3)
def Y(py): return round(10.564+(1474-py)*S,3)
def R(px0,py0,px1,py1): return (X(px0),Y(py1),X(px1),Y(py0))
# (name, "box", plan rect px0,py0,px1,py1, [z ranges])  full height unless zs given (headers over openings)
FULL=[(0,3.05)]
def HDR(h): return [(h,3.05)]
P=[
 # exterior / party
 ("Party_E",   (93,41,1607,66),   FULL),
 ("Party_E_bath",(1008,66,1571,93),FULL),
 ("Col_NE",    (134,41,233,93),   FULL),
 ("Party_S",   (93,1447,1607,1474),FULL),       # full wall (void behind it to U02)
 ("Col_SW",    (134,1412,151,1447),FULL),
 ("Corr_a",    (1571,41,1607,702), FULL),
 ("Corr_b",    (1571,840,1607,1474),FULL),
 ("Corr_hdr",  (1571,702,1607,840),HDR(H_EXT)),  # entry 36x96
 ("Jamb_a",    (1545,551,1571,702),FULL),
 ("Jamb_b",    (1545,840,1571,926),FULL),
 # bedroom / walk-in closet
 ("Bed_S_a",   (93,601,553.9,625),  FULL),
 ("Bed_S_b",   (692.1,601,742,625), FULL),
 ("Bed_S_hdr", (553.9,601,692.1,625), HDR(H_INT)),   # bedroom 36
 ("Clo_W_a",   (719,41,742,236),  FULL),
 ("Clo_W_b",   (719,375,742,601), FULL),
 ("Clo_W_hdr", (719,236,742,375), HDR(H_INT)),   # closet barn 36 (slab bedroom side)
 ("Clo_S",     (742,503,1008,527),FULL),         # back of the built-in shelf niche
 # main bath
 ("Bath_W_a",  (1008,41,1032,237),FULL),
 ("Bath_W_b",  (1008,375,1032,625),FULL),
 ("Bath_W_hdr",(1008,237,1032,375),HDR(H_INT)),  # bath 36
 ("Bath_S",    (1032,591,1317,625),FULL),
 ("Shw_div",   (1317,378,1337,625),FULL),
 ("Shw_S",     (1337,551,1545,571),FULL),
 ("Shw_S2",    (1337,571,1360,625),FULL),
 # coat closet, mech, laundry, powder
 ("Kit_back",  (1111,877,1153,1447),FULL),
 ("Coat_N",    (1153,877,1267,900),FULL),
 ("Coat_jN",   (1243,900,1267,925),FULL),
 ("Coat_hdr",  (1243,925,1267,1201),HDR(H_INT)), # coat accordion 72
 ("Coat_jS",   (1243,1201,1267,1227),FULL),
 ("Pow_N_a",   (1153,1227,1276.9,1260),FULL),
 ("Pow_N_b",   (1415.1,1227,1571,1260),FULL),
 ("Pow_hdr",   (1276.9,1227,1415.1,1260),HDR(H_INT)),# powder 36
 ("Mech_N",    (1426,877,1571,894),FULL),
 ("Mech_hdr",  (1426,894,1443,1009),HDR(H_INT)), # mech 30
 ("Lau_W",     (1426,1009,1443,1095),FULL),
 ("Lau_hdr",   (1426,1095,1443,1210),HDR(H_INT)),# laundry 30
 ("Lau_Wb",    (1426,1210,1443,1227),FULL),
 ("Mech_S",    (1443,1061,1571,1078),FULL),
]
WALLS=[(n,"box",R(*r),zs) for n,r,zs in P]
# door openings for frames: (axis, c, halfthick, s, e, H, label)  axis 'x' = wall runs along X at y=c
def _vy(px0,px1,py0,py1,H,label):   # opening in a plan-vertical wall (runs along Y at x=c)
    return ("y",round((X(px0)+X(px1))/2,4),round((X(px1)-X(px0))/2,4),Y(py1),Y(py0),H,label)
def _hx(py0,py1,px0,px1,H,label):   # opening in a plan-horizontal wall (runs along X at y=c)
    return ("x",round((Y(py0)+Y(py1))/2,4),round((Y(py0)-Y(py1))/2,4),X(px0),X(px1),H,label)
DOORS=[
 _vy(1571,1607,702,840,H_EXT,"entry 36x96"),
 _hx(601,625,553.9,692.1,H_INT,"bedroom 36"),
 _vy(719,742,236,375,H_INT,"closet barn 36"),
 _vy(1008,1032,237,375,H_INT,"bath 36"),
 _vy(1243,1267,925,1201,H_INT,"coat accordion 72"),
 _hx(1227,1260,1276.9,1415.1,H_INT,"powder 36"),
 _vy(1426,1443,894,1009,H_INT,"mech 30"),
 _vy(1426,1443,1095,1210,H_INT,"laundry 30"),
]
K=0.27
GLASS=[("x",XG,1,[(Y(601),Y(66)),(Y(1447),Y(625))])]
PIL=[("x",XG,-1,Y(382),Y(274),0.21),("x",XG,-1,Y(656),Y(558),0.21),("x",XG,-1,Y(1237),Y(1128),0.21),("x",XG,-1,Y(1474),Y(1413),0.30)]
FLOOR=[(XG,Y(1474),X(1607),Y(41))]
def boxes():
    out=[]
    for n,_,(x0,y0,x1,y1),zs in WALLS:
        for z0,z1 in zs: out.append((n,x0,y0,x1,y1,z0,z1))
    return out
