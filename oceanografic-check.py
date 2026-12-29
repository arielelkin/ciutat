"""Test exported Oceanogràfic GLBs against the design targets."""
from pathlib import Path
import bpy as b, math, json, struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path(__file__).parent
def check(file):
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(file))
    data=file.read_bytes()
    meta=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    assert all(w in meta['asset']['copyright'] for w in ['OpenStreetMap','PNOA'])
    vertices=[];faces=[];unique=set()
    materials=set()
    for obj in b.context.scene.objects:
        if obj.type!='MESH':continue
        assert len(obj.material_slots)==1 and obj.active_material.name not in materials
        materials.add(obj.active_material.name)
        assert not obj.data.validate(verbose=True)
        k=len(vertices)
        vertices.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        for f in obj.data.polygons:
            assert f.area>1e-9,(obj.name,f.index,f.area)
            ix=tuple(k+j for j in f.vertices)
            key=tuple(sorted(tuple(vertices[p]) for p in ix))
            assert key not in unique,(obj.name,f.index,key)
            unique.add(key);faces.append(ix)
    tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    def roof(x,y):
        hit,normal,ix,d=tree.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),61)
        assert hit is not None,('no roof',x,y)
        return hit.z-4.25
    def test(x,y,h,tol=.25):
        z=roof(x,y)
        assert abs(z-h)<tol, (x,y,z,h)
        return z
    # Regression checks against design targets. See oceanografic-ortho.py for image controls.
    for x,y,n,angle,h,peak,r in [(659.30,7.34,3,48.5,11,21,14.45),(695.28,71.96,8,18.55,8,12,23)]:
        test(x+.07,y+.06,h)
        for i in range(n):
            t=math.radians(angle)+math.tau*i/n
            test(x+(r-.12)*math.cos(t),y+(r-.12)*math.sin(t),peak,.46)
            span=17.75 if n==8 else 30/math.sqrt(3)
            test(x+span*math.cos(t-math.pi/n),y+span*math.sin(t-math.pi/n),.25,.25)
    for x,y,h in [(731.42,137.51,11.5),(548.26,22.53,26),(904.3,200.3,17.05)]:test(x,y,h)
    # No spectator section should block the open centre of the pool.
    for x in range(826,848,3):
        for y in range(128,144,3):
            assert tree.ray_cast(Vector((x,y,45)),Vector((0,0,-1)),52)[0] is None
    print(file.name,'OK',len(materials),'materials',len(faces),'triangles')
    return len(faces)
near=check(base/'oceanografic.glb')
far=check(base/'oceanografic-distant.glb')
assert far/near<.25
print('PASS: both GLBs. Distant reduction %.1f%%' % (100*(1-far/near)))
