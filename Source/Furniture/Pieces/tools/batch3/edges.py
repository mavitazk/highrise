import bpy,bmesh,sys,collections
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=sys.argv[-1]);o=bpy.context.selected_objects[0];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-6);c=collections.Counter()
for e in b.edges:
    if len(e.link_faces)!=2:m=(e.verts[0].co+e.verts[1].co)/2/.0254;c[(len(e.link_faces),round(m.x/4)*4,round(m.y/4)*4,round(m.z/2)*2)]+=1
print('EDGES',sum(c.values()),c.most_common(14))
