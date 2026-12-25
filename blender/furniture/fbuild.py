
# fbuild.py - parametric furniture builders for the Apartment Visualizer
# Units: inches in, metres out. Item origin = floor centre; width along X, depth along Y, FRONT faces -Y.
import bpy, bmesh, math
IN = 0.0254

def mat(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1)
    return m

def MATS():
    return dict(
        fabric=mat("F_Fabric", (0.55, 0.53, 0.50), 0.9),
        fabric_dk=mat("F_FabricDark", (0.22, 0.22, 0.23), 0.9),
        wood=mat("F_Wood", (0.42, 0.30, 0.20), 0.5),
        wood_lt=mat("F_WoodLight", (0.72, 0.60, 0.45), 0.5),
        metal=mat("F_Metal", (0.08, 0.08, 0.08), 0.35, 1.0),
        white=mat("F_White", (0.85, 0.85, 0.83), 0.4),
        linen=mat("F_Linen", (0.90, 0.89, 0.86), 0.9),
        stone=mat("F_Marble", (0.88, 0.88, 0.86), 0.2),
        glass=mat("F_Mirror", (0.8, 0.85, 0.9), 0.05, 1.0),
        brass=mat("F_Brass", (0.72, 0.53, 0.26), 0.3, 1.0),
        nickel=mat("F_Nickel", (0.55, 0.56, 0.58), 0.55, 0.0),
        putty=mat("F_Putty", (0.62, 0.60, 0.56), 0.7, 0.0),
        orb=mat("L_OrbGlow", (0.95, 0.94, 0.92), 0.8),
        bulb=mat("L_CanLens", (1.0, 0.95, 0.85), 0.3),
    )

class Item:
    def __init__(self, name):
        self.name = name; self.parts = []
    def _add(self, me, m, bevel):
        ob = bpy.data.objects.new(self.name + "_p", me)
        bpy.context.scene.collection.objects.link(ob)
        if m: ob.data.materials.append(m)
        if bevel > 0:
            md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel * IN; md.segments = 2; md.limit_method = 'ANGLE'
        self.parts.append(ob); return ob
    def _xf(self, bm, rx=0.0, rz=0.0, ry=0.0, pivot=(0, 0, 0)):
        import mathutils
        if not (rx or rz or ry): return
        pv = mathutils.Vector(pivot) * IN
        R = mathutils.Matrix.Rotation(math.radians(rz), 4, 'Z') @ mathutils.Matrix.Rotation(math.radians(ry), 4, 'Y') @ mathutils.Matrix.Rotation(math.radians(rx), 4, 'X')
        for v in bm.verts: v.co = pv + R @ (v.co - pv)
    def box(self, x0, y0, z0, x1, y1, z1, m=None, bevel=0.0, tilt_x=0.0, rx=0.0, rz=0.0, ry=0.0, pivot=None):
        me = bpy.data.meshes.new(self.name + "_box"); bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = (x0 + (v.co.x + .5) * (x1 - x0)) * IN
            v.co.y = (y0 + (v.co.y + .5) * (y1 - y0)) * IN
            v.co.z = (z0 + (v.co.z + .5) * (z1 - z0)) * IN
        if tilt_x:  # tilt back around the bottom-front edge
            import mathutils
            piv = mathutils.Vector((0, y0 * IN, z0 * IN))
            R = mathutils.Matrix.Rotation(math.radians(tilt_x), 4, 'X')
            for v in bm.verts: v.co = piv + R @ (v.co - piv)
        self._xf(bm, rx, rz, ry, pivot or ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
        bm.to_mesh(me); bm.free()
        return self._add(me, m, bevel)
    def cyl(self, cx, cy, z0, z1, r, m=None, seg=32, bevel=0.0, r2=None, sx=1.0, sy=1.0, rx=0.0, rz=0.0, ry=0.0, pivot=None):
        me = bpy.data.meshes.new(self.name + "_cyl"); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * IN, radius2=(r if r2 is None else r2) * IN, depth=(z1 - z0) * IN)
        for v in bm.verts:
            v.co.x = v.co.x * sx + cx * IN; v.co.y = v.co.y * sy + cy * IN; v.co.z += (z0 + z1) / 2 * IN
        self._xf(bm, rx, rz, ry, pivot or (cx, cy, (z0+z1)/2))
        bm.to_mesh(me); bm.free()
        return self._add(me, m, bevel)
    def finish(self, coll=None):
        for ob in self.parts:
            for md in ob.modifiers:
                bpy.context.view_layer.objects.active = ob
        # apply modifiers and join
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new(self.name); bm = bmesh.new()
        mats = []
        for ob in self.parts:
            ev = ob.evaluated_get(dg); m2 = ev.to_mesh()
            m = ob.data.materials[0] if ob.data.materials else None
            if m not in mats: mats.append(m)
            idx = mats.index(m)
            tmp = bmesh.new(); tmp.from_mesh(m2)
            for f in tmp.faces: f.material_index = idx
            tmp.to_mesh(m2); bm.from_mesh(m2); tmp.free(); ev.to_mesh_clear()
        bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        for ob in self.parts: bpy.data.objects.remove(ob, do_unlink=True)
        ob = bpy.data.objects.new(self.name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        smooth = any(p.use_smooth for p in me.polygons)
        if not smooth:
            for p in me.polygons: p.use_smooth = False
        return ob

# ---------------- builders ----------------
def sectional_paramount_left(name, M):
    """LIV-01: Blu Dot Paramount L-sectional, chaise on LEFT (viewed from front, -Y). 102W x 62D x 32H.
    Blu Dot specs: arms 4W x 26H (both ends), seat 19H x 21D, back 13D x 15H, legs 8H. Sofa depth 34, chaise 34W x 62D.
    (2026-10-29: was 7in right arm + thin left panel - corrected; left arm runs the full chaise length.)"""
    it = Item(name); W, D = 102, 62; xl, xr = -W/2, W/2; yb = D/2; yf_s = yb - 34; yf = -D/2
    arm = 4; ch = 34
    for x in (xl+2, xl+ch-2, xr-2, xl+ch+1):  # legs
        for y in (yb-2, yf_s+2 if x > xl+ch-1 else yf+2):
            it.box(x-.4, y-.4, 0, x+.4, y+.4, 8, M["metal"])
    it.box(xl+ch-2-.4, yf_s+1.6, 0, xl+ch-2+.4, yf_s+2.4, 8, M["metal"])
    it.box(xr-arm, yf_s, 8, xr, yb, 26, M["fabric"], 1.2)                      # right arm
    it.box(xl, yf, 8, xl+arm, yb, 26, M["fabric"], 1.2)                        # left arm (full chaise length)
    it.box(xl+arm, yb-6, 8, xr-arm, yb, 22, M["fabric"], 1.0)                  # back frame
    it.box(xl+ch, yf_s, 8, xr-arm, yb-6, 14, M["fabric"], 0.6)                 # sofa deck
    it.box(xl+arm, yf, 8, xl+ch, yb-6, 14, M["fabric"], 0.6)                   # chaise deck
    it.box(xl+ch, yf_s, 14, xr-arm, yb-6, 19, M["fabric"], 1.5)               # sofa tufted cushion
    it.box(xl+arm, yf, 14, xl+ch, yb-6, 19, M["fabric"], 1.5)                 # chaise tufted cushion
    for i in range(9):
        for j in range(3):
            it.cyl(xl+ch+4+i*((xr-arm-xl-ch-8)/8), yf_s+4+j*7, 18.9, 19.1, .5, M["fabric_dk"], 8)
    for i in range(4):
        for j in range(7):
            it.cyl(xl+arm+5+i*7.5, yf+4+j*7.5, 18.9, 19.1, .5, M["fabric_dk"], 8)
    x0 = xl+arm; seg = (xr-arm-x0)/3
    for k in range(3):                                                         # 3 loose back cushions
        it.box(x0+k*seg+.3, yb-13, 19, x0+(k+1)*seg-.3, yb-6, 32, M["fabric"], 2.5, tilt_x=-8)
    return it

def bed_floyd(name, M, W=67, D=86, H=31.5, clear=6, matt=(60, 80, 12), lean=6):
    """BR1-01: platform bed, headboard at +Y (foot at -Y)."""
    it = Item(name); xl, xr = -W/2, W/2; yb, yf = D/2, -D/2
    off = (H-clear)*math.sin(math.radians(lean)); hb0 = yb-3.5-off
    deck = clear + 1.5
    for x in (xl+3, xr-3, 0):
        it.box(x-.6, yf+3, 0, x+.6, hb0-2, clear, M["metal"])
    it.box(xl, yf, clear, xr, hb0, deck, M["wood"], .3)
    mw, ml, mh = matt
    it.box(-mw/2, hb0-ml, deck, mw/2, hb0, deck+mh, M["linen"], 2.0)
    for sgn in (-1, 1):
        it.box(sgn*15-12, hb0-18, deck+mh, sgn*15+12, hb0-2, deck+mh+5, M["white"], 2.0)
    it.box(xl, hb0, clear, xr, hb0+3.5, H, M["wood"], .3, tilt_x=-lean)
    return it

def desk_renew(name, M, W=58, D=29, H=30, top=1.0):
    """OFF-01: rectangular top on C-leg base, user (front) at -Y."""
    it = Item(name); xl, xr = -W/2, W/2
    it.box(xl, -D/2, H-top, xr, D/2, H, M["white"], .25)                      # top
    for s in (-1, 1):
        x = s*(W/2-5)
        it.box(x-1.5, D/2-6, 1, x+1.5, D/2-3, H-top-1.5, M["white"], .3)      # column at back
        it.box(x-1.2, -D/2+3, 0, x+1.2, D/2-2, 1.2, M["white"], .3)           # foot
        it.box(x-1.2, -D/2+4, H-top-1.5, x+1.2, D/2-3, H-top, M["white"], .2) # top arm
    it.box(xl+5, D/2-5.5, H-top-3, xr-5, D/2-3.5, H-top-1, M["white"], .2)   # cross beam
    return it


# ---------- generic builders (front = -Y) ----------
def lounge_chair(name, M, W, D, H, seat_h, arm_h, arm_w, leg_h, base="legs", fab="fabric", back_t=3, round_=False):
    it = Item(name); xl, xr, yf, yb = -W/2, W/2, -D/2, D/2
    if base == "legs":
        for x in (xl+3, xr-3):
            for y in (yf+3, yb-4): it.box(x-.5, y-.5, 0, x+.5, y+.5, leg_h, M["metal"])
    elif base == "wood4":
        for x in (xl+4, xr-4):
            for y in (yf+4, yb-5): it.box(x-.9, y-.9, 0, x+.9, y+.9, leg_h, M["wood"], .2)
    elif base == "swivel":
        it.cyl(0, 0, 0, .8, 11, M["metal"]); it.cyl(0, 0, .8, leg_h, 1.5, M["metal"])
    it.box(xl+arm_w-.5, yf+1, leg_h, xr-arm_w+.5, yb-back_t-2, seat_h-3, M[fab], 1.0)           # seat base
    it.box(xl+arm_w, yf+1, seat_h-3, xr-arm_w, yb-back_t-2, seat_h, M[fab], 1.8)                # seat cushion
    sh = (H-leg_h)*math.sin(math.radians(8))
    it.box(xl, yb-back_t-sh, leg_h, xr, yb-sh, H, M[fab], 1.5, tilt_x=-8)                     # back shell
    for s in (-1, 1):                                                                         # arms
        x0, x1 = (xl, xl+arm_w) if s < 0 else (xr-arm_w, xr)
        it.box(x0, yf+2, leg_h, x1, yb-1, arm_h, M[fab], 1.2)
    return it

def office_chair(name, M, W, D, H, seat_h=20, arm=True):
    it = Item(name)
    for k in range(5):
        it.box(-.8, 0, .8, .8, W/2-1.5, 2.2, M["metal"], .3, rz=k*72, pivot=(0, 0, 1.5))
        a = math.radians(k*72 + 90); it.cyl((W/2-2)*math.cos(a), (W/2-2)*math.sin(a), 0, 2, 1.0, M["metal"], 12)
    it.cyl(0, 0, 2, seat_h-2.5, 1.2, M["metal"], 16)
    it.box(-10, -9, seat_h-2.5, 10, 7, seat_h, M["fabric_dk"], 1.2)
    it.box(-9.5, 6, seat_h+2, 9.5, 8, H, M["fabric_dk"], 1.2, tilt_x=-12)
    it.box(-2, 7, seat_h-2, 2, 8.5, seat_h+3, M["metal"])
    if arm:
        for s in (-1, 1): it.box(s*11-1, -5, seat_h-1, s*11+1, 5, seat_h+8.6, M["fabric_dk"], .5)
    return it

def dining_chair(name, M, W, D, H, seat_h):
    it = Item(name); xl, xr, yf, yb = -W/2+1, W/2-1, -D/2, D/2
    for x in (xl+1, xr-1):
        for y in (yf+1.5, yb-1.5): it.box(x-.7, y-.7, 0, x+.7, y+.7, seat_h-2, M["wood"], .2)
    it.box(xl, yf, seat_h-2, xr, yb, seat_h, M["fabric_dk"], .8)
    for x in (xl+1, xr-1): it.box(x-.6, yb-1.5, seat_h, x+.6, yb-.3, H-4, M["wood"], .2, tilt_x=-6)
    it.box(xl, yb-2, H-6, xr, yb, H, M["fabric_dk"], .8, tilt_x=-6)
    return it

def _fillet_path(pts, rad, seg=6):
    """polyline corners rounded with radius rad (inches); returns list of points"""
    import mathutils
    P = [mathutils.Vector(p) for p in pts]; out = [P[0]]
    for k in range(1, len(P)-1):
        a, b, c = P[k-1], P[k], P[k+1]
        u = (a-b).normalized(); w = (c-b).normalized()
        ang = u.angle(w); t = rad / math.tan(ang/2)
        p0 = b + u*t; p1 = b + w*t
        for s in range(seg+1):  # quadratic bezier approximates the arc well enough
            f = s/seg; out.append((1-f)**2*p0 + 2*(1-f)*f*b + f*f*p1)
    out.append(P[-1]); return [tuple(p) for p in out]

def _tube(it, pts, r, m, cyclic=False):
    """sweep a round tube (radius r, inches) along points given in inches"""
    cu = bpy.data.curves.new(it.name + "_tube", 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p, q in zip(sp.points, pts): p.co = (q[0]*IN, q[1]*IN, q[2]*IN, 1)
    sp.use_cyclic_u = cyclic
    cu.bevel_depth = r*IN; cu.bevel_resolution = 3; cu.use_fill_caps = True
    ob = bpy.data.objects.new("tmp_tube", cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
    return it._add(me, m, 0)

def _saddle_seat(it, W, Ds, z0, m, thick=2.1, dish=.55, lip=.9, nth=72, nr=10):
    """carved saddle seat: superellipse plan, dished top, raised back lip (+Y), rolled underside"""
    import mathutils
    a, b, n = W/2, Ds/2, 2.6
    def outline(th):
        c, s = math.cos(th), math.sin(th)
        return a*math.copysign(abs(c)**(2/n), c), b*math.copysign(abs(s)**(2/n), s)
    def ztop(x, y):
        rr = min(1.0, (x/a)**2 + (y/b)**2)
        back = max(0.0, y/b)
        return z0 + thick - dish*(1-rr) + lip*back**2.5 - .35*max(0.0, -y/b)**2
    bm = bmesh.new(); rings = []
    for k in range(nr+1):  # top surface, centre -> rim
        f = k/nr; ring = []
        for t in range(nth):
            x, y = outline(2*math.pi*t/nth); x *= f; y *= f
            ring.append(bm.verts.new((x*IN, y*IN, ztop(x, y)*IN)))
        rings.append(ring)
    for sc, dz in ((0.985, -.45), (0.95, -1.1), (0.88, -1.7), (0.80, None)):  # rolled edge + underside
        ring = []
        for t in range(nth):
            x, y = outline(2*math.pi*t/nth); x *= sc; y *= sc
            z = z0 if dz is None else ztop(x/sc, y/sc) + dz
            z = max(z, z0); ring.append(bm.verts.new((x*IN, y*IN, z*IN)))
        rings.append(ring)
    cen = bm.verts.new((0, 0, z0*IN))
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for t in range(nth):
            t2 = (t+1) % nth
            if r0 is rings[0]: bm.faces.new((r0[t], r1[t], r1[t2]))
            else: bm.faces.new((r0[t], r1[t], r1[t2], r0[t2]))
    for t in range(nth): bm.faces.new((rings[-1][(t+1) % nth], rings[-1][t], cen))
    bmesh.ops.remove_doubles(bm, verts=rings[0], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(it.name + "_seat"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return it._add(me, m, 0)

def counter_stool(name, M, W, D, seat_h):
    """West Elm Alden: carved saddle seat, two inverted-U brass tube frames (front legs near-vertical,
    back legs splayed rearward), round footring. Proportions from the product photos, scaled to W."""
    it = Item(name); s = W/15.5; Ds = 12.4*s; tr = .38
    z0 = seat_h - 2.1                       # seat underside (top of lip ~ seat_h + .9)
    _saddle_seat(it, W, Ds, z0, M["wood_lt"])
    zt = z0 - tr                            # frame top run, just under the seat
    xt, xf = 3.4*s, 7.1*s                   # half-width at top / at the floor
    yft, yff, ybt, ybf = -3.6*s, -4.6*s, 4.4*s, 8.2*s
    for sx in (-1, 1):
        pts = [(sx*xf, yff, tr), (sx*xt, yft, zt), (sx*xt, ybt, zt), (sx*xf, ybf, tr)]
        _tube(it, _fillet_path(pts, 1.1), tr, M["brass"])
    zr = 9.3                                # footring: ~14.6in dia, set slightly back (photos)
    rr, yc = 7.3*s, 1.0*s
    ring = [(rr*math.cos(2*math.pi*k/48), yc + rr*math.sin(2*math.pi*k/48), zr) for k in range(48)]
    _tube(it, ring, .3, M["brass"], cyclic=True)
    return it

def bench_split(name, M, W, D, H):
    it = Item(name)
    it.box(-W/2, -D/2, H-1.2, W/2, 0, H, M["wood"], .2, tilt_x=3, pivot=(0, 0, H))
    it.box(-W/2, 0.3, H-1.2, W/2, D/2-2, H, M["wood"], .2, tilt_x=-3, pivot=(0, 0, H))
    for x in (-W/2+4, W/2-4):
        it.box(x-.8, -D/2+2, 0, x+.8, -D/2+3.5, H-1.2, M["wood"], .2)
        it.box(x-.8, D/2-5, 0, x+.8, D/2-3.5, H-1.2, M["wood"], .2)
        it.box(x-.15, -D/2+2, H-3, x+.15, D/2-3.5, H-1.2, M["metal"])
    return it

def table_round_pedestal(name, M, dia, H, base_dia, top_t=.75, col_r=2.5, top_m="wood", base_m="metal", base_t=1.0, sx=1.0, sy=1.0):
    it = Item(name)
    it.cyl(0, 0, H-top_t, H, dia/2, M[top_m], 48, .2, sx=sx, sy=sy)
    it.cyl(0, 0, 0, base_t, base_dia/2, M[base_m], 40, .2, sx=sx if base_dia < dia else 1, sy=sy if base_dia < dia else 1)
    it.cyl(0, 0, base_t, H-top_t, col_r, M[base_m], 24)
    return it

def martini_table(name, M, dia, H):
    it = Item(name)
    it.cyl(0, 0, H-1, H, dia/2, M["wood_lt"], 40, .2)
    it.cyl(0, 0, H*0.55, H-1, 1.5, M["wood_lt"], 24, r2=dia/2-.5)          # flare up to top
    it.cyl(0, 0, 0, H*0.55, dia/2-2, M["wood_lt"], 24, r2=1.5)              # flare down to base
    return it

def side_table_cubby(name, M, dia, H):
    it = Item(name)
    it.cyl(0, 0, H-1.2, H, dia/2, M["wood"], 40, .2)
    it.cyl(0, 0, H-6, H-1.2, dia/2-.3, M["white"], 40)                      # steel cubby band
    for k in range(3):
        a = math.radians(90 + k*120); it.cyl((dia/2-2)*math.cos(a), (dia/2-2)*math.sin(a), 0, H-6, .5, M["white"], 10)
    return it

def coffee_oval(name, M, W, D, H, top_t=1.5):
    it = Item(name)                                                           # long axis along Y (W x D = 30 x 60)
    it.cyl(0, 0, H-top_t, H, D/2, M["stone"], 64, .3, sx=W/D, sy=1.0)
    for x, y in ((-W/4, -D/3), (W/4, -D/3), (-W/4, D/3), (W/4, D/3)):
        it.box(x-.6, y-.6, 0, x+.6, y+.6, H-top_t, M["metal"])
    return it

def media_console(name, M, W, D, H, clear=6.5):
    it = Item(name)
    it.box(-W/2, -D/2, clear, W/2, D/2, H, M["wood"], .3)
    n = int(W/1.5)
    for i in range(n):                                                        # door slats
        x = -W/2+1 + i*(W-2)/n; it.box(x, -D/2-.3, clear+1, x+(W-2)/n*0.55, -D/2, H-1, M["fabric_dk"])
    for x in (-W/2+5, W/2-5):                                                 # steel sled base
        it.box(x-.25, -D/2+1, 0, x+.25, D/2-1, clear, M["metal"])
        it.box(x-.25, -D/2+1, 0, x+.25, D/2-1, .5, M["metal"])
    return it

def tv_on_stand(name, M, W, D, H, z0=0.0):
    it = Item(name)
    it.box(-W/2, -.4, z0+1.5, W/2, .4, z0+H, M["metal"], .1)                   # panel
    it.box(-10, -D/2, z0, 10, D/2, z0+.6, M["metal"], .2)                     # stand foot
    it.box(-1.5, -.4, z0+.6, 1.5, .4, z0+3, M["metal"])
    return it

def ottoman_cyl(name, M, dia, H):
    it = Item(name); it.cyl(0, 0, 0, H, dia/2, M["fabric"], 40, 2.5); return it

def basket(name, M, W, D, H, wall=.5):
    # round basket (DWR Restore): W = diameter; D only scales it oval if different. Dark inset = open interior.
    it = Item(name); sy = D / W
    it.cyl(0, 0, 0, H, W/2, M["wood_lt"], 64, .4, sy=sy)
    it.cyl(0, 0, .5, H+.01, W/2-wall, M["fabric_dk"], 64, sy=sy); return it

def rug(name, M, W, D, H=.5):
    it = Item(name); it.box(-W/2, -D/2, 0, W/2, D/2, H, M["fabric"], .2); return it

def wall_mirror_round(name, M, dia, center_h):
    it = Item(name)
    it.cyl(0, 0, -.5, .5, dia/2, M["metal"], 64, rx=90, pivot=(0, 0, 0)); it.cyl(0, -.62, -.1, .1, dia/2-1, M["glass"], 64, rx=90, pivot=(0, -.62, 0))  # glass sits proud of the frame
    for ob in it.parts:
        for v in ob.data.vertices: v.co.z += center_h*IN
    return it

def floor_mirror(name, M, W, H, D=6, T=1.5):
    # lean solved so the footprint is exactly D: base front at -D/2, top back touches the wall at +D/2
    lean = math.degrees(math.asin((D - T) / H))
    it = Item(name); y0 = -D/2
    it.box(-W/2, y0, 0, W/2, y0+T, H, M["metal"], .2, tilt_x=-lean)
    it.box(-W/2+1, y0-.1, 1, W/2-1, y0, H-1, M["glass"], tilt_x=-lean)
    return it

def crane_lamp(name, M, W, D, H):
    it = Item(name); bx = -W/2+4
    it.cyl(bx, 0, 0, 1, 5, M["metal"], 32, .3)
    it.cyl(bx, 0, 1, H-8, .5, M["metal"], 12)
    it.box(bx-.4, -.4, H-8, W/2-3, .4, H-7.2, M["metal"], ry=-12, pivot=(bx, 0, H-8))
    it.cyl(W/2-4, 0, H-15, H-8, 4.5, M["metal"], 24, r2=1.5)
    return it

def verge_lamp(name, M, W, D, H):
    it = Item(name)
    it.cyl(0, D/2-5, 0, 1, 4.5, M["white"], 32, .3)
    it.cyl(0, D/2-5, 1, H*0.6, .5, M["white"], 12)
    it.cyl(0, D/2-5, H*0.6, H-3, .5, M["white"], 12, rx=18, pivot=(0, D/2-5, H*0.6))
    it.cyl(0, -D/2+4, H-4, H-2.5, 4, M["white"], 32, .3, rx=-30, pivot=(0, -D/2+4, H-3))
    return it

def floor_lamp_simple(name, M, dia, H):
    it = Item(name); it.cyl(0, 0, 0, 1, dia/2-1, M["metal"], 32); it.cyl(0, 0, 1, H-12, .5, M["metal"], 12)
    it.cyl(0, 0, H-12, H, dia/2, M["linen"], 32, r2=dia/2-2); return it

def shelving_floyd(name, M, W, D, H, bays=3, shelves=6, bottom=3, top_gap=2.5, st=.6):
    # shelves evenly spaced from `bottom` up to a top shelf whose top surface is `top_gap` below the uprights
    it = Item(name); bw = (W - (bays+1)*1.0)/bays
    gap = ((H - top_gap - st) - bottom) / (shelves - 1)
    for i in range(bays+1):
        x = -W/2 + i*(bw+1.0); it.box(x, -D/2, 0, x+1.0, D/2, H, M["wood"], .2)
    for b in range(bays):
        x0 = -W/2 + 1.0 + b*(bw+1.0)
        for s in range(shelves):
            z = bottom + s*gap; it.box(x0, -D/2+.3, z, x0+bw, D/2-.3, z+st, M["metal"], .1)
    return it

def shelving_needwant(name, M, W, D, H, levels=5):
    it = Item(name)
    for x in (-W/2, W/2-1):
        for y in (-D/2, D/2-1): it.box(x, y, 0, x+1, y+1, H, M["white"])
    step = (H-2)/(levels-1)
    for k in range(levels):
        z = 1 + k*step; it.box(-W/2, -D/2, z, W/2, D/2, z+.8, M["white"], .1)
    ang = math.degrees(math.atan2(H-4, W-2)); L = math.hypot(W-2, H-4)
    for s in (-1, 1):
        it.box(-.3, D/2-.9, H/2-L/2, .3, D/2-.6, H/2+L/2, M["white"], ry=s*(90-ang))
    return it

def shelving_ivar(name, M, W, D, H, shelves=6):
    it = Item(name)
    for x in (-W/2, W/2-1.5):
        for y in (-D/2, D/2-1.5): it.box(x, y, 0, x+1.5, y+1.5, H, M["wood_lt"])
    for s in range(shelves):
        z = 2 + s*(H-4)/(shelves-1); it.box(-W/2+1.5, -D/2, z, W/2-1.5, D/2, z+.8, M["wood_lt"])
    return it


# ---------- organic helpers (photo-matched chairs, 2026-10-29) ----------
def _loft_wall(it, m, Pout, Pin, us, ss, levels=2, closed=False):
    """subdivision-cage wall: for each u a closed section (outer s=0..1, inner s=1..0), lofted along us"""
    import mathutils
    bm = bmesh.new(); secs = []
    for u in us:
        o = [bm.verts.new(mathutils.Vector(Pout(u, s)) * IN) for s in ss]
        i = [bm.verts.new(mathutils.Vector(Pin(u, s)) * IN) for s in reversed(ss)]
        secs.append(o + i)
    L = len(secs[0]); pairs = list(zip(secs[:-1], secs[1:]))
    if closed: pairs.append((secs[-1], secs[0]))
    for a, b in pairs:
        for j in range(L):
            j2 = (j + 1) % L; bm.faces.new((a[j], a[j2], b[j2], b[j]))
    if not closed:
        bm.faces.new(list(reversed(secs[0]))); bm.faces.new(secs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(it.name + "_loft"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = it._add(me, m, 0); md = ob.modifiers.new("ss", "SUBSURF"); md.levels = levels; md.render_levels = levels
    return ob

def _tub_shell(it, m, a, bf, bb, n, phi0, zb, zt, t, lean=0.0, nu=27, ns=6, closed=False, tilt=0.0, taper=0.0):
    """tub/arm shell around the seat. a, bf, bb: (bottom, top) half-width, front depth, back depth.
    phi measured from the front (-Y); opening of +/-phi0 at the front. zb/zt: functions of phi."""
    def lerp(p, s): return p[0] + (p[1] - p[0]) * s
    def pt(phi, s, off):
        sp, cp = math.sin(phi), math.cos(phi); e = 2.0 / n
        x = (lerp(a, s) * (1 - taper * s * ((1 - cp) / 2) ** 1.5) - off) * math.copysign(abs(sp) ** e, sp)
        y = -(lerp(bf, s) - off) * abs(cp) ** e if cp > 0 else (lerp(bb, s) - off) * abs(cp) ** e
        bk = (1 - cp) / 2
        y += lean * s * bk ** 1.5
        return (x, y, zb(phi) + s * (zt(phi) - zb(phi)) - y * math.tan(math.radians(tilt)))
    if closed: us = [2 * math.pi * k / nu for k in range(nu)]
    else: us = [phi0 + (2 * math.pi - 2 * phi0) * k / (nu - 1) for k in range(nu)]
    ss = [k / (ns - 1) for k in range(ns)]
    return _loft_wall(it, m, lambda u, s: pt(u, s, 0), lambda u, s: pt(u, s, t), us, ss, closed=closed)

def _rod(it, p0, p1, r0, r1, m, seg=16):
    """tapered round rod from p0 (radius r0) to p1 (radius r1), inches"""
    import mathutils
    a = mathutils.Vector(p0); b = mathutils.Vector(p1); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0 * IN, radius2=r1 * IN, depth=d.length * IN)
    q = mathutils.Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = mathutils.Matrix.Translation((a + d / 2) * IN) @ q.to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(it.name + "_rod"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return it._add(me, m, 0)

def _soften(ob, segs=4):
    for md in ob.modifiers:
        if md.type == 'BEVEL': md.segments = segs
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def chair_close_encounter(name, M):
    """DIN-04 Blu Dot Close Encounter swivel: tapered tub shell sloping 30 -> 27in, seat cushion, black 4-star swivel."""
    it = Item(name); F = M["fabric"]
    _tub_shell(it, F, a=(12.6, 17.0), bf=(13.6, 16.0), bb=(11.2, 14.3), n=2.3, phi0=math.radians(45),
               zb=lambda p: 12.0 + 1.2 * (1 + math.cos(p)) / 2,
               zt=lambda p: 26.0 + 4.8 * ((1 - math.cos(p)) / 2) ** 1.3, t=3.0)
    it.cyl(0, 0.0, 12.6, 14.0, 9.8, F, 48, .4, sy=10.2 / 9.8)              # tub floor
    _soften(it.cyl(0, -2.0, 13.0, 17.0, 11.0, F, 48, 1.4, sy=1.0))           # seat cushion
    K = M["metal"]
    it.cyl(0, 0, 1.0, 12.0, 1.0, K, 24); it.cyl(0, 0, 0.6, 2.4, 1.9, K, 24, .3)
    for k in range(4):
        ang = 45 + 90 * k
        it.box(0, -0.75, 0.35, 13.5, 0.75, 1.35, K, .15, rz=ang, pivot=(0, 0, 0))
    return it

def chair_field(name, M):
    """LIV-07 Blu Dot Field: reclined shell (back 36, arms ~20), seat + back cushion + lumbar pillow, black steel base."""
    it = Item(name); F = M["fabric"]; lean = 11.0; t = 2.5
    _tub_shell(it, F, a=(14.2, 18.0), bf=(15.0, 18.5), bb=(9.0, 10.0), n=2.3, phi0=math.radians(38),
               zb=lambda p: 13.0 + 0.6 * (1 + math.cos(p)) / 2,
               zt=lambda p: 20.4 + 16.4 * min(1.0, max(0.0, ((1 - math.cos(p)) / 2 - 0.42) / 0.5)) ** 1.5,
               t=t, lean=lean, taper=0.28)
    it.cyl(0, -1.0, 13.4, 14.6, 11.0, F, 48, .4, sy=10.0 / 11.0)              # shell floor
    _soften(it.cyl(0, -3.5, 13.8, 19.0, 12.0, F, 48, 1.8, sy=11.0 / 12.0))   # seat cushion
    tilt = math.degrees(math.atan2(lean + 1.0, 23.5))
    z0 = 18.6; s0 = (z0 - 13.0) / 23.5
    yin = (9.0 + 1.0 * s0 - t) + lean * s0
    _soften(it.box(-10.0, yin - 5.0, z0, 10.0, yin - 0.4, 35.0, F, 3.4, tilt_x=-tilt), 6)        # back cushion
    zp = 19.3; yp = yin - 5.0 + (zp - z0) * math.tan(math.radians(tilt))
    _soften(it.box(-7.5, yp - 4.2, zp, 7.5, yp + 0.3, zp + 8.0, F, 1.9, tilt_x=-tilt), 6)      # lumbar, resting on seat + back cushion
    K = M["metal"]
    for sx in (-1, 1):
        _rod(it, (sx * 14.0, -15.5, 0), (sx * 11.5, -11.0, 11.0), .45, .75, K)
        _rod(it, (sx * 14.0, 15.0, 0), (sx * 11.5, 9.0, 11.0), .45, .75, K)
        it.box(sx * 11.5 - .6, -11.0, 10.0, sx * 11.5 + .6, 9.0, 11.4, K, .2)                         # side rail
        for y in (-8.0, 6.0): _rod(it, (sx * 11.5, y, 11.2), (sx * 10.5, y, 13.4), .5, .5, K)       # posts
    it.box(-11.5, -1.6, 10.0, 11.5, 0.0, 11.2, K, .2)                                              # cross bar
    return it

def chair_heads_up(name, M):
    """OFF-03 Blu Dot Heads Up: tall winged back (pinched waist), low-arm seat bowl, solid oak 4-leg base."""
    it = Item(name); F = M["fabric"]
    _tub_shell(it, F, a=(12.5, 16.6), bf=(14.0, 17.6), bb=(7.0, 9.0), n=2.4, phi0=0,
               zb=lambda p: 13.0, zt=lambda p: 18.6 + 2.6 * min(1.0, ((1 - math.cos(p)) / 2) / 0.22) ** 0.8, t=3.0, nu=32, ns=5, closed=True, tilt=8.0)
    it.cyl(0, -2.5, 13.6, 16.6, 8.6, F, 48, .4, sy=9.0 / 8.6, rx=-8.0, pivot=(0, 0, 13.0))               # bowl floor
    _soften(it.cyl(0, -3.0, 16.0, 19.0, 11.8, F, 48, 1.2, sy=12.5 / 11.8, rx=-8.0, pivot=(0, 0, 13.0)))   # seat cushion
    z0, z1, tb = 15.5, 42.8, 3.5; sp = (23.0 - z0) / (z1 - z0)
    def w(s): return 11.6 - 1.4 * s / sp if s < sp else 10.2 + 6.4 * ((s - sp) / (1 - sp)) ** 1.0
    def yc(s): return 9.5 + 10.0 * s
    def c(s): return 4.5 + 5.0 * s
    def outer(u, s): return (u * w(s), yc(s) - c(s) * u * u, z0 + s * (z1 - z0))
    def inner(u, s):
        x, y, z = outer(u, s); tx, ty = w(s), -2 * c(s) * u; L = math.hypot(tx, ty)
        return (x + tb * ty / L, y - tb * tx / L, z)
    _loft_wall(it, F, outer, inner, [-1 + 2 * k / 14 for k in range(15)], [k / 6 for k in range(7)])
    W = M["wood_lt"]
    for sx in (-1, 1):
        _rod(it, (sx * 13.2, -14.5, 0), (sx * 10.5, -9.0, 14.4), .55, .85, W)
        _rod(it, (sx * 13.2, 13.5, 0), (sx * 10.5, 7.5, 12.2), .55, .85, W)
        _rod(it, (sx * 10.5, -9.5, 13.9), (sx * 10.5, 8.0, 11.6), .7, .7, W)                       # side rail (follows seat tilt)
    _rod(it, (-11.6, 10.0, 7.5), (11.6, 10.0, 7.5), .5, .5, W)                                      # back stretcher
    return it


def trio_floor_lamp(name, M, tilt=30.0):
    """LIV-11 CB2 Trio floor lamp (brushed nickel): 5in x 10.5in base drum, 1in pole to 67in,
    three 4in x 7.5in canisters on 1in arms (3.5in long) at 34/42/50in above the base.
    Top + bottom canisters aim down-and-out, middle aims up-and-out. Returns lamp; light spots in TRIO_HEADS."""
    it = Item(name); N = M["nickel"]; B = M["bulb"]
    it.cyl(0, 0, 0, 10.5, 2.5, N, 48, .25)
    it.cyl(0, 0, 10.5, 67, .5, N, 16)
    for (zc, az, up) in TRIO_HEADS:
        a = math.radians(az); rc = 0.5 + 3.5 + 2.0
        cx, cy = rc * math.cos(a), rc * math.sin(a)
        it.cyl(2.0 * math.cos(a), 2.0 * math.sin(a), zc - 2.0, zc + 2.0, .5, N, 16, ry=90, rz=az,
               pivot=(2.0 * math.cos(a), 2.0 * math.sin(a), zc))                       # arm
        ry = tilt if up else -tilt
        it.cyl(cx, cy, zc - 3.75, zc + 3.75, 2.0, N, 32, .1, ry=ry, rz=az, pivot=(cx, cy, zc))   # canister
        ze = zc + 3.76 if up else zc - 3.77                                               # glowing bulb face at the open end
        it.cyl(cx, cy, ze - .01, ze + .01, 1.75, B, 32, ry=ry, rz=az, pivot=(cx, cy, zc))
    return it

TRIO_HEADS = [(60.5, 180.0, False), (52.5, 0.0, True), (44.5, 235.0, False)]   # (centre height in, azimuth deg, aims up)

def trio_light_xforms(tilt=30.0):
    """per head: (x, y, z) in inches at the open end (lamp local, Blender axes) and unit aim vector"""
    out = []
    for (zc, az, up) in TRIO_HEADS:
        a = math.radians(az); rc = 6.0; t = math.radians(tilt)
        d = (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t) if up else -math.cos(t))
        c = (rc * math.cos(a), rc * math.sin(a), zc)
        p = tuple(c[i] + d[i] * 3.3 for i in range(3))
        out.append((p, d))
    return out


COWL_HEADS = [(25.5, 270.0), (44.0, 180.0)]   # (bottom height in, azimuth deg the panel extends toward)

def cowl_floor_lamp(name, M):
    """LIV-12 Blu Dot Cowl floor lamp: 9in x 0.75in disc base, 0.5in pole to 62in, two 15in cowl panels
    (reach 1.5in past the pole, 0.75in thick) at 25.5in and 44in, rotated 90deg to each other.
    Each panel has an inset LED strip along its outer edge shining outward (away from the pole)."""
    it = Item(name); G = M["putty"]; B = M["bulb"]
    it.cyl(0, 0, 0, .75, 4.5, G, 64, .3)
    it.cyl(0, 0, .75, 62, .25, G, 16)
    for (z0, az) in COWL_HEADS:
        z1 = z0 + 15; xo = 0.25 + 1.5
        p = dict(rz=az, pivot=(0, 0, z0))
        it.box(-0.45, -.375, z0, xo - .2, .375, z1, G, .12, **p)            # cowl body wrapping the pole
        it.box(xo - .2, .27, z0, xo, .375, z1, G, .03, **p)                 # side lips forming the inset
        it.box(xo - .2, -.375, z0, xo, -.27, z1, G, .03, **p)
        it.box(xo - .22, -.27, z0 + .5, xo - .12, .27, z1 - .5, B, 0, **p)  # LED diffuser, recessed
    return it

def cowl_light_xforms():
    """per strip: (x, y, z) inches at the strip face (lamp local, Blender axes), outward unit dir, strip length in"""
    out = []
    for (z0, az) in COWL_HEADS:
        a = math.radians(az); r = 1.55
        out.append(((r * math.cos(a), r * math.sin(a), z0 + 7.5), (math.cos(a), math.sin(a), 0.0), 14.0))
    return out


def orb_lamp(name, M, dia=10.0, h=9.0, base_h=1.2):
    """LIV-13 orb table lamp (IKEA Fado style): opal sphere, dia 10in, flat bottom so it stands 9in tall.
    Lower band (below base_h) is the opaque white base; only the globe above glows (L_OrbGlow).
    Light: one upward spot at mid-globe (no light straight down onto the table)."""
    it = Item(name); r = dia / 2; zc = h - r
    def part(keep_above, m):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=r * IN)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, zc * IN))
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        if keep_above:
            res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, base_h * IN), plane_no=(0, 0, 1), clear_inner=True)
        else:
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, base_h * IN), plane_no=(0, 0, 1), clear_outer=True)
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            res = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
            edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
            bmesh.ops.holes_fill(bm, edges=edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name + "_orb"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = abs(p.normal.z) < 0.999
        it._add(me, m, 0)
    part(True, M["orb"])
    part(False, M["white"])
    return it

BUILD = {
 "ENT-01": lambda n, M, r: bench_split(n, M, 60, 17, 18),
 "ENT-02": lambda n, M, r: wall_mirror_round(n, M, 48, 60),
 "KIT-01": lambda n, M, r: counter_stool(n, M, 15.5, 20, 27),
 "KIT-02": lambda n, M, r: counter_stool(n, M, 15.5, 20, 27),
 "DIN-01": lambda n, M, r: table_round_pedestal(n, M, 36, 29, 23.5, .75, 2.5, "white", "white"),
 "DIN-02": lambda n, M, r: dining_chair(n, M, 22, 20, 28, 19),
 "DIN-03": lambda n, M, r: dining_chair(n, M, 22, 20, 28, 19),
 "DIN-04": lambda n, M, r: chair_close_encounter(n, M),
 "LIV-01": lambda n, M, r: sectional_paramount_left(n, M),
 "LIV-02": lambda n, M, r: rug(n, M, 120, 96),
 "LIV-03": lambda n, M, r: coffee_oval(n, M, 30, 60, 12),
 "LIV-04": lambda n, M, r: media_console(n, M, 60, 18, 24),
 "LIV-05": lambda n, M, r: tv_on_stand(n, M, 48.4, 8.5, 29.5, 24),
 "LIV-06": lambda n, M, r: ottoman_cyl(n, M, 17, 17),
 "LIV-07": lambda n, M, r: chair_field(n, M),
 "LIV-08": lambda n, M, r: basket(n, M, 20.5, 20.5, 9),
 "LIV-09": lambda n, M, r: table_round_pedestal(n, M, 20, 20, 14, 1.0, 1.2, "metal", "metal", .6, sx=1.0, sy=0.75),
 "BR1-01": lambda n, M, r: bed_floyd(n, M, 67, 86, 31.5, 6),
 "BR1-02": lambda n, M, r: rug(n, M, 96, 60),
 "BR1-03": lambda n, M, r: lounge_chair(n, M, 29, 30, 38, 18, 22, 3, 12, "legs"),
 "BR1-04": lambda n, M, r: crane_lamp(n, M, 18.5, 9, 55),
 "BR1-05": lambda n, M, r: side_table_cubby(n, M, 17, 19),
 "BR1-06": lambda n, M, r: shelving_floyd(n, M, 88, 13, 70.5),
 "BR1-09": lambda n, M, r: floor_mirror(n, M, 30, 72),
 "BA1-01": lambda n, M, r: shelving_ivar(n, M, 34, 12, 70.5),
 "BA1-02": lambda n, M, r: shelving_ivar(n, M, 19, 12, 70.5),
 "OFF-01": lambda n, M, r: desk_renew(n, M),
 "OFF-02": lambda n, M, r: office_chair(n, M, 26.75, 26.75, 39, 19.5),
 "OFF-03": lambda n, M, r: chair_heads_up(n, M),
 "OFF-04": lambda n, M, r: verge_lamp(n, M, 9, 15, 42.5),
 "OFF-05": lambda n, M, r: shelving_needwant(n, M, 42, 19, 73),
 "OFF-06": lambda n, M, r: martini_table(n, M, 15, 16.5),
 "OFF-07": lambda n, M, r: wall_mirror_round(n, M, 36, 60),
 "LIV-11": lambda n, M, r: trio_floor_lamp(n, M),
 "LIV-12": lambda n, M, r: cowl_floor_lamp(n, M),
 "LIV-13": lambda n, M, r: orb_lamp(n, M),
}
