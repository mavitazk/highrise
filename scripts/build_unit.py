# Generic unit rebuild helpers. exec() inside Blender (headless) with the .blend open.
import bpy, bmesh, os
def fix_corners(WALLS):
    """Extend run ends that meet another run so L-corners close. Mutates WALLS in place; returns changes."""
    runs=[w for w in WALLS if w[1] in ("x","y")]
    def rect(w):
        n,ax,c,a0,a1,t,_=w
        return (a0,c-t/2,a1,c+t/2) if ax=="x" else (c-t/2,a0,c+t/2,a1)
    def pt(w,a):
        return (a,w[2]) if w[1]=="x" else (w[2],a)
    changes=[]
    for i,w in enumerate(WALLS):
        if w[1] not in ("x","y"): continue
        n,ax,c,a0,a1,t,ops=w
        new=[a0,a1]
        for k,a in enumerate((a0,a1)):
            px,py=pt(w,a)
            for o in runs:
                if o is w or o[1]==ax: continue
                x0,y0,x1,y1=rect(o)
                if x0-1e-6<=px<=x1+1e-6 and y0-1e-6<=py<=y1+1e-6:
                    # perpendicular wall at this end: extend to its far face
                    ext=o[5]/2-abs((px if ax=="x" else py)-o[2])
                    if ext>1e-4:
                        new[k]= a-ext if k==0 else a+ext
        if new!=[a0,a1]:
            WALLS[i]=(n,ax,c,new[0],new[1],t,ops); changes.append((n,round(a0,3),round(a1,3),round(new[0],3),round(new[1],3)))
    return changes
def build_walls(U, wallfile):
    ns={}; exec(open(wallfile).read(),ns); fix_corners(ns["WALLS"]); BX=ns["boxes"]()
    tmp=bpy.data.collections.new("_tmpbox"); bpy.context.scene.collection.children.link(tmp)
    ops=bpy.data.collections.new("_ops"); bpy.context.scene.collection.children.link(ops)
    objs=[]
    for i,(n,x0,y0,x1,y1,z0,z1) in enumerate(BX):
        me=bpy.data.meshes.new("_b%d"%i); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
        for v in bm.verts:
            v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
        bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new("_b%d"%i,me); (tmp if i==0 else ops).objects.link(o); objs.append(o)
    m=objs[0].modifiers.new("U","BOOLEAN"); m.operation="UNION"; m.operand_type="COLLECTION"; m.collection=ops; m.solver="EXACT"
    dg=bpy.context.evaluated_depsgraph_get()
    newme=bpy.data.meshes.new_from_object(objs[0].evaluated_get(dg))
    bm=bmesh.new(); bm.from_mesh(newme)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.0005)
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=0.0005)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method="BEAUTY",ngon_method="BEAUTY")
    loose=[e for e in bm.edges if not e.link_faces]
    bmesh.ops.delete(bm,geom=loose,context="EDGES")
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context="VERTS")
    nonman=sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(newme); bm.free()
    w=bpy.data.objects["%s_Walls_Wall_Paint"%U]; mat=w.data.materials[0]
    newme.materials.clear(); newme.materials.append(mat); newme.name="%s_Walls_Wall_Paint_clean"%U
    w.data=newme
    for o in objs: bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp); bpy.data.collections.remove(ops)
    return nonman
def rebuild_frames(bounds, doors):
    """bounds=(xmin,ymin,xmax,ymax) of the unit; doors=[(axis,c,halfthick,s,e,H)]"""
    o=bpy.data.objects["DoorFrames"]; mw=o.matrix_world
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen=set(); kill=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; isl=[]
        while st:
            x=st.pop()
            if x.index in seen: continue
            seen.add(x.index); isl.append(x)
            for e in x.link_edges: st.append(e.other_vert(x))
        xs=[(mw@p.co).x for p in isl]; ys=[(mw@p.co).y for p in isl]
        if bounds[0]<min(xs)<bounds[2] and bounds[1]<min(ys)<bounds[3]: kill+=isl
    bmesh.ops.delete(bm,geom=kill,context="VERTS")
    def box(x0,y0,z0,x1,y1,z1):
        r=bmesh.ops.create_cube(bm,size=1.0)
        for v in r["verts"]:
            v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
    L=0.015; C=0.055
    for ax,c,h,s,e,H in doors:
        parts=[(s,s+L,-h,h,0,H),(e-L,e,-h,h,0,H),(s,e,-h,h,H-L,H)]
        for side in (-1,1):
            f0,f1=(h,h+L) if side>0 else (-h-L,-h)
            parts+=[(s-C,s+L,f0,f1,0,H-L),(e-L,e+C,f0,f1,0,H-L),(s-C,e+C,f0,f1,H-L,H+C)]
        for a0,a1,n0,n1,z0,z1 in parts:
            if ax=="x": box(a0,c+n0,z0,a1,c+n1,z1)
            else: box(c+n0,a0,z0,c+n1,a1,z1)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.material_index=0
    return len(kill)//8
def export(objs,path):
    col=bpy.data.collections.new("ExportShell"); bpy.context.scene.collection.children.link(col)
    for o in objs: col.objects.link(o)
    bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children["ExportShell"]
    bpy.ops.export_scene.fbx(filepath=path,use_active_collection=True,mesh_smooth_type="FACE")
    bpy.data.collections.remove(col)
def export_unit(U,ver):
    objs=list(bpy.data.collections["%s_Shell"%U].objects)+[o for o in bpy.data.collections["%s_Fixtures"%U].objects if "_Strip" not in o.name]
    export(objs,r"C:\Claude\Blender\unreal_export\Unit_%s_Shell_v%d.fbx"%(U,ver))
