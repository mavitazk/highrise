"""Blender: the hallways without the large plain blocks, and one plain block per home with its front door, so each block can be swapped for a real home later.
blender -b --factory-startup -P blocks.py            reads fbx/SM_Hallway_*_v*.fbx (exported from Unreal), writes the new ones beside them. move.py loads them.
Metres as in the old hallway script: x as in Unreal, y the other way round (Unreal y -2266 = 22.66 here)."""
import bpy,bmesh,os,json
from mathutils import Vector
F=os.path.dirname(os.path.abspath(__file__))+'/fbx/'
# new hallway: old one, boxes to take out (x0, x1, y0, y1): everything that lies wholly inside goes
HALLS={'SM_Hallway_Lower_v6':('SM_Hallway_Lower_v5',[(28.80,38.50,10.10,19.60)]),
 'SM_Hallway_Upper_v5':('SM_Hallway_Upper_v4',[(0.0,9.471,20.0,26.8),(9.46,9.54,21.4,22.6)])}
# block: hallway the door is copied from, that door (x0, x1, y0, y1), box, middle of the door. 4110's door is where 4704.json (its mirror image) has it, 397.7 cm from the wall of 09
BLOCKS={'SM_Block_4110':('SM_Hallway_Lower_v5',(28.80,28.92,14.2,15.4),(28.91,38.42,17.370,26.639),22.663),
# 03 and 04 on 47 to 52: the space between 02 and 05, halved as on the website's map. The door of 04 as in 4704.json; 4703 is nearly L10 mirrored, so its door is near the middle too
 'SM_Block_4703':('SM_Hallway_Upper_v4',(9.46,9.54,21.4,22.6),(0.03,9.47,10.563,18.76),14.4),
 'SM_Block_4704':('SM_Hallway_Upper_v4',(9.46,9.54,21.4,22.6),(0.03,9.47,18.76,26.786),22.74)}
# the level of 56 and 57 round 5603: one block per home and one for the hallway, from the outlines in homes.json (0 to 1000), stretched to our tower and to the walls of U03 in its new place
TOP=dict(floor=56,skip='5603',high=3.307,x={268:10.029},y={633:13.846,384:23.345})
def load(n):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=F+n+'.fbx');[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('UCX_') or o.type!='MESH']
    o=bpy.data.objects[n];o.data.transform(o.matrix_world);o.matrix_world.identity();return o
def save(o,n):
    o.name=o.data.name=n;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.material_slot_remove_unused()
    bpy.ops.export_scene.fbx(filepath=F+n+'.fbx',use_selection=True,mesh_smooth_type='FACE',use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,axis_forward='-Z',axis_up='Y')
    v=[a.co for a in o.data.vertices];print('BUILT',n,len(o.data.polygons),'faces',[round(f(a[i] for a in v),3) for i in range(3) for f in(min,max)],[m.name for m in o.data.materials])
def inside(f,b,e=.001):return all(b[0]-e<=v.co.x<=b[1]+e and b[2]-e<=v.co.y<=b[3]+e for v in f.verts)
def islands(bm):
    # loose parts by position: the import splits every face
    par={};key=lambda v:tuple(round(c,4) for c in v.co)
    def fd(a):
        while par[a]!=a:a=par[a]
        return a
    for v in bm.verts:par.setdefault(key(v),key(v))
    for f in bm.faces:
        for v in f.verts[1:]:par[fd(key(v))]=fd(key(f.verts[0]))
    G={}
    for f in bm.faces:G.setdefault(fd(key(f.verts[0])),[]).append(f)
    return list(G.values())
def keep(o,test):
    bm=bmesh.new();bm.from_mesh(o.data);gone=[f for g in islands(bm) if not test(g) for f in g];bmesh.ops.delete(bm,geom=gone,context='FACES');bm.to_mesh(o.data);bm.free();return len(gone)
for n,(old,boxes) in HALLS.items():
    o=load(old);k=keep(o,lambda g:not any(all(inside(f,b) for f in g) for b in boxes));print('BUILT',n,'took out',k,'faces');save(o,n)
for n,(hall,door,box,mid) in BLOCKS.items():
    o=load(hall);keep(o,lambda g:all(inside(f,door) for f in g) and max(v.co.z for f in g for v in f.verts)<2.6)
    y=[v.co.y for v in o.data.vertices];o.data.transform(__import__('mathutils').Matrix.Translation((0,mid-(min(y)+max(y))/2,0)))
    me=bpy.data.meshes.new('box');x0,x1,y0,y1=box;v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(0,3.05)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    me.uv_layers.new(name=o.data.uv_layers[0].name);me.materials.append(bpy.data.materials['Wall_Paint']);b=bpy.data.objects.new('box',me);bpy.context.scene.collection.objects.link(b)
    bpy.ops.object.select_all(action='DESELECT');b.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();save(o,n)

D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/homes.json',encoding='utf8'))['plans'];H={n.split('-')[0]:d['outline'] for n,d in D.items() if d['floors'][0]<=TOP['floor']<=d['floors'][1]};assert TOP['skip'] in H and len(H)==8,sorted(H)
X=sorted({0,1000}|{p[0] for o in H.values() for p in o});Y=sorted({0,1000}|{p[1] for o in H.values() for p in o});mx=lambda v:TOP['x'].get(v,.03+v/1000*38.39);my=lambda v:TOP['y'].get(v,38.37-v/1000*38.34)
def within(o,x,y):
    n=False
    for (a,b),(c,d) in zip(o,o[1:]+o[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:n=not n
    return n
own={}
for i in range(len(X)-1):
    for j in range(len(Y)-1):
        c=[n for n,o in H.items() if within(o,(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2)];assert len(c)<2,c;own[i,j]=c[0] if c else '56_Hallway'
for n in sorted(set(own.values())-{TOP['skip']}):
    bpy.ops.wm.read_factory_settings(use_empty=True);v=[];q=[]
    def quad(*p):q.append(tuple(range(len(v),len(v)+4)));v.extend(p)
    for (i,j),w in own.items():
        if w!=n:continue
        a,b,c,d=mx(X[i]),mx(X[i+1]),my(Y[j+1]),my(Y[j]);z=TOP['high'];o=lambda i,j:own.get((i,j))!=n      # x from a to b, y from c to d
        quad((a,c,z),(b,c,z),(b,d,z),(a,d,z));quad((a,c,0),(a,d,0),(b,d,0),(b,c,0))
        if o(i-1,j):quad((a,c,0),(a,c,z),(a,d,z),(a,d,0))
        if o(i+1,j):quad((b,c,0),(b,d,0),(b,d,z),(b,c,z))
        if o(i,j+1):quad((a,c,0),(b,c,0),(b,c,z),(a,c,z))
        if o(i,j-1):quad((a,d,0),(a,d,z),(b,d,z),(b,d,0))
    me=bpy.data.meshes.new('b');me.from_pydata(v,[],q);me.uv_layers.new(name='UVMap');me.materials.append(bpy.data.materials.new('Wall_Paint'));o_=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o_);save(o_,'SM_Block_'+n)
