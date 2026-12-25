# Unit 04 clean walls v2 (Blender world metres)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN
d36=36*IN; d30=30*IN
dX=4*IN  # 4" east shift for bath/core walls
B=4.17; C=5.25; Fx=6.385+dX; Hx=7.68+dX
TOPi,TOPo=23.18,23.34
WALLS=[
 ("E_south","x",16.225,0.00,9.47,0.15,[]),
 ("E_north","x",(TOPi+TOPo)/2,0.00,9.47,TOPo-TOPi,[]),
 ("E_east","y",9.35,16.15,TOPo,0.24,[(20.353-d36,20.353,H_EXT,"Door3 entry 36x96")]),
 ("Chase","box",(8.94,16.225,9.35,18.98)),
 ("NW_column","box",(0.00,23.03,0.77,23.26)),
 ("A_bed_living","x",19.765,0.00,C+T/2,T,[(3.855-d36,3.855,H_INT,"Door0 bedroom 36")]),
 ("B_bed_east","y",B,19.765,(TOPi+TOPo)/2,T,[(21.61,21.61+d36,H_INT,"barn 36 (38 slab)")]),
 ("C_core","y",C,19.765,21.61,T,[]),
 ("K_wd_bottom","x",20.555,B,C,T,[]),
 ("Win_strip1","box",(0.0,17.66,0.04,18.31)),
 ("Win_strip2","box",(0.0,19.48,0.04,20.13)),
 ("I_wd_top","x",21.545,B,C+T/2,T,[(4.972+dX-d30,4.972+dX,H_INT,"Door4 W/D 30")]),
 ("D_coat","x",20.141,C,Fx+T/2,T,[(5.293+dX,5.293+dX+d36,H_INT,"Door5 coat 36")]),
 ("E_coat_top","x",20.865,C,Fx+T/2,T,[]),
 ("F_bath_west","y",Fx,20.141,(TOPi+TOPo)/2,T,[(21.616,21.616+d36,H_INT,"Door1 bath 36")]),
 ("G_bath_south","x",20.52,Fx,9.35,T,[(7.487+dX-d36,7.487+dX,H_INT,"Door2 bath 36")]),
 ("H_shower","y",Hx,20.52,21.73,T,[]),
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
