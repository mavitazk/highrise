"""What each stage changes on the map, on top of the stage before it. Uses U03/stages.py for the work; touches only U05 pieces and checks that every other actor is left exactly as it was."""
import sys,json,importlib.util
R='C:/Users/you/Documents/ChatGPT/Highrise/';_s=importlib.util.spec_from_file_location('u03_stages',R+'Source/Units/U03/stages.py');base=importlib.util.module_from_spec(_s);_s.loader.exec_module(base)
import unreal as u
sys.path.insert(0,R+'Source/Units/shared');UN='U05';C=json.load(open(R+'Source/Units/shared/%s.json'%UN));H='Unit_%s_'%UN;SHL=C['shell']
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
def s1(M):                                                  # windows, ledge, ceilings, doors, floor and wall colours, window tint
 shell(M,1)
 for n in('Windows','Ledge','Drops'):put(M,n)
 M.mesh('U05_DoorFrames',F+'SM_B_U05_DoorFrames',like=SHL);M.mesh('Unit_U05_Ceiling','/Game/Building/SM_Unit_U05_Ceiling_v1',{'Ceiling':'/Game/Unit/Materials/M_Ceiling_Paint'})
 for n in('MBath','MBed','MCloset','Bath2','Bed2','Closet2'):M.leaf('U05_Door_'+n,'SM_B_LeafWhite')
 M.leaf('U05_Door_Entry','SM_B_LeafEntry')
 door2(M,'U05_Door_MCloset','U05_Door_Laundry_L',687.4,-2788,0,-90,'SM_B_LeafWhite',.85);door2(M,'U05_Door_MCloset','U05_Door_Laundry_R',857.2,-2788,-180,-90,'SM_B_LeafWhite',.85)   # double doors of the video instead of the two folding doors
 M.drop('U05_Laundry_BifoldA');M.drop('U05_Laundry_BifoldB')
 door2(M,'U05_Door_Linen','U05_Door_Linen',678.9,-3188.7,90,0,'SM_B_LeafFoldPull',.466);door2(M,'U05_Door_Linen','U05_Door_Linen_S',678.9,-3095.3,-90,0,'SM_B_LeafFoldPull',.466)   # coat closet: two narrow doors in the old opening (its frame is shared)
 ceil(M,'13',274);ceil(M,'27',274);[ceil(M,k,257) for k in('17','18','19','21','22','28')]
 import tint;M.made+=tint.tint(C)
def s2(M):                                                  # kitchen and island
 shell(M,2)
 for n in('KitCab','Fridge','Island'):put(M,n)
 for n,m in(('Range','SM_B_Range3'),('Hood','SM_B_Hood3')):shared(M,n,m,(200.6,-3824.2),90)
 shared(M,'Faucet','SM_B_Faucet2',(200.6,-3827.5),90)
 to(M,'U05_UnderCab_1',767,-3518.6,151);to(M,'U05_UnderCab_2',767,-3714.,151)
 for k,L in(('1',38.),('2',186.)):M.get('U05_UnderCab_'+k).get_component_by_class(u.RectLightComponent).set_editor_property('source_height',L)
def s3(M):                                                  # bathrooms, laundry
 shell(M,3)
 for n in('BathVanity','Bath2Vanity','Mirrors','Shower','Tub','BathFloors','BathSmall','Laundry'):put(M,n)
 M.mesh('U05_MirrorStrips',F+'SM_B_U05_MirrorStrips',like=SHL);shared(M,'BathToilet','SM_B_Bath1_Toilet3',(-585.5,-2262.2),0);shared(M,'Bath2Toilet','SM_B_Bath1_Toilet3',(2083.3,-3932.3),180)
 to(M,'U05_Mirror_1',236.5,-3224.1);to(M,'U05_Mirror_2',973.6,-2970.4)
def s4(M):put(M,'Trim');put(M,'Closet')                    # baseboards, closets
def s5(M):                                                  # lights, wall and ceiling fittings
 for n in[k for k in M.by if k.startswith('U05_CanTrim_')]:M.mesh(n,B+'SM_B_DiscLight','auto')
 put(M,'Fittings')
# U02's updated furniture: the owner's places kept, except FIT = (dx, dy, turn or None). Units/fit.py reads these two lines
FIT={'LIV-06':(9,9,None),'BR1-04':(0,9,None),'BR1-09':(0,-2,None),'BA1-01':(0,-7,None),'BA1-02':(0,-7,None)}
ON={'Textiles':('LIV-01',0.),'OttomanThrow':('LIV-06',180.),'DeskShelf':('OFF-01',-90.,(-49.5,-2.9)),'BedVase':('BR1-05',0.,(-9,-38))}
def s6(M):import furnish;furnish.furnish(M,UN,FIT,ON,C['lamp'])
def s7(M):                                                  # the owner's corrections, plan 1: wider coat closet, empty second closet, utility panel beside the entry
 shell(M,7)
 for n in('Drops','Trim','Closet','Fittings'):put(M,n,'2')
 M.mesh('U05_DoorFrames',F+'SM_B_U05_DoorFrames2',like=SHL)
 for n,y,k in(('U05_Door_Linen',-3213.,90.),('U05_Door_Linen_S',-3062.,-90.)):     # looked up afresh at every step: a change rebuilds the door and drops the old reference, which had left one leaf of v45 to v84 at full width
  to(M,n,678.9,y);a=M.get(n);a.set_editor_property('ClosedYaw',k);a.set_editor_property('OpenYaw',0.)
  leaf=lambda:next(c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()=='Leaf')
  leaf().set_editor_property('override_materials',[]);leaf().set_editor_property('static_mesh',base.A.load_asset(B+'SM_B_LeafWhite'));base.w.paint(leaf(),'auto')
  v=leaf().get_editor_property('relative_scale3d');leaf().set_editor_property('relative_scale3d',u.Vector(.755,v.y,v.z))
  c=leaf();z=(c.static_mesh.get_name(),round(c.get_editor_property('relative_scale3d').x,3),a.get_editor_property('ClosedYaw'),a.get_editor_property('OpenYaw'),[m.get_name() if m else None for m in c.get_materials()]);print('B',n,z);assert z[:4]==('SM_B_LeafWhite',.755,k,0.) and all(z[4]),(n,z)
 old=base.own;base.own=lambda n:old(n) or n=='DoorFrames_Upper'       # the shared frames lose only this closet's old frame (the owner's yes)
 c=M.get('DoorFrames_Upper').static_mesh_component;assert c.static_mesh.get_name()=='SM_DoorFrames_Upper_v1';c.set_static_mesh(base.A.load_asset(F+'SM_DoorFrames_Upper_v2'))
base.STAGES=[s1,s2,s3,s4,s5,s6,s7]
#MORE
def apply(n,first=1):base.apply(n,first)
