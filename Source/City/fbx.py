"""Step 4: work/new_*.npz -> fbx/SM_Ext_*.fbx. blender -b --factory-startup -P fbx.py -- City Low_NE ..."""
import bpy,numpy as np,os,sys
D=os.path.dirname(os.path.abspath(__file__))
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);Z=np.load(D+'/work/new_'+n+('2' if n=='City' else '')+'.npz');p=Z['p'].reshape(-1,3);v,i=np.unique((p*200).round().astype(np.int64),axis=0,return_inverse=True);i=i.ravel();t=i.reshape(-1,3)
    ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[ok].astype('i');k=len(t);m=bpy.data.meshes.new('SM_Ext_'+n);m.vertices.add(len(v));m.vertices.foreach_set('co',(v/200).astype('f').ravel());m.loops.add(3*k);m.loops.foreach_set('vertex_index',t.ravel());m.polygons.add(k);m.polygons.foreach_set('loop_start',np.arange(0,3*k,3,dtype='i'))
    for a in('u0','u1'):
        q=Z[a][ok].reshape(-1,2).copy();q[:,1]=1-q[:,1]
        if a=='u1':f=np.floor(q[:,0]+.0005);q[:,0]=f+np.clip(np.round((q[:,0]-f)*256),0,255)/256      # same number everywhere on a building, whatever the rounding
        u=m.uv_layers.new(name=a);u.data.foreach_set('uv',q.ravel())
    m.polygons.foreach_set('use_smooth',np.zeros(k,bool));m.update();m.materials.append(bpy.data.materials.new('City'));o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=D+'/fbx/SM_Ext_'+n+'.fbx',use_selection=True,mesh_smooth_type='FACE',apply_unit_scale=True,bake_anim=False);print('OUT',n,len(v),k)
