"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only L01 pieces and checks that every other actor is left exactly as it was."""
import sys,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';_s=importlib.util.spec_from_file_location('u03_stages',R+'Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
sys.path.insert(0,R+'Source/Units/shared');UN='L01';C=json.load(open(R+'Source/Units/shared/%s.json'%UN));H='Unit_%s_'%UN;SHL=C['shell']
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
def fold(M,n):                                              # folding pair: plain leaf, then the leaf with the pull. Each leaf is looked up afresh: changing one rebuilds the door and drops the other reference
 for c,m in(('Leaf','SM_B_LeafFold'),('LeafB','SM_B_LeafFoldPull')):
  q=next(q for q in M.get(n).get_components_by_class(u.StaticMeshComponent) if q.get_name()==c);q.set_editor_property('override_materials',[]);q.set_editor_property('static_mesh',base.A.load_asset(B+m))
  q=next(q for q in M.get(n).get_components_by_class(u.StaticMeshComponent) if q.get_name()==c);base.w.paint(q,'auto')
 assert [q.static_mesh.get_name() for q in M.get(n).get_components_by_class(u.StaticMeshComponent)]==['SM_B_LeafFold','SM_B_LeafFoldPull'],n
def s1(M):                                                  # windows, ledge, ceilings, doors, barn track, floor and wall colours, window tint
 shell(M,1)
 for n in('Windows','Ledge','Drops','BarnTrack'):put(M,n)
 M.mesh('L01_DoorFrames',F+'SM_B_L01_DoorFrames',like=SHL);M.mesh('Unit_L01_Ceiling','/Game/Building/SM_Unit_L01_Ceiling_v1',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for k in('Bath','Bed','Coat','Laundry','Powder'):M.leaf('L01_Door_'+k,'SM_B_LeafWhite')
 M.leaf('L01_Door_Entry','SM_B_LeafEntry');[M.leaf('L01_Barn_'+k,'SM_B_LeafSlide') for k in('Closet','Den')]
 [ceil(M,k,274) for k in('14','15','16','17')];[ceil(M,k,257) for k in('18','19','20','26','27')]
 import tint;M.made+=tint.tint(C)
def s2(M):                                                  # kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(1424.4,-927.7),90)
 shared(M,'Faucet','SM_B_Faucet2',(1778.3,-220.4),0)
 for k,x,y,L in(('1',1882.,-786.9,196.),('2',1988.1,-621.2,41.),('3',1988.1,-750.5,40.)):to(M,UN+'_UnderCab_'+k,x,y,151);M.get(UN+'_UnderCab_'+k).get_component_by_class(u.RectLightComponent).set_editor_property('source_height',L)
def s3(M):                                                  # bathrooms, laundry
 shell(M,3)
 for n in('BathVanity','PowderVanity','Mirrors','Shower','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('L01_MirrorStrips',F+'SM_B_L01_MirrorStrips',like=SHL);shared(M,'BathToilet','SM_B_Bath1_Toilet3',(1337.3,-1967.8),90);shared(M,'PowderToilet','SM_B_Bath1_Toilet3',(2460.9,-1781.8),180)
 to(M,'L01_Mirror_2',2294.6,-833.1);to(M,'L01_Mirror_1',1494.8,-1060.6)
def s4(M):put(M,'Trim');put(M,'Closet')                    # baseboards, closets
def s5(M):                                                  # lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('L01_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 put(M,'Fittings')
# U02's updated furniture: the owner's places kept, except FIT = (dx, dy, turn or None). Units/fit.py reads these two lines
FIT={'LIV-06':(-4,-4,None),'LIV-11':(0,7,None),'OFF-07':(0,-1.5,None),'ENT-01':(0,2,None),'LIV-09':(0,-9,None),'BR1-03':(0,4,None)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',180.),'DeskShelf':('OFF-01',-90.,(-49.5,-2.9)),'BedVase':('BR1-05',90.,(9,-43))}
def s6(M):import furnish;furnish.furnish(M,UN,FIT,ON,C['lamp'])
def s7(M):                                                  # the owner's corrections, plan 1: both windows, strips above them, outlets, laundry shelf
 shell(M,7)                                                 # without the two outside columns that the photos do not show
 for n in('Windows','Ledge','Drops','Island','Closet','Fittings'):put(M,n,'2')
base.STAGES=[s1,s2,s3,s4,s5,s6,s7]
#MORE
def apply(n,first=1):base.apply(n,first)
