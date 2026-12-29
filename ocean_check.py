"""Reopen the exported GLBs and probe surface levels and assembly seams."""
from pathlib import Path
import bpy as b,json,math,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
data=json.loads((base/'ocean_data.json').read_text())
def load(name):
    b.ops.import_scene.gltf(filepath=str(base/name))
    v=[];f=[];names=[];dups=Counter();faces=Counter()
    for obj in b.context.selected_objects:
        if obj.type!='MESH':continue
        assert not obj.data.validate(),obj.name
        assert len(obj.material_slots)==1
        n=len(v);v.extend(obj.matrix_world@p.co for p in obj.data.vertices)
        for tri in obj.data.polygons:
            p=tuple(n+i for i in tri.vertices);f.append(p)
            m=obj.active_material.name.split('.')[0];names.append(m);faces[m]+=1
            dups[tuple(sorted(tuple(round(k,4) for k in v[j]) for j in p))]+=1
    stats={'materials':dict(faces),'triangles':len(f),'duplicates':sum(x-1 for x in dups.values()),'bounds':[[round(min(x),4),round(max(x),4)] for x in zip(*v)]}
    tree=BVHTree.FromPolygons(v,f,all_triangles=True)
    def hit(x,y,z=15):
        p,_,i,_=tree.ray_cast((x,y,z),(0,0,-1))
        return [round(p.z,3),names[i]] if p else [None,None]
    return stats,hit
res,ocean=load('ocean_site.glb')
_,main=load('site.glb')
res['probes']={str((x,y)):ocean(x,y) for x,y in [(548,22),(662,9),(695,72),(732,141),(840,133),(843,176),(866,16),(695,29),(641,78),(606,16),(638,168),(666,-57),(790,60),(590,36),(662,100),(800,35),(812,240),(860,9),(635,160),(690,205)]}
res['road_seam']=[]
a=Vector((540,-90));c=Vector((544,-112))
for i in range(1,16):
    x,y=a.lerp(c,i/16)
    res['road_seam'].append([main(x-.02,y),ocean(x+.02,y),main(x+.02,y),ocean(x-.02,y)])
res['wall_seam']=[]
a=Vector((498,97));c=Vector((540,-90))
for i in range(1,16):
    x,y=a.lerp(c,i/16)
    res['wall_seam'].append([main(x-.02,y),ocean(x+.02,y),main(x+.02,y),ocean(x-.02,y)])
res['tabs']=[]
for way in [23433783,194346759,194346760,194346761,437061659,454324302,454324303,454324305,1111483948,1111483949,1111564649,454324308,454324307,454324306,454324304]:
    ring=data['ways'][str(way)];u,w=zip(*ring)
    hits=[(x,y) for x in range(math.ceil(min(u)),math.floor(max(u)),2) for y in range(math.ceil(min(w)),math.floor(max(w)),2) if sum(1 for (l,k),(p,q) in zip(ring,ring[1:]) if (k>y)!=(q>y) and x<(p-l)*(y-k)/(q-k)+l)%2 and ocean(x,y,4.2)[0]==4.]
    res['tabs'].append((way,len(hits),hits[len(hits)//2] if hits else None))
(base/'ocean_validation.json').write_text(json.dumps(res,indent=2))
for k,v in res.items():print(k,v)
assert not res['duplicates'] and len(res['materials'])==16
assert len(res['tabs'])==15 and all(n>0 for _,n,_ in res['tabs'])
for a,c,h,j in res['road_seam']:
    assert h[0] is None and j[0] is None
    assert abs(a[0]-c[0])<.005 and (a[1]=='Road deck')==(c[1]=='Tarmac')
for a,c,h,j in res['wall_seam']:
    assert h[0] is None and j[0] is None and a[0]==.25 and c[0]==4.25
for p,z in [((548,22),4.25),((662,9),4.25),((695,72),4.25),((732,141),4.25),((840,133),4.),((695,29),4.),((638,168),-.70)]:
    assert res['probes'][str(p)][0]==z,(p,res['probes'][str(p)])
print('Passed 15 basins, 30 shared-edge samples, 7 elevation controls and exported geometry checks.')
