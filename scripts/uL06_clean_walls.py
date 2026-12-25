# Unit 06 clean walls v1 (Blender world metres)
IN=0.0254; T=0.13
H_INT=92*IN; H_EXT=96*IN; d36=36*IN; d30=30*IN; d72=72*IN
WALLS=[
 ("S_kitchen","x",32.245,0.00,9.58,0.17,[]),
 ("Vest_W","y",9.505,31.125,32.245,0.15,[]),
 ("Vest_S","x",31.125,9.43,12.29,0.31,[(10.925-d36,10.925,H_EXT,"Door4 entry 36x96")]),
 ("E_lo","y",12.17,30.97,34.28,0.24,[]),
 ("E_hi","y",11.66,34.025,38.40,0.26,[]),
 ("Chase","box",(11.56,33.28,12.29,34.28)),
 ("Column","box",(0.08,33.97,0.77,34.64)),
 ("Win1","box",(0.00,32.16,0.04,32.54)),("Win2","box",(0.00,35.46,0.03,36.12)),
 ("Hdr1","box",(2.28,38.37,2.94,38.40)),("Hdr2","box",(5.86,38.37,6.59,38.40)),("Hdr3","box",(7.69,38.37,8.42,38.40)),
 ("Hall_N","x",33.525,5.07,9.905,T,[(6.809-d36,6.809,H_INT,"Door0 bath2 36"),(8.862-d36,8.862,H_INT,"Door1 bedroom 36")]),
 ("Bath2_W","y",5.135,33.525,34.59,T,[]),
 ("Bath2_N","x",34.59,5.07,7.715,T,[]),
 ("Bath2_E","y",7.65,33.525,34.59,T,[]),
 ("Liv_Bed","y",6.235,34.59,38.40,T,[]),
 ("HVAC_W","y",9.04,33.525,36.905,T,[(34.86,34.86+d72,H_INT,"closet accordion 72")]),
 ("HVAC_N","x",34.585,9.04,9.905,T,[]),
 ("Closet_N","x",36.905,9.04,9.905,T,[]),
 ("Bath1_W","y",9.905,33.28,38.40,T,[(38.089-d36,38.089,H_INT,"Door2 bath1 36")]),
 ("Bath1_S","x",34.025,9.905,11.66,T,[]),
 ("Coat_S","x",33.28,9.905,11.56,T,[(10.935-d36,10.935,H_INT,"Door3 coat 36")]),
 ("Laundry","y",11.045,31.125,33.28,T,[(31.33,31.33+d72,H_INT,"laundry accordion 72")]),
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
