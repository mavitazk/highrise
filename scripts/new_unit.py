# Create a new unit's collections + shell objects (floor, ceiling, facade) like existing units. exec() in Blender.
import bpy, bmesh
def _mesh_from_boxes(name, bxs, mat):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    for x0,y0,z0,x1,y1,z1 in bxs:
        r=bmesh.ops.create_cube(bm,size=1.0)
        for v in r["verts"]:
            v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
    bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials[mat]); return me
def _obj(name, bxs, mat, col):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    o=bpy.data.objects.new(name,_mesh_from_boxes(name,bxs,mat)); col.objects.link(o); return o
def _col(name,parent):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); parent.children.link(c)
    return c
def facade(GLASS, mull=1.05):
    """GLASS=[(axis,plane,inward,[(a0,a1),..])]; axis 'x' = plane is x=const. Returns dict mat->boxes."""
    K=0.204; G=0.013; F=0.033; out={"Wall_Paint":[],"Window_Frame":[],"Glass":[]}
    for ax,pl,inw,runs in GLASS:
        def B(a0,a1,n0,n1,z0,z1,m):
            n0,n1=sorted((pl+inw*n0,pl+inw*n1))
            out[m].append((n0,a0,z0,n1,a1,z1) if ax=="x" else (a0,n0,z0,a1,n1,z1))
        for a0,a1 in runs:
            B(a0,a1,0,K,0,0.53,"Wall_Paint"); B(a0,a1,0,K,2.49,3.05,"Wall_Paint")
            B(a0,a1,-G,G,0.56,2.49,"Glass")
            B(a0,a1,0,K,0.53,0.56,"Window_Frame"); B(a0,a1,-F,F,0.56,0.61,"Window_Frame"); B(a0,a1,-F,F,2.44,2.49,"Window_Frame")
            n=max(1,round((a1-a0)/mull))
            for i in range(n+1):
                m=a0+(a1-a0)*i/n; B(max(a0,m-0.03),min(a1,m+0.03),-F,F,0.56,2.49,"Window_Frame")
    return out
def create_unit(U, bounds, GLASS):
    """bounds=(x0,y0,x1,y1) floor/ceiling rectangle."""
    root=bpy.context.scene.collection
    uc=_col("Unit_%s"%U,root); sh=_col("%s_Shell"%U,uc); ce=_col("%s_Ceiling"%U,uc)
    _col("%s_Fixtures"%U,uc); _col("%s_Doors"%U,uc)
    rects=[bounds] if isinstance(bounds[0],(int,float)) else list(bounds)
    _obj("%s_Floor_Floor_Wood"%U,[(a,b,-0.02,c,e,0) for a,b,c,e in rects],"Floor_Wood",sh)
    _obj("%s_Ceiling_Ceiling"%U,[(a,b,3.05,c,e,3.3) for a,b,c,e in rects],"Ceiling",ce)
    x0,y0=rects[0][0],rects[0][1]
    f=facade(GLASS)
    _obj("%s_Knee_Wall_Paint"%U,f["Wall_Paint"],"Wall_Paint",sh)
    _obj("%s_Frames_Window_Frame"%U,f["Window_Frame"],"Window_Frame",sh)
    _obj("%s_Glass_Glass"%U,f["Glass"],"Glass",sh)
    w=bpy.data.objects.get("%s_Walls_Wall_Paint"%U)
    if not w: w=_obj("%s_Walls_Wall_Paint"%U,[(x0,y0,0,x0+.1,y0+.1,.1)],"Wall_Paint",sh)
    return uc
