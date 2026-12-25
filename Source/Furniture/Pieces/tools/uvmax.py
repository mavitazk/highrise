import bpy,sys,numpy as np,os
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0];me=o.data;u=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);u=np.abs(u.reshape(-1,2)).max(1);m=np.empty(len(me.polygons),int);me.polygons.foreach_get('material_index',m);L=np.repeat(m,[p.loop_total for p in me.polygons]);S=np.spacing(u.astype(np.float16)).astype(float)*1000
    print('UV',os.path.basename(f),{me.materials[i].name:'max %.1f m, step %.2f mm'%(u[L==i].max(),S[L==i].max()) for i in range(len(me.materials)) if (L==i).any()})
