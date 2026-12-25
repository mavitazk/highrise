# Unit 13 clean walls v2 (2026-10-29: removed Bath_part stub beside Door0; not on the plan) (Blender world metres)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN
WALLS=[
 ("Unit_W","y",22.195,0.0,10.17,0.19,[]),
 ("Bath_N","x",10.08,22.195,25.26,0.18,[]),
 ("Bath_E","y",25.205,8.125,10.17,0.11,[]),
 ("Corr_N","x",8.125,25.205,29.44,0.27,[(25.565,25.565+d36,H_EXT,"Door2 entry 36x96")]),
 ("Unit_E","y",29.335,0.0,8.26,0.21,[]),
 ("Column","box",(25.11,0.0,25.79,0.77)),
 ("Win1","box",(23.58,0.0,24.29,0.03)),("Win2","box",(25.79,0.0,26.12,0.24)),("Win3","box",(29.02,0.0,29.44,0.03)),
 ("Shower_S","x",8.485,24.03,25.205,T,[]),
 ("Bath_S","x",6.805,22.195,25.215,T,[(23.918-d36,23.918,H_INT,"Door0 bath 36")]),
 ("Vest_E","y",25.215,5.485,8.125,T,[(6.997,6.997+d36,H_INT,"Door1 bath 36")]),
 ("HVAC_W","y",24.04,6.085,6.805,T,[]),
 ("HVAC_S","x",6.085,24.04,25.215,T,[]),
 ("Jog","x",5.485,24.82,25.215,T,[]),
 ("Den_E","y",24.82,4.035,5.485,T,[]),
 ("Den_S","x",4.035,22.195,25.475,T,[(23.91-d36,23.91,H_INT,"barn 36 (slides east)")]),
 ("Bed_E","y",25.475,0.77,4.035,T,[(3.811-d36,3.811,H_INT,"Door4 bedroom 36")]),
 ("Laundry_W","y",27.105,6.15,8.125,T,[(6.357,6.357+d36,H_INT,"Door3 laundry 36")]),
 ("Kitchen_N","x",6.15,26.45,29.335,T,[]),
]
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
