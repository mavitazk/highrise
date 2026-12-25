"""A thin skin over one small wall of U02's bedroom (x 432, beside the closet), so that Unreal can store light for it. Same faces and paint as the shell, 0.5 mm in front."""
import bpy,bmesh,json
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=D+'shell_U02.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0]
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
def keep(f):
    c=f.calc_center_median()*100;n=f.normal;y=-c.y
    return me.materials[f.material_index].name=='Wall_Paint' and (abs(n.x)>.99 and abs(c.x-432)<1.5 and -970<y<-610 or abs(n.y)>.99 and abs(y+897)<1.5 and 431<c.x<460)
b=bmesh.new();b.from_mesh(me);bad=[f for f in b.faces if not keep(f)];good=[(round(f.calc_center_median().x*100,1),round(-f.calc_center_median().y*100,1),tuple(round(x,2) for x in f.normal),round(f.calc_area(),3)) for f in b.faces if keep(f)]
bmesh.ops.delete(b,geom=bad,context='FACES');N={v:v.normal.copy() for v in b.verts}
for f in b.faces:f.normal_update()
bmesh.ops.split_edges(b,edges=[e for e in b.edges if len(e.link_faces)>1 and e.calc_face_angle(0)>.5])
b.normal_update()
for v in b.verts:v.co+=v.normal*.0005
b.to_mesh(me);b.free();o.name=me.name='SM_U02_BedWallSkin';print('B faces',len(good),good[:12],[m.name for m in me.materials][:3])
bpy.ops.object.material_slot_remove_unused();bpy.ops.export_scene.fbx(filepath=D+'fbx/SM_U02_BedWallSkin.fbx',use_selection=True,mesh_smooth_type='FACE',use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,axis_forward='-Z',axis_up='Y');print('B slots',[m.name for m in me.materials])
