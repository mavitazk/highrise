# Hallway builder: blocks for unbuilt units, cores, floor/ceiling, closed doors. exec() in Blender after hall_layout.py.
import bpy, bmesh
def _box(bm,x0,y0,z0,x1,y1,z1,mi):
    r=bmesh.ops.create_cube(bm,size=1.0)
    for v in r["verts"]:
        v.co.x=x0 if v.co.x<0 else x1; v.co.y=y0 if v.co.y<0 else y1; v.co.z=z0 if v.co.z<0 else z1
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index=mi
def build(plate):
    P=PLATES[plate]; mats=["Concrete","Ceiling","Wall_Paint","Door","Appliance_Steel","Dark_Accent"]
    me=bpy.data.meshes.new("Hallway_"+plate); bm=bmesh.new()
    x0,y0,x1,y1=P["floor"]
    _box(bm,x0,y0,-0.02,x1,y1,-0.003,0); _box(bm,x0,y0,3.053,x1,y1,3.3,1)
    for n,(a,b,c,d) in P["blocks"]+CORE: _box(bm,a,b,-0.003,c,d,3.053,2)
    def slab(ax,plane,s,u,w,h,t,mi,cas=0.06):
        # s = outward direction (toward corridor). slab from face out by t
        n0,n1=sorted((plane,plane+s*t))
        if ax=="x": _box(bm,n0,u-w/2,0,n1,u+w/2,h,mi)
        else: _box(bm,u-w/2,n0,0,u+w/2,n1,h,mi)
        if cas:
            m0,m1=sorted((plane,plane+s*(t+0.015)))
            for (a,b,z0,z1) in [(u-w/2-cas,u-w/2,0,h+cas),(u+w/2,u+w/2+cas,0,h+cas),(u-w/2,u+w/2,h,h+cas)]:
                if ax=="x": _box(bm,m0,a,z0,m1,b,z1,mi)
                else: _box(bm,a,m0,z0,b,m1,z1,mi)
    for blk,ax,plane,u,s in P["doors"]: slab(ax,plane,s,u,0.914,2.438,0.045,3)
    for ax,plane,s,cs in ELEV:
        for u in cs:
            # two brushed-steel leaves with a dark 8 mm centre seam, plus a steel surround
            slab(ax,plane,s,u-0.2695,0.531,2.13,0.02,4,cas=0)
            slab(ax,plane,s,u+0.2695,0.531,2.13,0.02,4,cas=0)
            slab(ax,plane,s,u,0.008,2.13,0.012,5,cas=0)
            n0,n1=sorted((plane,plane+s*0.035))
            for (a,b,z0,z1) in [(u-0.535-0.08,u-0.535,0,2.21),(u+0.535,u+0.535+0.08,0,2.21),(u-0.535,u+0.535,2.13,2.21)]:
                if ax=="x": _box(bm,n0,a,z0,n1,b,z1,4)
                else: _box(bm,a,n0,z0,b,n1,z1,4)
    for ax,plane,s,u in STAIRDOORS: slab(ax,plane,s,u,0.914,2.13,0.045,3)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(bpy.data.materials[m])
    col=bpy.data.collections.get("Hallways") or bpy.data.collections.new("Hallways")
    if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
    old=bpy.data.objects.get("Hallway_"+plate)
    if old: bpy.data.objects.remove(old)
    o=bpy.data.objects.new("Hallway_"+plate,me); col.objects.link(o); return o
