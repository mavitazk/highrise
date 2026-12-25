"""work/new_Terrain.npz -> fbx/SM_Ext_Terrain.fbx (materials City_Ground, City_Sound). blender -b --factory-startup -P fbxterrain.py"""
import bpy,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.read_factory_settings(use_empty=True);Z=np.load(D+'/work/new_Terrain.npz');v,t,mi=Z['v'],Z['t'].astype('i'),Z['m'].astype('i');k=len(t)
m=bpy.data.meshes.new('SM_Ext_Terrain');m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype('f').ravel());m.loops.add(3*k);m.loops.foreach_set('vertex_index',t.ravel());m.polygons.add(k);m.polygons.foreach_set('loop_start',np.arange(0,3*k,3,dtype='i'))
for n in('City_Ground','City_Sound'):m.materials.append(bpy.data.materials.new(n))
m.polygons.foreach_set('material_index',mi);m.polygons.foreach_set('use_smooth',np.zeros(k,bool));m.uv_layers.new(name='u0').data.foreach_set('uv',(v[t.ravel()][:,:2]/1000).astype('f').ravel());m.update()
o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=D+'/fbx/SM_Ext_Terrain.fbx',use_selection=True,mesh_smooth_type='FACE',apply_unit_scale=True,bake_anim=False);print('OUT Terrain',len(v),k)
