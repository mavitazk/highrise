# Unit U06 (upper plate) clean walls v1 (Blender world metres). North glass y=38.40; west wall = party with U05.
# Fit on U06.svg embedded image: X=11.631+(px-51.5)*S, Y=38.40-(py-85)*S, S=0.00672 (36" doors ~136 px)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
S=0.00672
def X(px): return round(11.631+(px-51.5)*S,3)
def Y(py): return round(38.40-(py-85)*S,3)
WALLS=[
 ("W_party","y",11.68,Y(1393),38.40,0.10,[]),
 ("W_corr","y",11.66,Y(1671),Y(1393),0.14,[(Y(1638),Y(1638)+d36,H_EXT,"entry 36x96")]),
 ("E_wall","y",X(1124),Y(1662),38.40,0.215,[]),
 ("S_corr","x",Y(1662),X(36),X(1140),0.12,[]),
 ("S_band1","box",(X(379),Y(1648),X(689),Y(1615))),
 ("S_band2","box",(X(717),Y(1648),X(1108),Y(1605))),
 ("S_band3","box",(X(279),Y(1648),X(379),Y(1632))),
 ("Div_col","box",(X(577),Y(128),X(639),38.40)),
 ("Div","y",X(629),Y(704),38.40,0.15,[(Y(673),Y(673)+d36,H_INT,"bedroom 36")]),
 ("Kit_E","y",X(705),Y(1648),Y(704),0.22,[]),
 ("Clo_N","x",Y(715.5),X(593),X(1124),0.155,[(X(854),X(854)+d36,H_INT,"closet barn 36 (slab north, slides west)")]),
 ("Clo_S","x",Y(1126.5),X(705),X(1124),0.155,[(X(850),X(850)+d36,H_INT,"bath 36")]),
 ("Shw_N","x",Y(1369),X(705),X(885),0.19,[]),
 ("Kit_S","x",Y(1192.5),X(272),X(705),0.21,[]),
 ("Lin_W","y",X(283),Y(1316),Y(1192.5),0.15,[]),
 ("Lin_S","x",Y(1305),X(283),X(542),0.15,[(X(340),X(340)+d36,H_INT,"linen 36")]),
 ("Pow_W","y",X(542),Y(1648),Y(1192.5),0.21,[(Y(1457),Y(1457)+d36,H_INT,"powder 36")]),
 ("Lau_W","y",X(270.5),Y(1653),Y(1471),0.12,[]),
 ("Lau_E","y",X(387),Y(1615),Y(1480),0.12,[]),
]
GLASS=[("x",0,0,[])][:0]+[("y",38.40,-1,[(X(67),X(618)),(X(640),X(1108))])]
FLOOR=[(11.63,Y(1662),X(1124),38.40)]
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
