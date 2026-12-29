"""Check the combined GLB independently after export, per component."""
from pathlib import Path
import bpy as b,json,math,sys
suffix="-distant" if "--distant" in sys.argv else ""
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/f'ciutat{suffix}.glb'))
obs=[o for o in b.context.scene.objects if o.type=='MESH']
stats=json.loads((base/f'bounds{suffix}.json').read_text())
assert set(stats)=={'ocean_site','oceanografic','site','assut','agora','palau','hemisferic','museu','umbracle'}
count=sum(len(o.data.polygons) for o in obs)
assert count==sum(v['triangles'] for v in stats.values())
for name,item in stats.items():
    group=[o for o in obs if o.name.startswith(name+'__')]
    assert len(group)==item['meshes']>0,name
    assert sum(len(o.data.polygons) for o in group)==item['triangles'],name
    for o in group:
        assert not o.data.validate()
        assert all(math.isfinite(x) for v in o.data.vertices for x in v.co)
        assert all(f.area>0 for f in o.data.polygons),o.name
    for k,xyz in enumerate(zip(*(o.matrix_world@v.co for o in group for v in o.data.vertices))):
        assert abs(min(xyz)-item['bounds'][k][0])<.002,(name,k,min(xyz))
        assert abs(max(xyz)-item['bounds'][k][1])<.002,(name,k,max(xyz))
print('Verified',count,'triangles in',len(obs),'meshes')
