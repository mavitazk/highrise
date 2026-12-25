import bpy,sys,bmesh
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-6);seen=set()
    for f0 in b.faces:
        if f0 in seen:continue
        st=[f0];seen.add(f0);vol=0;P=[]
        while st:
            g=st.pop();v=[x.co for x in g.verts];P+=v;vol+=sum(v[0].dot(v[i].cross(v[i+1])) for i in range(1,len(v)-1))
            for e in g.edges:
                for q in e.link_faces:
                    if q not in seen:seen.add(q);st.append(q)
        if vol<0:print('NEG',f.split('/')[-1],me.materials[f0.material_index].name,round(vol*1e6/6,2),[(round(min(p[k] for p in P)/.0254,1),round(max(p[k] for p in P)/.0254,1)) for k in range(3)])
