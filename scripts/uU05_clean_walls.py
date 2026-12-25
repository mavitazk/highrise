# Unit U05 (upper plate NW corner) clean walls v1 (Blender world metres). West glass x=0.02, north glass y=38.40.
# Fit on U05.svg embedded image: X=0.02+(px-64)*S, Y=38.40-(py-76)*S, S=0.00795 (36" doors ~111-115 px)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
S=0.00795
def X(px): return round(0.02+(px-64)*S,3)
def Y(py): return round(38.40-(py-76)*S,3)
WALLS=[
 ("E_party","y",11.593,Y(1201),38.40,0.08,[]),
 ("S_corr","x",Y(1528.5),0.02,X(1259),T,[]),
 ("Kit_wall","y",X(1077.5),Y(678),38.40,0.215,[]),
 ("Bed2_S","x",Y(669.5),X(1077.5),X(1288),0.15,[(X(1105),X(1105)+d36,H_INT,"bed2 36")]),
 ("Clo2_W","y",X(1288),Y(884),Y(569),0.13,[]),
 ("Clo2_N","x",Y(578.5),X(1288),11.553,0.15,[(X(1307),X(1307)+d36,H_INT,"closet2 36")]),
 ("Clo2_S","x",Y(837),X(1288),11.553,0.16,[]),
 ("Bath2_W","y",X(1094.5),Y(1188.5),Y(875),0.15,[]),
 ("Bath2_N","x",Y(875),X(1094.5),X(1288),0.15,[(X(1119),X(1119)+d36,H_INT,"bath2 36")]),
 ("Shw2_W","y",9.9545,Y(977),Y(837),0.277,[]),   # filled to the closet wall (was a 8 cm slit)
 ("Bath2_S","x",Y(1188.5),X(1085),11.553,0.2,[]),
 ("Ent_E","y",X(1247),Y(1528.5),Y(1188.5),0.19,[(Y(1377),Y(1377)+d36,H_EXT,"entry 36x96")]),
 ("HVAC_N","x",Y(1399),X(1146),X(1247),T,[]),
 ("HVAC_W","y",X(1146),Y(1528.5),Y(1399),0.12,[]),
 ("Lau_N","x",27.88,X(915.5),X(1146),T,[(6.884,8.562,H_INT,"laundry bifold 66")]),   # 2026-11-01: header over the laundry bifolds
 ("Lau_W","y",X(915.5),Y(1528.5),Y(1288),0.19,[]),
 ("MClo_N","x",Y(1297.5),X(567.5),X(915.5),0.15,[(X(598),X(598)+d36,H_INT,"master closet 36")]),
 ("MClo_W","y",X(567.5),Y(1528.5),Y(1297.5),0.26,[]),
 ("MBed_E","y",X(829.5),Y(1297.5),Y(1088),0.15,[(Y(1227),Y(1227)+d36,H_INT,"master bed 36")]),
 ("MBath_N","x",Y(831.5),0.02,X(924),0.21,[]),
 ("MBath_S","x",Y(1088),0.02,X(924),0.21,[(X(494)-d36,X(494),H_INT,"master bath 36")]),
 ("Shw_E","y",X(821),Y(1088),Y(831.5),0.15,[]),
 ("Shw_N","x",32.109,X(667),X(821),0.36,[]),   # filled up to MBath_N (was a 21 cm slot)
 ("Lin_E","y",X(915.5),Y(1088),Y(831.5),0.19,[(Y(1053)+0.33,Y(1053)+0.33+d36,H_INT,"linen 36")]),
 ("Col_W","box",(X(84),Y(636),X(166),Y(556))),
]
GLASS=[("x",0.02,1,[(Y(1522),Y(1101)),(Y(1074),Y(845)),(Y(818),38.40)]),("y",38.40,-1,[(0.02,X(1064)),(X(1091),11.553)])]
FLOOR=[(0.02,Y(1201),11.593,38.40),(0.02,Y(1528.5),X(1247),Y(1201))]
def boxes():
    out=[]
    for w in WALLS:
        if w[1]=="box": out.append((w[0],)+w[2]+(0,3.05)); continue
        n,ax,c,a0,a1,t,ops=w
        segs=[];p=a0
        for s,e,h,l in sorted(ops):
            if s>p: segs.append((p,s,0,3.05))
            segs.append((s,e,h,3.05)); p=e
        if p<a1: segs.append((p,a1,0,3.05))
        for s,e,z0,z1 in segs:
            out.append((n,s,c-t/2,e,c+t/2,z0,z1) if ax=="x" else (n,c-t/2,s,c+t/2,e,z0,z1))
    return out
