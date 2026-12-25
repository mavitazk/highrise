# Unit U02 clean walls v1 (Blender world metres)
# Derived 2026-10-29 from Walls_Merged_v3 (traced) and checked against the unit floor plan.
# Plan fit (embedded image px, 1935x1591): 0.00719 m/px, X0 -0.578, Ytop 10.782.
# Fixes vs v3: Bed2 closet front is one flat 72" run flush with the HVAC face (y 2.9391..3.0109, no jamb bumps,
# no step); Bath1 SW corner box (x 7.1483..7.4386, y 7.0031..7.1483) removed; 3.5 mm nub at Bed1 door dropped.
IN=0.0254
H_INT=2.3368   # 92"
H_EXT=2.44     # entry 96"
WIN=[(0.0,0.5288),(2.4912,3.05)]   # exterior: sill + header, glass between
WALLS=[
 # exterior glass line (sill + header only)
 ("Ext_S_outer","box",(-0.1054,-0.0909,12.0831,-0.0109),WIN),
 ("Ext_S_1","box",(-0.1054,-0.0109,3.7374,0.2177),WIN),
 ("Ext_S_2","box",(4.3543,-0.0109,7.8958,0.2177),WIN),
 ("Ext_S_3","box",(8.0409,-0.0109,11.5751,0.2177),WIN),
 ("Ext_W_1","box",(-0.1054,0.2177,0.2032,5.9509),WIN),
 ("Ext_W_2","box",(-0.1054,5.9509,-0.0254,9.8697),WIN),
 ("Ext_W_3","box",(-0.0254,6.1323,0.2032,9.6665),WIN),
 ("Col_S1","box",(3.7374,-0.0109,4.3543,0.7402)),
 ("Col_SE","box",(11.5751,-0.0109,12.0831,0.7402)),
 # bedroom 2 / HVAC / closet
 ("Bed2_west","y",7.96835,-0.0109,3.955,0.1451,[]),
 ("HVAC_block","box",(8.0409,3.0109,8.7086,3.955)),
 ("Bed2_closet_front","x",2.975,8.0409,10.8131,0.0718,[(8.8174,10.6462,H_INT,"Bed2 closet accordion 72")]),
 ("Bed2_closet_east","y",10.7582,3.0109,3.955,0.1098,[]),
 ("Bed2_north","x",3.88255,8.0409,11.938,0.1451,[(10.9293,11.8437,H_INT,"Bed2 door 36")]),
 # east (corridor) wall + laundry bump
 ("E_east","y",12.01055,0.7402,10.5229,0.1451,[(5.4175,7.2463,H_INT,"laundry accordion 72")]),
 ("Lndry_S","box",(12.0831,5.08,13.0266,5.2614)),
 ("Lndry_E","box",(12.8451,5.2614,13.0266,7.6563)),
 ("Lndry_N","box",(12.0831,7.4749,12.8451,7.6563)),
 # baths core
 ("Bath2_south","x",5.08,6.35,10.3051,0.1452,[(9.2093,10.1237,H_INT,"Bath2 door 36")]),
 ("Bath2_west","y",6.42255,5.0074,7.4023,0.1451,[]),
 ("Core_west","y",10.2144,5.0074,10.5585,0.1814,[]),
 ("Bath1_south","box",(6.4951,6.6403,10.1237,7.0031)),
 ("Bath1_SW_chase","box",(6.4951,7.0031,7.1483,7.4023)),
 ("Bath1_shower","y",8.5997,7.0031,8.0917,0.1452,[]),
 ("Bath1_west","y",7.0757,7.0031,9.8697,0.1452,[(8.0554,8.9698,H_INT,"Bath1 door 36")]),
 # bedroom 1 + walk-in closet
 ("Bed1_south","x",6.0416,-0.0254,6.35,0.1814,[(5.2179,6.1323,H_INT,"Bed1 door 36")]),
 ("Closet_south","box",(4.318,7.1483,6.35,7.4023)),
 ("Bed1_closet_west","y",4.39055,7.1483,9.8697,0.1451,[(8.0554,8.9698,H_INT,"barn 36")]),
 ("N_wall","x",9.7681,-0.0254,10.1237,0.2032,[]),
 ("NE_block","box",(9.3254,9.8697,10.1237,10.5585)),
 ("Entry","x",10.3959,10.3051,11.938,0.254,[(10.414,11.3211,H_EXT,"Entry 36x96")]),
]
def boxes():
    out=[]
    for w in WALLS:
        if w[1]=="box":
            zs=w[3] if len(w)>3 else [(0.0,3.05)]
            for z0,z1 in zs: out.append((w[0],)+tuple(w[2])+(z0,z1))
            continue
        n,ax,c,a0,a1,t,ops=w
        segs=[];p=a0
        for s,e,h,l in sorted(ops):
            if s>p: segs.append((p,s,0.0,3.05))
            segs.append((s,e,h,3.05)); p=e
        if p<a1: segs.append((p,a1,0.0,3.05))
        for s,e,z0,z1 in segs:
            out.append((n,s,c-t/2,e,c+t/2,z0,z1) if ax=="x" else (n,c-t/2,s,c+t/2,e,z0,z1))
    return out
