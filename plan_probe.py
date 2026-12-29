"""Measure garden visibility and northern terrace overhang in the exported scene."""
import bpy as b, math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
def load(name):
    b.ops.object.select_all(action='DESELECT')
    b.ops.import_scene.gltf(filepath=str(base/(name+'.glb')))
    return {o.name:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=True) for o in b.context.selected_objects if o.type=='MESH'}
def top(model,x,y):
    return max(((p.z,name) for name,tree in model.items() if (p:=tree.ray_cast((x,y,100),(0,0,-1))[0])),default=(-1,'absent'))
palau=load('palau')
print('Plant centres seen from above', Counter(top(palau,51*math.cos(a),30*math.sin(a))[1] for i in range(82) if abs(math.cos(i*math.tau/82))<.71 for j in range(3) for a in [i*math.tau/82+j*.025]))
site=load('site')
print('Northern terrace end plates over',Counter(top(site,209.94+s*(x+.5),53.72+y+.5)[1] for s in (-1,1) for x in range(100,120) for y in range(20,58) if not (113.4<x+.5<118.25 and y+.5<26.2)))
