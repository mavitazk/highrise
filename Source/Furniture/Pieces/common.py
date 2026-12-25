"""Shared mesh helpers for the furniture accuracy pass. Inches in, metres out; x right, y back, z up; front = -Y, origin on the floor under the middle."""
import bpy,bmesh,math,os
import numpy as np
D=os.path.dirname(os.path.abspath(__file__));I=.0254
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
class Mesh:
    def __init__(s,name):s.name=name;s.V=[];s.F=[];s.M=[];s.UV=[];s.mats=[];s.sharp=[]
    def add(s,P,F,m,uv=None,sharp=35):                       # uv: one (u,v) in inches per point, else by the side a face looks to
        P=np.asarray(P,float).reshape(-1,3);o=len(s.V);s.V.extend(map(tuple,P))
        if m not in s.mats:s.mats.append(m)
        for f in F:
            f=list(f);q=P[f];s.F.append([o+i for i in f]);s.M.append(s.mats.index(m));s.sharp.append(sharp)
            if uv is not None:s.UV.append([(uv[i][0]*I,uv[i][1]*I) for i in f])
            else:
                n=sum(np.cross(q[i]-q[0],q[(i+1)%len(q)]-q[0]) for i in range(1,len(q)-1));a=[c for c in range(3) if c!=int(np.argmax(np.abs(n)))];s.UV.append([(p[a[0]]*I,p[a[1]]*I) for p in q])
    def grid(s,P,m,uv=None,loop=False,flip=False,sharp=35):  # P[j][i]
        P=np.asarray(P,float);nj,ni=P.shape[:2];F=[]
        for j in range(nj-1):
            for i in range(ni if loop else ni-1):
                k=(i+1)%ni;f=[j*ni+i,j*ni+k,(j+1)*ni+k,(j+1)*ni+i];F.append(f[::-1] if flip else f)
        s.add(P,F,m,None if uv is None else np.asarray(uv,float).reshape(-1,2),sharp)
    def rings(s,R,m,caps=(True,True),sharp=35):              # closed loops, from bottom to top when they run anticlockwise
        R=np.asarray(R,float);n=R.shape[1];s.grid(R,m,loop=True,sharp=sharp)
        for k,j in enumerate((0,-1)):
            if caps[k]:s.add(R[j],[list(range(n))[::-1] if k==0 else list(range(n))],m,sharp=sharp)
    def solid(s,poly,a,b,m,bev=.05):                         # polygon poly(2D points) drawn by function a(p) at one side and b(p) at the other, eased edges
        P=np.asarray(poly,float);n=len(P);d=np.array([nz(P[(i+1)%n]-P[i]) for i in range(n)]);area=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));P=P if area>0 else P[::-1]
        d=np.array([nz(P[(i+1)%n]-P[i]) for i in range(n)]);N=np.stack([d[:,1],-d[:,0]],1)
        def off(e):
            out=[]
            for i in range(n):
                n0,n1=N[i-1],N[i];k=1+n0@n1;out.append(P[i]+(n0+n1)/max(k,.2)*e)
            return np.array(out)
        A=lambda q:np.array([a(p) for p in q]);B=lambda q:np.array([b(p) for p in q])
        a0,b0=A(P),B(P);T=np.linalg.norm(b0-a0,axis=1).mean();t=min(bev/T,.3);mix=lambda q,f:A(q)*(1-f)+B(q)*f;h=bev*.3
        R=[mix(off(-bev),0),mix(off(-h),t*.3),mix(off(0),t),mix(off(0),1-t),mix(off(-h),1-t*.3),mix(off(-bev),1)]
        q=np.cross(R[0][1]-R[0][0],R[0][2]-R[0][1]);nn=sum(np.cross(R[0][i]-R[0][0],R[0][(i+1)%n]-R[0][0]) for i in range(1,n-1))
        if nn@(b0-a0).mean(0)<0:R=[r[::-1] for r in R]
        s.rings(R,m,sharp=50)
    def lathe(s,prof,m,cx=0,cy=0,n=64,sharp=35):
        t=np.linspace(0,2*np.pi,n,endpoint=False);s.rings([[(cx+r*math.cos(a),cy+r*math.sin(a),z) for a in t] for r,z in prof],m,sharp=sharp)
    def finish(s,out=None):
        a=bpy.data.meshes.new(s.name);a.from_pydata([(p[0]*I,p[1]*I,p[2]*I) for p in s.V],[],s.F)
        for m in s.mats:a.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        a.polygons.foreach_set('material_index',s.M);u=a.uv_layers.new(name='UVMap');u.data.foreach_set('uv',[c for f in s.UV for q in f for c in q]);a.polygons.foreach_set('use_smooth',[True]*len(s.F))
        at=a.attributes.new('sh','INT','FACE');at.data.foreach_set('value',s.sharp);a.update();b=bmesh.new();b.from_mesh(a);bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-6);bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges);L=b.faces.layers.int['sh'];bad=0;b.faces.index_update()
        for e in b.edges:
            if len(e.link_faces)==2:
                if e.calc_face_angle(0)>math.radians(max(f[L] for f in e.link_faces)):e.smooth=False
            else:bad+=1
        from collections import deque
        seen=set();neg=0                                     # every closed part must face outwards
        for f0 in b.faces:
            if f0.index in seen:continue
            q=deque([f0]);seen.add(f0.index);vol=0
            while q:
                f=q.popleft();vs=[v.co for v in f.verts];vol+=sum(vs[0].dot(vs[i].cross(vs[i+1])) for i in range(1,len(vs)-1))
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index not in seen:seen.add(g.index);q.append(g)
            neg+=vol<0
        bad=(bad,'parts inside out',neg);b.to_mesh(a);b.free();a.attributes.remove(a.attributes['sh']);a.validate();o=bpy.data.objects.new(s.name,a);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;os.makedirs(D+'/fbx',exist_ok=True)
        bpy.ops.export_scene.fbx(filepath=out or D+'/fbx/%s.fbx'%s.name,use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE');a.calc_loop_triangles();q=list(zip(*[v.co for v in a.vertices]))
        print('BUILT',s.name,len(a.loop_triangles),'tris, open edges',bad,'inches',[(round(min(c)/I,2),round(max(c)/I,2)) for c in q],s.mats);return o
