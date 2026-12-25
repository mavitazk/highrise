# Unit L01 clean walls v1 (Blender world metres). South glass y=0; east wall = party with L13.
# Fit on L01.svg embedded image: X=22.195-(1047.5-px)*S, Y=(1630-py)*S, S=0.0087 (36" doors = 105 px)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
S=0.0087
def X(px): return round(22.195-(1047.5-px)*S,3)
def Y(py): return round((1630-py)*S,3)
def tp(n): return round(n*S,3)
WALLS=[
 ("N_core","x",Y(57.5),X(119),X(715),tp(51),[]),
 ("Laundry_N","box",(X(473),Y(104),X(714),Y(83))),
 ("W_entry","y",X(131),Y(398),Y(83),0.19,[(Y(168)-d36,Y(168),H_EXT,"entry 36x96")]),
 ("Pow_N","x",Y(387.5),X(41),X(174),0.22,[]),
 ("Pow_W","y",X(46.5),Y(722),Y(375),0.10,[]),
 ("Pow_S","x",Y(707.5),X(41),X(166),0.25,[]),
 ("Liv_W","y",X(166),Y(1038),Y(371),0.15,[(Y(487)-d36,Y(487),H_INT,"powder 36 (opens out east)")]),
 ("Step","x",Y(1027),X(38),X(166),0.21,[]),
 ("W_party","y",X(45),0.0,Y(1015),0.12,[]),
 ("HVAC_W","y",X(387.5),Y(678.5),Y(83),T,[(Y(298)+0.01,Y(298)+0.01+d30,H_INT,"coat 30"),(Y(666),Y(666)+d36,H_INT,"den barn 36 (slab west, slides north)")]),
 ("HVAC_E","y",X(479.5),Y(208),Y(83),0.11,[]),
 ("HVAC_S","x",Y(200.5),X(387.5),X(479.5),0.11,[]),
 ("Coat_E","y",X(469),Y(316),Y(200.5),0.16,[]),
 ("Den_N","x",Y(307),X(387.5),X(702),0.16,[(X(498),X(498)+d36,H_INT,"laundry 36")]),
 ("Den_E","y",X(702),Y(678.5),Y(83),T,[]),
 ("Den_S","x",Y(678.5),X(381),X(718),0.22,[]),
 ("Bath_W","y",X(718),Y(828),Y(413),T,[]),
 ("Bath_N","x",Y(419.5),X(702),22.19,0.11,[]),
 ("Shower_S","x",Y(615),X(718),X(845),0.19,[]),
 ("Bath_S","x",Y(818.5),X(718),22.19,0.15,[(X(841),X(841)+d36,H_INT,"bath 36")]),
 ("Kit_E","y",X(728.5),Y(1059),Y(818.5),0.27,[]),
 ("Closet_S","x",Y(1059),X(626),22.19,0.16,[(X(843),X(843)+d36,H_INT,"closet barn 36 (slab south, slides west)")]),
 ("Bed_W","y",X(626),0.0,Y(1059),0.16,[(Y(1086)-d36,Y(1086),H_INT,"bedroom 36")]),
 ("E_party","y",22.1425,0.0,Y(413),0.095,[]),
]
GLASS=[("y",0.0,1,[(X(52),X(617)),(X(635),22.095)])]
FLOOR=[(X(38),0.0,22.19,Y(1015)),(X(158),Y(1015),22.19,Y(691)),(X(41),Y(722),X(158),Y(375)),
       (X(158),Y(691),X(715),Y(83)),(X(119),Y(375),X(158),Y(83)),(X(715),Y(691),22.19,Y(413))]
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
