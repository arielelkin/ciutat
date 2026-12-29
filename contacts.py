"""Cross-landmark GLB checks. Includes inclined near-parallel faces."""
import bpy as b,json,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
base=Path(__file__).resolve().parent
suffix='-distant' if '--distant' in sys.argv else ''
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/f'ciutat{suffix}.glb'))
obs=[o for o in b.context.scene.objects if o.type=='MESH']
trees={}
for name in sorted({o.name.split('__')[0] for o in obs}):
    vs=[];fs=[];labels=[]
    for o in obs:
        if not o.name.startswith(name+'__'):continue
        n=len(vs)
        vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(n+i for i in f.vertices) for f in o.data.polygons)
        labels.extend([o.name]*len(o.data.polygons))
    trees[name]=(None,vs,fs,labels)
def normal(p):return (p[1]-p[0]).cross(p[2]-p[0]).normalized()
def overlap(a,c):
    u=normal(a);v=normal(c)
    if abs(u.dot(v))<.999:return False
    if max(abs(u.dot(p-a[0])) for p in c)>.020 or max(abs(v.dot(p-c[0])) for p in a)>.020:return False
    for ring in [a,c]:
        for p,q in zip(ring,ring[1:]+ring[:1]):
            axis=u.cross(q-p).normalized()
            aa=[(r-p).dot(axis) for r in a];cc=[(r-p).dot(axis) for r in c]
            if min(max(aa),max(cc))-max(min(aa),min(cc))<.0002:return False
    return True
# Blender's BVH.overlap ignores coplanar faces. Use inclusive 3-D
# boxes and an axis sweep, with a vectorized narrow-phase filter.
import numpy as np
from collections import defaultdict
def broad(a,c):
    bucket=defaultdict(list)
    lo=np.minimum(a.min(axis=1),a.max(axis=1))-.0201;hi=a.max(axis=1)+.0201
    otherlo=c.min(axis=1);otherhi=c.max(axis=1)
    def cells(low,high):
        low=np.floor(low/5).astype(int);high=np.floor(high/5).astype(int)
        for k,((x,y,z),(u,v,w)) in enumerate(zip(low,high)):
            for xx in range(x,u+1):
                for yy in range(y,v+1):
                    for zz in range(z,w+1):
                        yield (xx,yy,zz),k
    selected=np.where(((hi>=otherlo.min(axis=0))&(lo<=otherhi.max(axis=0))).all(axis=1))[0]
    for key,k in cells(lo[selected],hi[selected]):bucket[key].append(selected[k])
    selected=np.where(((otherhi>=lo.min(axis=0))&(otherlo<=hi.max(axis=0))).all(axis=1))[0]
    for key,k in cells(otherlo[selected],otherhi[selected]):
        if key not in bucket:continue
        bucket[key]=np.asarray(bucket[key])
        ids=bucket[key]
        j=selected[k]
        good=ids[((hi[ids]>=otherlo[j])&(lo[ids]<=otherhi[j])).all(axis=1)]
        for idx in good:yield (idx,j)
assert overlap([Vector((0,0,0)),Vector((1,0,0)),Vector((0,1,0))],[Vector((0,0,.01)),Vector((1,0,.01)),Vector((0,1,.01))])
arr={n:np.array(v)[np.array(f)] for n,(_,v,f,_) in trees.items()}
out={}
for i,j in combinations(trees,2):
    ta,va,fa,la=trees[i]
    tb,vb,fb,lb=trees[j]
    if (arr[i].min(axis=(0,1))>arr[j].max(axis=(0,1))+.02).any() or (arr[j].min(axis=(0,1))>arr[i].max(axis=(0,1))+.02).any():continue
    for k,l in set(broad(arr[i],arr[j])):
        a=[va[m] for m in fa[k]];c=[vb[m] for m in fb[l]]
        if not overlap(a,c):continue
        key=la[k]+' / '+lb[l]
        r=out.setdefault(key,dict(count=0,examples=[]))
        r['count']+=1
        if len(r['examples'])<3:r['examples'].append([[round(z,3) for z in sum(t,Vector())/3] for t in (a,c)])
print('Near-coplanar',out)
(base/f'contacts{suffix}.json').write_text(json.dumps(out,indent=2))
assert not out, "Check contacts.json for competing surfaces"
