import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=A[0]);o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
m=o.data;m.calc_loop_triangles();V=np.array([o.matrix_world@v.co for v in m.vertices])/.0254;T=np.array([t.vertices[:] for t in m.loop_triangles]);MI=np.array([t.material_index for t in m.loop_triangles]);n=[s.name.split('.')[0] for s in m.materials]
P=V[T];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;r=np.random.default_rng(1);k=r.choice(len(T),160000,p=ar/ar.sum());u=r.random((160000,2));f=u.sum(1)>1;u[f]=1-u[f];S=P[k,0]+(P[k,1]-P[k,0])*u[:,:1]+(P[k,2]-P[k,0])*u[:,1:]
np.savez(A[1],S=S,M=np.array(n)[MI[k]])
