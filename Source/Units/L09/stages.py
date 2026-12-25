"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only L09 pieces and checks that every other actor is left exactly as it was."""
import sys,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';_s=importlib.util.spec_from_file_location('u03_stages',R+'Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
sys.path.insert(0,R+'Source/Units/shared');UN='L09';C=json.load(open(R+'Source/Units/shared/%s.json'%UN));H='Unit_%s_'%UN;SHL=C['shell']
B=base.B;F=C['assets'];base.Z=float(C['z']);base.own=lambda n:n.startswith(tuple(C['own'])) or n.startswith('View_Shade_'+UN)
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
def ceil(M,k,z):M.shift(UN+'_CanTrim_'+k,z=z);M.shift(UN+'_Can_'+k,z=z-2.5)
def door2(M,src,n,x,y,closed,opened,leaf,scale):          # a door like an existing one, somewhere else
 if src!=n:M.copy(src,n,(x,y),closed,opened)
 else:to(M,n,x,y)
 a=M.get(n);a.set_editor_property('ClosedYaw',float(closed));a.set_editor_property('OpenYaw',float(opened));M.leaf(n,leaf,scale)
def s1(M):                                                  # windows, ledge, ceilings, doors, barn track, floor and wall colours, window tint
 shell(M,1)
 for n in('Windows','Ledge','Drops','BarnTrack'):put(M,n)
 M.mesh('L09_DoorFrames',F+'SM_B_L09_DoorFrames',like=SHL);M.mesh('Unit_L09_Ceiling','/Game/Building/SM_Unit_09_Ceiling',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for i in(0,1,2,3,5):M.leaf('L09_Door%d'%i,'SM_B_LeafWhite')
 M.leaf('L09_Door4','SM_B_LeafEntry');M.leaf('L09_BarnDoor','SM_B_LeafSlide')
 [ceil(M,k,257) for k in('02','20','21','22')]
 import tint;M.made+=tint.tint(C)
def s2(M):                                                  # kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(3889.4,-2921.),-90)
 shared(M,'Faucet','SM_B_Faucet2',(3889.4,-3201.),-90)
 for k,y,L in(('1',-3107.,38.),('0',-3302.4,186.)):to(M,'L09_UnderCab_'+k,3329.7,y,151);M.get('L09_UnderCab_'+k).get_component_by_class(u.RectLightComponent).set_editor_property('source_height',L)
def s3(M):                                                  # bathrooms, laundry
 shell(M,3)
 for n in('BathVanity','PowderVanity','Mirrors','Shower','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('L09_MirrorStrips',F+'SM_B_L09_MirrorStrips',like=SHL);shared(M,'BathToilet','SM_B_Bath1_Toilet3',(3972.2,-2068.5),-90);shared(M,'PowderToilet','SM_B_Bath1_Toilet3',(4073.2,-1958.9),-90)
 to(M,'L09_4_Vanity1_MirrorLight',3014.9,-3169.);to(M,'L09_8_Vanity2_MirrorLight',3347.7,-2912.9)
def s4(M):put(M,'Trim');put(M,'Closet')                    # baseboards, closets
def s5(M):                                                  # lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('L09_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 put(M,'Fittings')
# U02's updated furniture: the owner's places kept, except FIT = (dx, dy, turn or None). Units/fit.py reads these two lines
FIT={'BR1-02':(-24,0,None),'BR1-03':(0,9,None),'BR1-04':(-18,-12,None),'BR1-06':(-6,0,None),'BR1-09':(2,0,None),'OFF-03':(-5,-6,None),'OFF-04':(0,4,None),'LIV-09':(0,4,None),'LIV-07':(-4,3,None),'LIV-01':(-6,0,None),'LIV-06':(9,9,None),'LIV-11':(-16,0,None),'KIT-01':(6,0,None),'KIT-02':(6,0,None),'BA1-01':(-3,0,None),'OFF-05':(0,-3,None),'OFF-01':(26,55,90.),'OFF-02':(-9,32,270.),'LIV-12':(155,170,None)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',180.),'DeskShelf':('OFF-01',-90.,(-49.5,-2.9)),'BedVase':('BR1-05',180.,(-31,2))}
def s6(M):import furnish;furnish.furnish(M,UN,FIT,ON,C['lamp'])
def s7(M):                                                  # the owner's corrections, plan 1: lower hallway ceiling
 for n in('Drops','Fittings'):put(M,n,'2')
 [ceil(M,k,257) for k in('00','01')]
base.STAGES=[s1,s2,s3,s4,s5,s6,s7]
#MORE
def apply(n,first=1):base.apply(n,first)
