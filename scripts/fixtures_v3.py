# --- v3 additions (2026-11-01): kitchens from U02 meshes (range+hood, sink, dishwasher, fridge) + fridge side panels like units 04-13,
# full-length soffit (UpperTop) incl. above the range, mirror strip 2 cm proud of the wall.
REF["mirror"]=(["Vanity1_Mirror","Vanity1_Mirror_Strip"],"+Y",(8.20,9.67))
REF["range"]=(["Kit_Range","Kit_Cooktop","Kit_Burner_0","Kit_Burner_1","Kit_Burner_2","Kit_Burner_3","Kit_OvenWindow","Kit_OvenHandle","Kit_Hood","Kit_HoodChimney"],"+Y",(2.45,5.97))
REF["sink"]=(["Kit_Sink","Kit_SinkBowl","Kit_Faucet","Kit_FaucetSpout"],"+Y",(1.04,5.97))
REF["dw"]=(["Kit_Dishwasher"],"+Y",(1.77,5.97))
REF["fridge"]=(["Kit_Fridge","Kit_FridgeSplit","Kit_FridgeHandle","Kit_FridgeHandle.001"],"+Y",(3.73,5.97))
def counter(F,u0,u1,sink=None,dw=None,rng=None,uppers=True,up0=None,up1=None):
    i=_n(); p="%d_Kit_"%i; B=F.box
    _mk(p+"Base",B(u0,u1,0,0.59,0.1,0.88),"Cabinet"); _mk(p+"Toekick",B(u0,u1,0,0.53,0,0.1),"Dark_Accent")
    _mk(p+"Counter",B(u0,u1,0,0.62,0.88,0.92),"Countertop"); _mk(p+"Backsplash",B(u0,u1,0,0.01,0.92,1.45),"Tile")
    if sink is not None: place_ref("sink",F,sink,"%d_Sink"%i)
    if dw is not None: place_ref("dw",F,dw+0.28,"%d_Dishwasher"%i)
    if rng is not None: place_ref("range",F,rng+0.38,"%d_Range"%i)
    if uppers:
        a0=u0 if up0 is None else up0; a1=u1 if up1 is None else up1
        segs=[(a0,a1)] if rng is None else [(a0,rng),(rng+0.76,a1)]
        for k,(a,b) in enumerate(segs):
            if b-a>0.05: _mk("%d_Upper%d"%(i,k),B(a,b,0,0.36,1.45,2.45),"Cabinet")
        _mk("%d_Kit_UpperTop"%i,B(a0,a1,0,0.36,2.45,3.05),"Wall_Paint")
    skip=[]
    if dw is not None: skip.append((dw-0.01,dw+0.61))
    if rng is not None: skip.append((rng-0.01,rng+0.77))
    n=max(1,round((u1-u0)/0.6)); k=0
    for j in range(1,n):
        u=u0+(u1-u0)*j/n
        if any(a<u<b for a,b in skip): continue
        _mk("%d_Kit_Reveal_%d"%(i,k),B(u-0.003,u+0.003,0.59,0.595,0.1,0.88),"Dark_Accent"); k+=1
def fridge(F,u0,w=0.81):
    i=_n(); p="%d_Kit_"%i; B=F.box
    place_ref("fridge",F,u0+w/2,"%d_Fridge"%i,scale_u=w/0.82)
    _mk(p+"FridgePanel_L",B(u0-0.04,u0-0.02,0,0.68,0,3.05),"Cabinet"); _mk(p+"FridgePanel_R",B(u0+w+0.02,u0+w+0.04,0,0.68,0,3.05),"Cabinet")
    _mk(p+"AboveFridge",B(u0-0.02,u0+w+0.02,0,0.66,2.1,3.05),"Cabinet")
