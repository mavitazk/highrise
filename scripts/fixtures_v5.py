# --- v5 (2026-11-17): freestanding tub from the owner's reference diagram (63"L x 32"W x 23"H outside; 61 x 30 interior, 17" deep;
# base footprint 43.25 x 20"; floor-to-rim profile flares out). Used in U03 and U05 (the owner: both real tubs are this size).
import bpy, bmesh, math
IN=0.0254
TUB=dict(H=23*IN, top=(63*IN/2, 32*IN/2), base=(43.25*IN/2, 20*IN/2),
         itop=(61*IN/2, 30*IN/2), ibot=(40*IN/2, 16*IN/2), depth=17*IN, n=2.4, p=1.15, seg=64)   # p: 1 = straight sides; 1.15 = near-straight with a slight bulge (the owner: base-to-rim is more straight than curved)
def _ring(a,b,z,n,seg):
    pts=[]
    for i in range(seg):
        t=2*math.pi*i/seg; c,s=math.cos(t),math.sin(t)
        pts.append((a*math.copysign(abs(c)**(2/n),c), b*math.copysign(abs(s)**(2/n),s), z))
    return pts
def tub_mesh(name):
    T=TUB; H=T['H']; seg=T['seg']; n=T['n']; p=T['p']
    f=lambda u: 1-(1-u)**p
    bm=bmesh.new(); rings=[]
    # outer wall, floor -> rim
    for k in range(13):
        u=k/12; a=T['base'][0]+(T['top'][0]-T['base'][0])*f(u); b=T['base'][1]+(T['top'][1]-T['base'][1])*f(u)
        rings.append([bm.verts.new(v) for v in _ring(a,b,u*H,n,seg)])
    # inner wall, rim -> bowl bottom
    zb=H-T['depth']
    for k in range(10,-1,-1):
        u=k/10; a=T['ibot'][0]+(T['itop'][0]-T['ibot'][0])*f(u); b=T['ibot'][1]+(T['itop'][1]-T['ibot'][1])*f(u)
        rings.append([bm.verts.new(v) for v in _ring(a,b,zb+u*(H-zb),n,seg)])
    for r0,r1 in zip(rings[:-1],rings[1:]):
        for i in range(seg):
            j=(i+1)%seg; bm.faces.new((r0[i],r0[j],r1[j],r1[i]))
    c0=bm.verts.new((0,0,0)); c1=bm.verts.new((0,0,zb))
    for i in range(seg):
        j=(i+1)%seg
        bm.faces.new((rings[0][j],rings[0][i],c0)); bm.faces.new((rings[-1][i],rings[-1][j],c1))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth=True
    return me
def freestanding_tub(col,prefix,cx,cy,yaw_deg=0.0):
    """Tub + drain centred at (cx,cy), long axis along +X rotated by yaw_deg. Objects <prefix>_Tub / <prefix>_TubDrain in col."""
    for nm in (prefix+"_Tub",prefix+"_TubDrain",prefix+"_TubWater"):
        o=bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o)
    me=tub_mesh(prefix+"_Tub"); me.materials.append(bpy.data.materials["Porcelain"])
    o=bpy.data.objects.new(prefix+"_Tub",me); o.location=(cx,cy,0); o.rotation_euler=(0,0,math.radians(yaw_deg)); col.objects.link(o)
    dm=bpy.data.meshes.new(prefix+"_TubDrain"); bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=0.035,radius2=0.035,depth=0.004)
    for v in bm.verts: v.co.z+=TUB['H']-TUB['depth']+0.002
    bm.to_mesh(dm); bm.free(); dm.materials.append(bpy.data.materials["Appliance_Steel"])
    d=bpy.data.objects.new(prefix+"_TubDrain",dm); d.location=(cx,cy,0); col.objects.link(d)
    return o
