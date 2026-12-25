"""City meshes -> work/*.npz (vertices in city metres, triangles). Reads C:/Claude/Blender only. blender -b --factory-startup -P dump.py -- name"""
import bpy,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__))
for f in sys.argv[sys.argv.index('--')+1:]:
    src='C:/Claude/Blender/unreal_export/' if not f.startswith('SM_') else D+'/fbx-first/'
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=src+f+'.fbx');V=[];T=[];M=[];k=0
    for o in bpy.context.selected_objects:
        m=o.data;m.transform(o.matrix_world);m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);a=np.empty(len(m.loop_triangles),'i');m.loop_triangles.foreach_get('material_index',a)
        V.append(v.reshape(-1,3));T.append(t.reshape(-1,3)+k);M.append(a);k+=len(m.vertices);names=[x.name for x in m.materials]
    np.savez(D+'/work/'+f+'.npz',v=np.concatenate(V),t=np.concatenate(T),m=np.concatenate(M));print('OUT',f,k,sum(map(len,T)),names)
