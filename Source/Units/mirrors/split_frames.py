"""Split the two shared door frame models into one model per doorway. Shape, places and texture coordinates stay the same."""
import bpy,json,glob,os,numpy as np
D='C:/Users/you/Documents/ChatGPT/Highrise/Source/Units/mirrors/';out={}
for path in [D+'SM_DoorFrames_Lower_v2.fbx',D+'SM_DoorFrames_Upper_v2.fbx']+sorted(glob.glob(D+'trim/*.fbx')):
    if path.endswith('_Fittings.fbx') and not path.endswith(('U02_Fittings.fbx','U05_Fittings.fbx')):continue       # only these two have closet casings in there
    f=os.path.basename(path)[:-4].replace('SM_DoorFrames_','').replace('_v2','')
    bpy.ops.wm.read_factory_settings(use_empty=True);(bpy.ops.wm.fbx_import(filepath=path,validate_meshes=False) if f.endswith('_Fittings') else bpy.ops.import_scene.fbx(filepath=path));o=[o for o in bpy.data.objects if o.type=='MESH'][0]
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data;V=np.array([v.co for v in me.vertices]);n=len(V);P=list(range(n))
    def g(i):
        while P[i]!=i:P[i]=P[P[i]];i=P[i]
        return i
    key={}
    for i,v in enumerate(V):P[g(i)]=g(key.setdefault(tuple((v*1000).round()),i))
    for e in me.edges:P[g(e.vertices[0])]=g(e.vertices[1])
    if f.endswith('_Fittings'):                              # parts that nearly touch belong together; what stays small goes into one shared model
        r=np.array([g(i) for i in range(n)]);B={k:[V[r==k].min(0),V[r==k].max(0)] for k in np.unique(r)};ch=True
        while ch:
            ch=False;K=list(B)
            for i,a_ in enumerate(K):
                for b_ in K[i+1:]:
                    if a_ in B and b_ in B and (B[a_][0]-.004<=B[b_][1]).all() and (B[b_][0]-.004<=B[a_][1]).all():B[a_]=[np.minimum(B[a_][0],B[b_][0]),np.maximum(B[a_][1],B[b_][1])];del B[b_];P[g(b_)]=g(a_);ch=True
        B={}
        r=np.array([g(i) for i in range(n)]);small=[k for k in np.unique(r) if (V[r==k].max(0)-V[r==k].min(0)).max()<.8]
        for k in small[1:]:P[g(k)]=g(small[0])
    r=np.array([g(i) for i in range(n)]);roots=sorted(np.unique(r),key=lambda k:tuple(V[r==k].mean(0).round(2)));tot=len(me.polygons);uv=[l.name for l in me.uv_layers];src=o;src.select_set(False)
    co=np.array([(*me.vertices[l.vertex_index].co,*me.corner_normals[l.index].vector) for l in me.loops]);old=co[np.lexsort(co.round(3).T)];new=[]
    names=[];cnt=0;mats=[m.name for m in me.materials]
    for j,k in enumerate(roots):
        c=src.copy();c.data=src.data.copy();bpy.context.collection.objects.link(c);import bmesh
        b=bmesh.new();b.from_mesh(c.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[v for v in b.verts if r[v.index]!=k],context='VERTS');b.to_mesh(c.data);b.free()
        nm=('SM_DoorFrame_%s_%02d' if f in('Lower','Upper') else 'SM_%s_%02d')%(f,j+1);c.name=nm;c.data.name=nm;cnt+=len(c.data.polygons);new+=[(*c.data.vertices[l.vertex_index].co,*c.data.corner_normals[l.index].vector) for l in c.data.loops];W=np.array([v.co for v in c.data.vertices])*100
        bpy.ops.object.select_all(action='DESELECT');c.select_set(True);bpy.context.view_layer.objects.active=c
        bpy.ops.export_scene.fbx(filepath=D+'fbx/%s.fbx'%nm,use_selection=True,mesh_smooth_type='FACE',use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,axis_forward='-Z',axis_up='Y')
        out[nm]=[W.min(0).round(2).tolist(),W.max(0).round(2).tolist(),len(c.data.polygons)]
    new=np.array(new);new=new[np.lexsort(new.round(3).T)];print('B',f,'shading off by',round(float(np.abs(np.sort(old.round(2),0)-np.sort(new.round(2),0)).max()),3),'frames',len(roots),'faces',tot,'->',cnt,'uv',uv,'paint',mats)
json.dump(out,open(D+'frames.json','w'),indent=0)
