"""Reimport and audit both GLBs. Run with blender -b -P palau_agora_checks.py."""
import bpy as b, json, struct
from pathlib import Path
from collections import Counter
from math import *
from mathutils import Vector
base=Path(__file__).parent
for name in ['agora','palau','palau-distant']:
    file=base/(name+'.glb')
    raw=file.read_bytes()
    meta=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    print(meta['asset'])
    c=meta['asset']['copyright']
    assert 'OpenStreetMap' in c and 'Instituto Geográfico Nacional' in c
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(file))
    obs=[o for o in b.context.scene.objects if o.type=='MESH']
    pts=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
    print(name,len(obs),sum(len(o.data.polygons) for o in obs),[(min(a),max(a),max(a)-min(a)) for a in zip(*pts)])
    if name=='agora':
        edges=Counter()
        assert not any(all(abs(o.data.vertices[i].co.z)<.001 for i in f.vertices)
                       for o in obs for f in o.data.polygons)
        assert any(abs(v.z+.1)<.0001 for v in pts)
        tris=set()
        directed=Counter()
        for o in obs:
            # Weld by 0.1 mm coordinates in the aligned local frame.
            v=[tuple(round(k,4) for k in a.co) for a in o.data.vertices]
            for f in o.data.polygons:
                t=[v[i] for i in f.vertices]
                key=tuple(sorted(t))
                assert key not in tris
                tris.add(key)
                for a,c in zip(t,t[1:]+t[:1]):
                    edge=tuple(sorted((a,c)))
                    directed[a,c]+=1
                    edges[edge]+=1
        print('Boundary edges',sum(x==1 for x in edges.values()))
        bad=[edge for edge,n in directed.items() if directed[edge[::-1]]!=n]
        print("nonmanifold",[(e,n)for e,n in edges.items() if n!=2][:4])
        print('Mismatched directed edges',len(bad),bad[:8])
        assert all(n==2 for n in edges.values()) and not bad
    else:
        assert min(p.z for p in pts)>-.0001
        assert not any(all(abs(o.data.vertices[i].co.z-.25)<.02 for i in f.vertices) for o in obs for f in o.data.polygons if o.name.startswith('Formwork'))
        for o in obs:
            if o.name.startswith('Feather'):
                seat=[o.matrix_world@v.co for v in o.data.vertices if (o.matrix_world@v.co).x<-110]
                assert abs(min(p.z for p in seat)-.60)<.001
                assert all(((p.x+115.7)/5)**2+(p.y/4)**2<1 for p in seat if p.z<.651)
        if name.endswith('-distant'):
            assert abs(max(p.z for p in pts)-65.7)<.1
            assert len(obs)<=7 and sum(len(o.data.polygons) for o in obs)<20000
            continue
        assert abs(max(p.z for p in pts)-65.7)<.005
        scene=b.context.scene
        deps=b.context.evaluated_depsgraph_get()
        # Vertical sampling over the centre band. Filter out the lower roof.
        for side in (-1,1):
            count=0
            for i in range(-300,300):
                hit,p,_,_,o,_=scene.ray_cast(deps,(i*.05,side*2.1,100),(0,0,-1))
                if hit and o.name.startswith('Feather'):count+=1
            print('Centre slot obstruction',count/600)
            assert .4<count/600<.62
