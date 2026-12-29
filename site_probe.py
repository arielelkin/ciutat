import bpy as b,json,math,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
def load(file):
    b.ops.import_scene.gltf(filepath=str(base/file))
    pts=[];f=[];names=[]
    for o in b.context.selected_objects:
        if o.type!='MESH':continue
        n=len(pts)
        pts.extend(o.matrix_world@p.co for p in o.data.vertices)
        for t in o.data.polygons:
            f.append(tuple(n+i for i in t.vertices));names.append(o.active_material.name)
    tree=BVHTree.FromPolygons(pts,f,all_triangles=True)
    def hit(x,y,z=15):
        p,_,i,_=tree.ray_cast((x,y,z),(0,0,-1))
        return (round(p.z,4),names[i]) if p else (None,None)
    return hit
site=load('site.glb')
def rings(x,y):
    return [site(x+r*math.cos(a*math.pi/12),y+r*math.sin(a*math.pi/12)) for a in range(24) for r in [1,3,5,7.9]]
deck=[site(x,y) for x in range(-74,286) for y in range(-125,-78)]
stairs=[[site(c+x,-42.28+y) for x in [-4.35,-3,0,3,4.35] for y in [-.5,0,.5,1.5,4,10,20,30,40]] for c in [114.44,305.44]]
results=dict(upper_deck_samples=len(deck),upper_hits=sum(h[0]>6 for h in deck),stairwells=[sorted(set(rings(x,-94.08))) for x in [-62.07,273.03]],stairs=[sorted(set(h)) for h in stairs],axis=[site(x,0) for x in range(115,308,10)])
assut=load('assut.glb')
p,q=json.load(open(base/'site.json'))['ways']['738978514']
ux,uy=[(i-j)/math.dist(p,q) for i,j in zip(p,q)]
def xy(x,y):return q[0]+x*uy+y*ux,q[1]-x*ux+y*uy
results['approach']=[(x,site(*xy(x,.04)),assut(*xy(x,.04))) for x in [-19,-10,0,10,19]]
results['bases']=[(x,y,site(*xy(x,y)),assut(*xy(x,y),.22)) for x in [-6,6] for y in [12,45,250,297,339]]+[(0,90,site(*xy(0,90)),assut(*xy(0,90),.22))]
results["landing"]=[(x,site(*xy(x,-.04)),assut(*xy(x,.04))) for x in [-19,-10,0,10,19]]
if "--before" not in sys.argv:
    assert results["upper_hits"]==0 and all(set(h)=={(.25,"Limestone")} for h in results["stairwells"])
    assert all(all(hit[0]==.25 for hit in flight) for flight in stairs),results["stairs"]
    assert all(h[0]<g[0] for _,_,g,h in results["bases"])
    assert all(g[0]<1 for _,g,h in results["approach"])
    assert all(abs(g[0]-h[0])<.05 for _,g,h in results["landing"])
print(results)
file='site_before.json' if '--before' in sys.argv else 'site_after.json'
(base/file).write_text(json.dumps(results,indent=2))
for x,y in [(-106.5,-13),(-112,32)]:assert site(x,y)[0]<6
for x,y in [(-119,-13),(-94,-13),(-124,32),(-99,32)]:assert site(x,y)[1]=='Road deck'
for x,y in [(460,-120.82),(460,-127.95),(520,-102.03),(520,-109.3)]:
    assert site(x,y)[1] in ('Road deck','Ivory coping'),(x,y,site(x,y))
print('Passed Montolivet median, deck and Eduardo Primo Yúfera carriageway checks')
