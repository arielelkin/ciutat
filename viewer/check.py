"""Check the camera segments recorded by the browser against the GLB."""
from pathlib import Path
import bpy as b,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(Path(__file__).resolve().parents[1]/('ciutat-distant.glb' if sys.argv[-1]=='light' else 'ciutat.glb')))
for path in [p for p in sys.argv[sys.argv.index('--')+1:] if p.endswith('.json')]:
    pts=json.loads(Path(path).read_text())
    hits=[]
    for o in b.context.scene.objects:
        if o.type!='MESH':continue
        tree=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=True)
        for (t,(x,y,z)),(_,(u,v,w)) in zip(pts,pts[1:]):
            a=Vector((x,-z,y));d=Vector((u,-w,v))-a
            if d.length<.00001:continue
            hit=tree.ray_cast(a,d.normalized(),d.length)
            if hit[0]!=None:hits.append((t,o.name,tuple(hit[0])))
    print('Tour check',path,len(pts),len(hits),hits[:6])
    assert not hits,'Flight intersects the campus'
