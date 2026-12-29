"""Blender headless test of the actual exported museum, independent of generator."""
from pathlib import Path
import bpy as b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(Path(__file__).with_name('museu.glb')))
verts,faces=[],[]
for o in b.context.scene.objects:
    if o.type!='MESH':continue
    k=len(verts)
    verts.extend(o.matrix_world@v.co for v in o.data.vertices)
    faces.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
def ray(pt,dir,d):return tree.ray_cast(Vector(pt),Vector(dir),d)[0]
for sign in [-1,1]:
    # Both lanes and the centre must clear the balcony. Confirm that rays
    # are high enough to pass over a real landing rather than an empty gap.
    for x in [91.6,92.5,93.5,94.5,95.5,96.5,97.5,98.5,99.4]:
        for y in [-51.22,-50.5,-49.4]:
            floor=ray((sign*x,y,17.8),(0,0,-1),.6)
            assert floor is not None and 17.39<floor.z<17.5,(sign,x,y,floor)
        for z in [17.58,17.9,18.3,18.85,19.35]:
            hit=ray((sign*x,-52.3,z),(0,1,0),4.4)
            assert hit is None,('blocked',sign,x,z,hit)
    # Negative control. A lateral move from the stair head should hit the
    # retained parapet, confirming a regression would be caught.
    assert ray((sign*86,-52.3,17.9),(0,1,0),4.4) is not None
    # The notch must be open alongside the support and solid just behind it.
    assert ray((sign*114,21.5,7.2),(0,0,-1),1) is None
    assert ray((sign*114,27.5,7.2),(0,0,-1),1) is not None
print('PASS: 90 clear stair-head rays, 54 landing contacts, two parapet controls, two notches and rear slabs')
# Check both foot risers in model space. The left and right first steps
# should be one riser above the shared paved datum.
for s in (-1,1):
    for x in (93,98):
        pt=ray((s*x,-95.91,.8),(0,0,-1),.6)
        assert pt and abs(pt.z-(.25+(17.4-.25)/99))<.001,pt
        pt=ray((s*x,-96.2,.26),(0,1,0),.3)
        assert pt and abs(pt.y+96)<.002,pt
print('PASS: both stair feet have a vertical riser to the +0.25 m promenade')
# Check the centre and edges of OSM way 1364970647 below the terrace.
for y in range(95,106):
    for dx in (-1.4,0,1.4):
        x=318.418-(y-83.08)*.364/21.711+dx
        assert ray((x-209.94,y-53.72,.27),(0,0,1),2.3) is None,(x,y)
print('PASS: east support clear of pedestrian route')
if '--site' in __import__('sys').argv:
    # Deliberately test all relevant geometry together in world coordinates
    # so a covered stairwell cannot pass a landmark-only test.
    import math
    for name,offset in [('site',(0,0,0)),('umbracle',(105.48,-107.13,7.25))]:
        b.ops.wm.read_factory_settings(use_empty=True)
        b.ops.import_scene.gltf(filepath=str(Path(__file__).with_name(name+'.glb')))
        if name=='site':
            verts=[v+Vector((209.94,53.72,0)) for v in verts]
        for o in b.context.scene.objects:
            if o.type!='MESH':continue
            k=len(verts)
            verts.extend(o.matrix_world@v.co+Vector(offset) for v in o.data.vertices)
            faces.extend(tuple(k+j for j in p.vertices) for p in o.data.polygons)
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    for s in (-1,1):
        for x in (92,94,97,99):
            for y in (-42.48,-42.85,-35,-16,0):
                p=ray((209.94+s*x,y,.36),(0,0,-1),.38)
                assert p and abs(p.z-.25)<.018,(s,x,y,p)
        for j in range(48):
            a=math.pi/2+s*(.48+(j+.5)*5.22/48)
            x=105.48+s*167.55+6.6*math.cos(a)
            y=-94.08+6.6*math.sin(a)
            p=ray((x,y,7.29),(0,0,-1),7.3)
            assert p and abs(p.z-(7.25-(j+1)*7/49))<.004,(s,j,p)
    print('PASS: 40 museum causeway contacts, 96 unobstructed Umbracle spiral treads with site included')

# The screen and two end branches on each frame flare at their far end.
# Check the actual end rings, avoiding duplicated GLB seam vertices.
from mathutils.kdtree import KDTree
for file in ('museu','museu-distant'):
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(Path(__file__).with_name(file+'.glb')))
    obj=next(o for o in b.context.scene.objects if o.active_material.name=='Ceramic')
    kd=KDTree(len(obj.data.vertices))
    for j,v in enumerate(obj.data.vertices):kd.insert(obj.matrix_world@v.co,j)
    kd.balance()
    for x in range(-100,101,10):
        for dx,z,r in [(-5,28,.64),(5,28,.64),(0,33.3,.62)]:
            p=Vector((x+dx,-32,z))
            axis=(p-Vector((x,-40,36))).normalized()
            ring={tuple(round(a,4) for a in v) for v,i,d in kd.find_range(p,r+.002)
                  if abs(d-r)<.001 and abs(axis.dot(v-p))<.001}
            assert len(ring)>=4,(file,p,len(ring))
    print('PASS: all 63 tapered end rings',file)
