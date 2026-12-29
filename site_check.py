"""Verify site export geometry and generate visual checks for bridge and arcade."""
import bpy as b, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/'site.glb'))
verts=[];polys=[];flat=[];centres=[]
for obj in b.context.scene.objects:
    if obj.type!='MESH': continue
    idx=len(verts)
    verts.extend(obj.matrix_world@p.co for p in obj.data.vertices)
    for p in obj.data.polygons:
        face=tuple(i+idx for i in p.vertices)
        polys.append(face)
        vs=[verts[i] for i in face]
        if max(x.z for x in vs)-min(x.z for x in vs)<.00001:
            flat.append(face)
            centres.append(tuple(sum(x[i] for x in vs)/3 for i in range(3)))
tree=BVHTree.FromPolygons(verts,polys,all_triangles=True)
pier_heads=json.loads((base/'site_contacts.json').read_text())
level=__import__('runpy').run_path(str(base/'levels.py'))['top_level']
# Recover the two original intrados rows of each bay from the final export.
from mathutils.kdtree import KDTree
kd=KDTree(len(verts))
for i,v in enumerate(verts):kd.insert(v,i)
kd.balance()
for bay in range(19):
    for inset in (0,2.45):
        heights=[]
        for j in range(15):
            t=(bay+.5*(1-math.cos(j*math.pi/14)))/19
            x,y=Vector((-324+190*t,-29.3-43*(2*t-t*t)))-inset*Vector((86*(1-t),190)).normalized()
            z=.25+7.05*math.sin(math.pi*j/14)**.82
            z+=(level(x,y)-8.5)*min(1,(z-.25)/6.75)
            p,_,distance=kd.find((x,y,z))
            assert distance<.001,(bay,inset,j,p,distance)
            heights.append(p.z)
        assert all((heights[j+1]-heights[j])*(6.5-j)>0 for j in range(14)),(bay,heights)
print('Passed all 38 arch profiles')
for x,y,z in pier_heads:
    soffit=level(x,y)-1.2
    hit=tree.ray_cast((x,y,soffit-.01),(0,0,1),.015)
    assert hit[0] is not None and abs(hit[0].z-soffit)<1e-4,(x,y,hit)
def overlaps(a,c):
    for tri in [a,c]:
        for u,v in zip(tri,tri[1:]+tri[:1]):
            dx=v.y-u.y;dy=u.x-v.x
            pa=[dx*(p.x-u.x)+dy*(p.y-u.y) for p in a]
            pc=[dx*(p.x-u.x)+dy*(p.y-u.y) for p in c]
            if min(max(pa),max(pc))-max(min(pa),min(pc))<=.0001*math.hypot(dx,dy):return False
    return True
# Sweep all horizontal triangles, using strict separating-axis tests for positive overlap.
boxes=[]
for i,face in enumerate(flat):
    pts=[verts[j] for j in face]
    boxes.append((min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts),pts[0].z,i))
active=[];errors=[]
for box in sorted(boxes):
    x,X,y,Y,z,i=box
    active=[p for p in active if p[1]>x]
    for _,_,b0,b1,h,j in active:
        if b0>=Y or b1<=y or abs(z-h)>=.01999:continue
        if overlaps([verts[k] for k in flat[i]],[verts[k] for k in flat[j]]):
            errors.append((centres[i],centres[j]))
    active.append(box)
report=dict(pier_contacts=len(pier_heads),horizontal_triangles=len(flat),overlaps=len(errors),samples=errors[:12],by_z=__import__('collections').Counter(round(p[0][2],3) for p in errors))
print('Verification',report)
(base/'site_result.json').write_text(json.dumps(report,indent=2))
s=b.context.scene
s.world=b.data.worlds.new("Sky")
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.67,.91,1)
b.ops.object.light_add(type="SUN",rotation=(.56,-.44,-.1))
b.context.object.data.energy=3
b.ops.object.camera_add()
cam=b.context.object
s.camera=cam
cam.data.clip_end=1600
s.render.engine="CYCLES";s.cycles.samples=3;s.cycles.use_denoising=True
s.render.resolution_x=960;s.render.resolution_y=480;s.render.resolution_percentage=100
for name,eye,target,lens in [('bridge',(-110,1,1.8),(-97,12,6),18),('arcade',(-275,6,13),(-208,-56,3),34),('west',(-389,-350,183),(-198,-47,0),38)]:
    cam.location=eye
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    s.render.filepath=str(base/('site_'+name+'.png'))
    b.ops.render.render(write_still=True)
assert not errors,report
