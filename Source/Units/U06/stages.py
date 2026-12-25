"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only U06 pieces and checks that every other actor is left exactly as it was."""
import sys,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';_s=importlib.util.spec_from_file_location('u03_stages',R+'Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
sys.path.insert(0,R+'Source/Units/shared');UN='U06';C=json.load(open(R+'Source/Units/shared/%s.json'%UN));H='Unit_%s_'%UN;SHL=C['shell']
B=base.B;F=C['assets'];base.Z=float(C['z']);base.own=lambda n:n.startswith(tuple(C['own'])) or n=='View_Shade_'+UN
SH={'Floor_Wood':B+'S_U02_Floor','Wall_Paint':B+'S_U02_Putty'}
def put(M,n,v='',**k):M.mesh(H+n,F+'SM_B_%s_'%UN+n+v,like=SHL,**k)
def shared(M,n,m,loc,yaw):M.mesh(H+n,B+m,'auto',loc,yaw,like=SHL)
def shell(M,v):M.mesh(SHL,F+'SM_%s_Shell_v%d'%(UN,v),SH)
def to(M,n,x,y,z=None):a=M.get(n);l=a.get_actor_location();a.set_actor_location(u.Vector(x,y,l.z if z is None else base.Z+z),False,True)
def twin(M,src,n,x,y,z=None,on=None):                             # a second light like an existing one
 o=M.get(src);a=M.S.duplicate_actor(o,o.get_world(),u.Vector());a.set_actor_label(n);a.set_folder_path(o.get_folder_path());M.by[n]=a;M.made.append(n)
 if on:a.detach_from_actor(*[u.DetachmentRule.KEEP_WORLD]*3)
 to(M,n,x,y,z)
 if on:a.attach_to_actor(M.get(on),'',*[u.AttachmentRule.KEEP_WORLD]*3,False)
def ceil(M,k,z):M.shift('U06_CanTrim_'+k,z=z);M.shift('U06_Can_'+k,z=z-2.5)
def s1(M):                                                  # windows, ledge, ceilings, doors, barn track, floor and wall colours, window tint
 shell(M,1)
 for n in('Windows','Ledge','Drops','BarnTrack'):put(M,n)
 M.mesh('U06_DoorFrames',F+'SM_B_U06_DoorFrames',like=SHL);M.mesh('Unit_U06_Ceiling','/Game/Building/SM_Unit_U06_Ceiling_v1',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for n in('Bath','Bed','Linen','Powder'):M.leaf('U06_Door_'+n,'SM_B_LeafWhite')
 M.leaf('U06_Door_Entry','SM_B_LeafEntry');M.leaf('U06_Barn_Closet','SM_B_LeafSlide')
 M.copy('U06_Door_Linen','U06_Door_WD',(1476.,-2902.6),180,-90.);M.get('U06_Door_WD').set_editor_property('ClosedYaw',-180.);M.leaf('U06_Door_WD','SM_B_LeafWhite',.782)            # laundry door of the floor plan: the old unit had an open hole
 ceil(M,'09',274);[ceil(M,k,257) for k in('13','14','15','18')]
 for n in('U06_CanTrim_17','U06_Can_17'):to(M,n,1404.8,-2958)                                                          # it hung in the new wall of the laundry closet
 import tint;M.made+=tint.tint(C)
def s2(M):                                                  # kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(994.9,-3481.2),90)
 shared(M,'Faucet','SM_B_Faucet2',(1568.7,-3702.7),180)
 for k in'123':M.shift('U06_UnderCab_'+k,z=151.)
 to(M,'U06_UnderCab_3',1456,-3136.2);M.get('U06_UnderCab_3').get_component_by_class(u.RectLightComponent).set_editor_property('source_height',194.)      # 213 cm: it stuck out of the pantry's side
def s3(M):                                                  # bathrooms, laundry
 shell(M,3)
 for n in('BathVanity','PowderVanity','Mirrors','Shower','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('U06_MirrorStrips',F+'SM_B_U06_MirrorStrips',like=SHL);shared(M,'BathToilet','SM_B_Bath1_Toilet3',(906.3,-3829.5),90);shared(M,'PowderToilet','SM_B_Bath1_Toilet3',(2514.8,-3778.5),180)
 to(M,'U06_Mirror_1',1868.2,-3017.5);to(M,'U06_Mirror_2',1547.5,-3080.3)
def s4(M):put(M,'Trim');put(M,'Closet')                    # baseboards, closets
def s5(M):                                                  # lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('U06_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 for n in('U06_CanTrim_08','U06_Can_08'):to(M,n,1280,-3725)
 twin(M,'U06_CanTrim_08','U06_CanTrim_19',1444,-3725);twin(M,'U06_Can_08','U06_Can_19',1444,-3725,on='U06_CanTrim_19')              # two lights by the living-room window, as in the video
 put(M,'Fittings')
# U02's updated furniture: the owner's places kept, except FIT = (dx, dy, turn or None). Units/fit.py reads these two lines
FIT={'OFF-01':(0,-60,None),'OFF-02':(0,-60,None),'OFF-07':(0,33,None),'LIV-08':(-2,212,None),'LIV-01':(-6,0,None),'BR1-02':(12,-14,None),'BR1-04':(-22,4,None),'BR1-06':(3,0,None)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',180.),'DeskShelf':('OFF-01',-90.,(-49.5,-2.9)),'BedVase':('BR1-05',0.,(35,-9))}
def s6(M):import furnish;furnish.furnish(M,UN,FIT,ON,C['lamp'])
def s7(M):                                                  # the owner's corrections, plan 1: utility panel instead of the third door, lower hallway ceiling
 for n in('Drops','Trim','Closet','Fittings'):put(M,n,'2')
 M.mesh('U06_DoorFrames',F+'SM_B_U06_DoorFrames2',like=SHL);[ceil(M,k,257) for k in('16','17')]
base.STAGES=[s1,s2,s3,s4,s5,s6,s7]
#MORE
def apply(n,first=1):base.apply(n,first)
