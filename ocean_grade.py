"""Reopen GLB, check the exported graded ground against the design on a 1 m lattice."""
import bpy as b, json, math, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bisect import bisect_right
from collections import Counter
base=Path(__file__).parent
before='--before' in sys.argv
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/('ocean_previous.glb' if before else 'ocean_site.glb')))
v=[];tris=[];support_tris=[]
topEdges=Counter()
faceEdges=Counter()
def design(x,y):
    x0=[540,607,666,719,764,820,846,890,935,970]
    y0=[-98.6,-77.7,-57.7,-39.9,-20.5,4.2,17.3,39.5,63,80]
    i=min(len(x0)-2,max(0,bisect_right(x0,x)-1))
    s=y0[i]+(x-x0[i])*(y0[i+1]-y0[i])/(x0[i+1]-x0[i])
    z=5-max(0,min(1,(x-545)/65))*1.75-max(0,min(1,(x-610)/250))*1.15
    return z+(4.25-z)*max(0,min(1,(y-s-9)/6))
def key(p,q):return tuple(sorted(((round(p.x,4),round(p.y,4)),(round(q.x,4),round(q.y,4)))))
for ob in b.context.selected_objects:
    m=ob.active_material.name
    if m not in ('Ocean pools','Lago vivo','Turia channel','Granite','Terra cotta','Planting','Sand','Tarmac','Concrete','Timber','Basalt'):continue
    ix=len(v)
    v.extend(ob.matrix_world@p.co for p in ob.data.vertices)
    for f in ob.data.polygons:
        t=[ix+i for i in f.vertices]
        vs=[v[i] for i in t]
        zs=[p.z for p in vs]
        if all(abs(z-4.29)<1e-4 for z in zs):
            for a,c in zip(vs,vs[1:]+vs[:1]):topEdges[key(a,c)]+=1
        elif any(abs(z-4.29)<1e-4 for z in zs):
            for a,c in zip(vs,vs[1:]+vs[:1]):
                if abs(a.z-4.29)<1e-4 and abs(c.z-4.29)<1e-4:faceEdges[key(a,c)]+=1
        if m in ('Ocean pools','Lago vivo','Turia channel') or (m=='Concrete' and all(abs(z-4.34)<1e-4 for z in zs)):
            support_tris.append(t)
            continue
        if m=='Basalt' or m=='Concrete' and (max(zs)>4.26 or max(zs)-min(zs)>.1 or all(abs(z-3.86)<1e-4 for z in zs)):continue
        if m=='Timber' and any(abs(z-4.25)>.02 for z in zs):continue
        if abs((vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized().z)<.1:continue
        tris.append(t)
tree=BVHTree.FromPolygons(v,tris,all_triangles=True)
failing=0;worst=(0,0,0);count=0
for x in range(480,971):
    for y in range(-112,294):
        hit=tree.ray_cast((x,y,15),(0,0,-1))[0]
        if hit is None:continue
        count+=1
        diff=abs(hit.z-design(x,y))
        if diff>worst[0]:worst=diff,x,y
        failing+=int(diff>=.05)
out={'samples':count,'maximum_error_m':worst[0],'worst_xy':worst[1:],'over_5cm':failing,'coping_edges':sum(n==1 for n in topEdges.values()),'coping_open_edges':sum(n==1 and not faceEdges[k] for k,n in topEdges.items())}
if not before:
    t=BVHTree.FromPolygons(v,tris+support_tris,all_triangles=True)
    rods=json.loads((base/'ocean_supports.json').read_text())
    d=json.loads((base/'ocean_data.json').read_text())
    for k in ('634990649','634990650','634992769','634992770','1111483946'):
        ring=d['ways'][k][:-1]
        rods.extend([['kiosk',x,y,4.25-(.6 if k=='1111483946' else .38)] for x,y in ring])
        rods.append(['kiosk',sum(x for x,y in ring)/len(ring),sum(y for x,y in ring)/len(ring),4.25-(.6 if k=='1111483946' else .38)])
    gaps=[]
    for kind,x,y,z in rods:
        hit=t.ray_cast((x,y,20),(0,0,-1))[0]
        if hit is None or hit.z<z-.002:gaps.append([kind,x,y,z,None if hit is None else hit.z])
    out['supports']=dict(Counter(r[0] for r in rods))
    out['gaps']=gaps
print(str(out)[:850])
(base/('ocean_grade_before.json' if before else 'ocean_grade.json')).write_text(json.dumps(out,indent=2))
if not before:
    assert count>100000 and worst[0]<.05 and failing==0,out
    assert out['coping_edges']==914 and out['coping_open_edges']==0,out
    assert out['supports']=={'tree':334,'post':288,'kiosk':36} and not gaps,out
