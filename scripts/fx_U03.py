# Unit U03 fixtures v2 (2026-11-17): west facade slot between U02 and U05. Positions from plan px via the wall file's X()/Y().
# Needs fixtures.py + fixtures_v2/v3/v4/v5 exec'd first, and W = namespace of uU03_clean_walls.py.
import bmesh
X=W['X']; Y=W['Y']
begin("U03")
# --- kitchen: sink run on the south party wall, range/fridge run on the coat-closet wall, island, tall pantry, tall cabinet
FS=Frame("-Y",0,Y(1447))
counter(FS,X(742),X(1111),sink=X(905),dw=X(768))
pantry(FS,X(682),X(742))
FK=Frame("+X",X(1111),0)
fr0=Y(1042.5)-0.405
counter(FK,Y(1447)+0.622,fr0-0.04,rng=Y(1300))
fridge(FK,fr0,0.81)
pantry(FK,fr0+0.85,Y(898))          # tall cabinet at the end of the run (the owner, 11-17)
island(X(688),Y(1180),X(832),Y(895))
# --- main bath: double vanity + toilet on the north party wall, shower on the corridor wall, freestanding tub
FB=Frame("+Y",0,Y(93))
vanity(FB,X(1045),X(1380),[X(1112),X(1313)]); toilet(FB,X(1500))
FC=Frame("+X",X(1571),0)
shower(FC,Y(551),Y(378),X(1571)-X(1337),Y(465),["u1"]); towelbar(FC,Y(305))
freestanding_tub(COL,"%s_%d"%(PFX,_n()),X(1172.5),Y(512.5),0)   # 63x32 reference tub (the owner, 11-17); plan oval was 1.69 x 0.83
# --- powder room, laundry (stacked), mech closet
FP=Frame("-X",X(1153),0)
vanity(FP,Y(1445),Y(1270),[Y(1357)]); toilet(FC,Y(1375))
wd(FC,Y(1205))
hvac(X(1450),Y(990),X(1535),Y(900))
# --- built-in shelf in the living-room niche under the walk-in closet: low cabinet + three open shelves (the owner, 11-17)
def builtin_shelf(F,u0,u1,depth,shelves=(1.45,1.80,2.15)):
    i=_n(); p="%d_BuiltIn_"%i; B=F.box
    _mk(p+"Toekick",B(u0+0.01,u1-0.01,0,depth-0.06,0,0.1),"Dark_Accent")
    _mk(p+"Base",B(u0,u1,0,depth-0.03,0.1,0.86),"Cabinet")
    _mk(p+"Top",B(u0,u1,0,depth,0.86,0.9),"Countertop")
    n=max(1,round((u1-u0)/0.6))
    for j in range(1,n):
        u=u0+(u1-u0)*j/n; _mk(p+"Reveal_%d"%j,B(u-0.003,u+0.003,depth-0.03,depth-0.025,0.1,0.86),"Dark_Accent")
    for k,z in enumerate(shelves): _mk(p+"Shelf%d"%k,B(u0,u1,0,0.30,z,z+0.03),"Cabinet")
builtin_shelf(Frame("+Y",0,Y(527)),X(742),X(1008),0.45)
# --- walk-in closet: shelf + rod on both long walls; coat closet shelf + rod
def closet_run(F,u0,u1):
    i=_n(); B=F.box
    _mk("%d_Closet_Shelf"%i,B(u0,u1,0,0.30,1.75,1.77),"Cabinet")
    _mk("%d_Closet_Rod"%i,B(u0,u1,0.14,0.16,1.67,1.69),"Appliance_Steel")
closet_run(Frame("+Y",0,Y(66)),X(742),X(1008))
closet_run(Frame("-Y",0,Y(503)),X(742),X(1008))
closet_run(Frame("+X",X(1153),0),Y(1227),Y(900))
