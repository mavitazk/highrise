"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only L04 pieces and checks that every other actor is left exactly as it was."""
import sys,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';_s=importlib.util.spec_from_file_location('u03_stages',R+'Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
sys.path.insert(0,R+'Source/Units/shared');C=json.load(open(R+'Source/Units/shared/L04.json'))
B=base.B;F=C['assets'];base.Z=31.;base.own=lambda n:n.startswith(tuple(C['own'])) or n=='View_Shade_L04'
SH={'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'}
def put(M,n,v='',**k):M.mesh('Unit_L04_'+n,F+'SM_B_L04_'+n+v,like='Unit_L04_Shell',**k)
def shared(M,n,m,loc,yaw):M.mesh('Unit_L04_'+n,B+m,'auto',loc,yaw,like='Unit_L04_Shell')
def shell(M,v):M.mesh('Unit_L04_Shell',F+'SM_L04_Shell_v%d'%v,SH)
def to(M,n,x,y):a=M.get(n);l=a.get_actor_location();a.set_actor_location(u.Vector(x,y,l.z),False,True)
def s1(M):                                                  # v34: windows, ledge, ceilings, doors, barn track, floor and wall colours, window tint
 shell(M,1)
 for n in('Windows','Ledge','Drops','BarnTrack'):put(M,n)
 M.mesh('L04_DoorFrames',F+'SM_B_L04_DoorFrames',like='Unit_L04_Shell');M.mesh('Unit_L04_Ceiling','/Game/Building/SM_Unit_04_Ceiling',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for i in(0,1,2,4,5):M.leaf('L04_Door%d'%i,'SM_B_LeafWhite')
 M.leaf('L04_Door3','SM_B_LeafEntry');M.leaf('L04_BarnDoor','SM_B_LeafSlide')
 for k,z in(('10',274),('13',257),('16',257),('17',257)):M.shift('L04_CanTrim_'+k,z=z);M.shift('L04_Can_'+k,z=z-2.5)
 import tint;M.made+=tint.tint(C)
def s2(M):                                                  # v35: kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(1011.4,-2226.4),180)
 shared(M,'Faucet','SM_B_Faucet2',(297.6,-1868.),90)
 for k in'012':M.shift('L04_UnderCab_'+k,z=151.)
def s3(M):                                                  # v36: bathroom, laundry
 shell(M,3)
 for n in('BathVanity','Mirrors','Shower','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('L04_MirrorStrips',F+'SM_B_L04_MirrorStrips',like='Unit_L04_Shell');shared(M,'BathToilet','SM_B_Bath1_Toilet3',(-85.8,-1351.3),0);to(M,'L04_5_Vanity1_MirrorLight',763.1,-2312.9)
def s4(M):put(M,'Trim');put(M,'Closet')                    # v37: baseboards, closets
def s5(M):                                                  # v38: disc lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('L04_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 put(M,'Fittings')
# U02's updated furniture (v39): the owner's places kept, except FIT = (dx, dy, turn or None) where the updated model is bigger. Units/fit.py reads these two lines
FIT={'BR1-02':(0,-23,None),'BR1-04':(8,8,None),'BR1-06':(0,-6,None),'LIV-01':(0,-4,None),'LIV-11':(0,-4,None),'KIT-01':(24,-74,0.),'KIT-02':(86,-29,0.),'ENT-01':(-935,360,90.)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',180.),'DeskShelf':('OFF-01',-90.,(-49.5,-2.9)),'BedVase':('BR1-05',0.,(35,-9))}
def s6(M):import furnish;furnish.furnish(M,'L04',FIT,ON,C['lamp'])
base.STAGES=[s1,s2,s3,s4,s5,s6]
#MORE
def apply(n,first=1):base.apply(n,first)
