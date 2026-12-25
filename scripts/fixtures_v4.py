# --- v4 (2026-11-01): washer/dryer from U02's meshes (round doors). side=True puts them side by side (dryer on the floor, 0.747 m along).
REF["washer"]=(["Washer","Washer_Door"],"+X",(12.831,6.8035))
REF["dryer"]=(["Dryer","Dryer_Door"],"+X",(12.831,6.8035))
def wd(F,u0,side=False):
    i=_n()
    place_ref("washer",F,u0+0.345,"%d_Washer"%i)
    ds=place_ref("dryer",F,u0+(0.747 if side else 0)+0.345,"%d_Dryer"%i)
    if side:
        for o in ds: o.location.z-=0.88
