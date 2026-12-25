# Unit L10 (twin of upper-plate 10) clean walls v1 (Blender world metres)
# Fit: X=29.02+(px-42)*0.00501, Y=26.75-(py-55)*0.00501 on L10.svg embedded image
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
GX=38.435  # east glass plane
WALLS=[
 ("N_party","x",26.69,28.91,GX,0.11,[]),            # half of party wall w/ L09 (5mm proud of u09 face)
 ("W_corr","y",29.0,19.536,26.745,0.18,[(22.83,22.83+d36,H_EXT,"entry 36x96")]),
 ("S_party","x",19.601,28.91,GX,T,[]),
 ("Kit_chase","box",(28.96,19.636,29.36,22.316)),
 ("Bath_S","x",23.894,29.0,32.006,0.15,[(30.85,30.85+d36,H_INT,"bath 36")]),
 ("Shower_E","y",30.638,23.894,25.072,0.20,[]),
 ("Hall_W","y",32.006,23.068,26.69,0.26,[(25.10,25.10+d36,H_INT,"walk-in 36")]),
 ("WD_N","x",24.911,32.006,33.208,0.17,[(32.23,32.23+d30,H_INT,"W/D 30")]),
 ("WD_E","y",33.208,23.869,24.911,0.22,[]),
 ("Mid","x",23.869,32.006,33.364,0.15,[]),
 ("HVAC_W","y",33.364,23.138,24.195,0.10,[]),
 ("HVAC_N","x",24.195,33.364,34.13,0.10,[]),
 ("Bed_W","y",34.13,23.138,26.69,0.15,[(25.04,25.04+d36,H_INT,"barn 36 (slides south, slab bedroom side)")]),
 ("Mid_S","x",23.138,32.006,GX,0.14,[(32.235,32.235+d36,H_INT,"coat 36"),(34.33,34.33+d36,H_INT,"bedroom 36")]),
 ("Col_A","box",(38.118,22.717,GX,23.408)),
 ("Col_B","box",(37.592,22.442,38.228,23.068)),
]
GLASS=[("x",GX,-1,[(19.666,22.717),(23.408,26.635)])]  # axis of plane normal, plane coord, inward sign, runs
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
