import bpy,sys
a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.read_factory_settings(use_empty=True)
for f in a[:-1]:bpy.ops.import_scene.fbx(filepath=f)
o=[o for o in bpy.context.scene.objects if o.type=='MESH']
for x in o:x.select_set(True)
bpy.context.view_layer.objects.active=o[0];bpy.ops.object.transform_apply();bpy.ops.object.join();bpy.ops.export_scene.fbx(filepath=a[-1],use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE')
