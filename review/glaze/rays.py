from pathlib import Path
import bpy as b, json,re
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(root/'ciutat.glb'))
deps=b.context.evaluated_depsgraph_get()
scene=b.context.scene
def vec(p):return Vector((p[0],-p[2],p[1]))
for i,pair in re.findall(r'^ ([1246]):(\[\[.*\]\])', (root/'viewer/app.js').read_text(),re.M):
    e,t=map(vec,json.loads(pair))
    hit,p,n,_,ob,_=scene.ray_cast(deps,e,(t-e).normalized())
    print('CAMERA',i,ob.name,ob.active_material.name,round((p-e).length,3),round(n.dot((e-t).normalized()),4),flush=True)
