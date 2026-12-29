"""Independent registration, missing roof, mesh duplication and metadata tests."""
import bpy as b, json,struct
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
base=Path(__file__).parent
db=json.loads((base/'site.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/'ciutat.glb'))
obs=[o for o in b.context.scene.objects if o.type=='MESH']
def inside(x,y,p):
    return sum(1 for (u,v),(r,t) in zip(p,p[1:]+p[:1]) if (v>y)!=(t>y) and x<(r-u)*(y-v)/(t-v)+u)%2
lod={}
for name in ['ocean_site','oceanografic','oceanografic-distant','site','assut','hemisferic','agora','palau','museu','umbracle','ciutat','hemisferic-distant','umbracle-distant','museu-distant','palau-distant','ciutat-distant']:
    with (base/(name+'.glb')).open('rb') as f:
        header=f.read(20)
        meta=json.loads(f.read(struct.unpack_from('<I',header,12)[0]))
    assert 'OpenStreetMap' in meta['asset']['copyright'] and 'PNOA' in meta['asset']['copyright'],name
    assert all(not any(m.get('emissiveFactor',[])) for m in meta['materials']),name
    if name=='hemisferic-distant':
        assert len(meta['meshes'])<=8 and all(all(abs(v-1)<1e-5 for v in node.get('scale',[1,1,1])) for node in meta['nodes'])
    lod[name]=(sum(meta['accessors'][p['indices']]['count']//3 for m in meta['meshes'] for p in m['primitives']),len(meta['meshes']))
for key in ['hemisferic','umbracle','museu','palau','oceanografic','ciutat']:
    far=lod[key+'-distant']
    # Apply the reduction budget to the whole assembly except the
    # shared Oceanogràfic ground mesh, which has no distant variant.
    shared=lod['ocean_site'][0] if key=='ciutat' else 0
    assert far[0]-shared<(lod[key][0]-shared)*(.4 if key=='ciutat' else .25) and far[1]<=lod[key][1],(key,far,lod[key])
    print(key,'full / distant',lod[key],far)
print(len(lod),'GLB credits present, no emissive materials')
for o in obs:
    pts=[tuple(round(z,5) for z in o.matrix_world@v.co) for v in o.data.vertices]
    faces={tuple(sorted(pts[i] for i in p.vertices)) for p in o.data.polygons}
    assert len(faces)==len(o.data.polygons),(o.name,len(o.data.polygons)-len(faces))
print('No same-mesh duplicate triangles at 10 micrometre precision')
for name,w,mincoverage,minimum,maximum in [('agora',37523471,.98,69,71),('palau',23433773,.89,64,67),('hemisferic',23433774,.98,24,26),('museu',23433775,.98,53,54),('umbracle',23433784,.98,25,26),('assut',738978512,.95,125,127)]:
    group=[o for o in obs if o.name.startswith(name+'__')]
    vs=[];fs=[]
    for o in group:
        k=len(vs)
        vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
    assert minimum<=max(v.z for v in vs)<=maximum,name
    poly=db['ways'][str(w)]
    ax,ay=zip(*poly)
    coords=[(x,y) for x in range(int(min(ax)),int(max(ax))+1,2) for y in range(int(min(ay)),int(max(ay))+1,2) if inside(x,y,poly)]
    cx,cy=(min(ax)+max(ax))/2,(min(ay)+max(ay))/2
    def test(vertices,faces):
        tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
        def height(x,y):
            p=tree.ray_cast((x,y,180),(0,0,-1),185)[0]
            return p.z if p else -1
        coverage=sum(height(x,y)>=0 for x,y in coords)/len(coords)
        return coverage, max(height(cx+x,cy+y) for x in range(-4,5,2) for y in range(-4,5,2))
    frac,roof=test(vs,fs)
    print(name,round(frac*100,2),'% mapped polygon has a surface above Z0')
    assert frac>=mincoverage,name
    crest_min={'hemisferic':23,'agora':64,'umbracle':22,'museu':45,'assut':6,'palau':59}
    assert roof>=crest_min[name],(name,roof)
    print('Central survey patch maximum',roof)
    if name!='assut':
        missing=test(vs,[f for f in fs if not any(abs(vs[j].x-cx)<6 and abs(vs[j].y-cy)<6 and vs[j].z>=crest_min[name]-1 for j in f)])[1]
        assert missing<crest_min[name],(name,missing)
        print(name,'rejected missing central roof',missing)
    if name=='hemisferic':
        assert roof>23
        shifted=test([v+Vector((10,0,0)) for v in vs],fs)[0]
        hole=test(vs,[f for f in fs if not any(abs(vs[j].x)<5 and abs(vs[j].y)<5 and vs[j].z>18 for j in f)])[1]
        assert shifted<mincoverage and hole<23
        print('Rejected simulated 10m shift and missing central roof',shifted,hole)

# Compare each assembled component with independently registered samples
# from the individual exports, including translations and yaw controls.
from mathutils import Matrix
from math import radians
from mathutils.kdtree import KDTree
for name,loc in dict(ocean_site=(0,0,0),oceanografic=(0,0,0),hemisferic=(0,0,0),palau=(-231.32,.87,0),museu=(209.94,53.72,0),assut=(0,0,0),agora=(470.47,-.69,.25),umbracle=(105.48,-107.13,7.25)).items():
    group=[o for o in obs if o.name.startswith(name+'__')]
    vs=[o.matrix_world@v.co for o in group for v in o.data.vertices]
    kd=KDTree(len(vs))
    for k,v in enumerate(vs):kd.insert(v,k)
    kd.balance()
    b.ops.object.select_all(action='DESELECT')
    b.ops.import_scene.gltf(filepath=str(base/(name+'.glb')))
    raw=[o.matrix_world@v.co for o in b.context.selected_objects if o.type=='MESH' for v in o.data.vertices]
    pivot=Vector((412,74,0)) if name=='assut' else Vector((0,0,0))
    def error(dx,angle):
        rot=Matrix.Rotation(radians(angle),3,'Z')
        move=Vector(loc)+Vector((dx,0,0))+pivot
        return max(kd.find(rot@(v-pivot)+move)[2] for v in raw[::max(1,len(raw)//500)])
    tests=[error(0,0),error(5,0),error(0,3)]
    print(name,'registration maximum error in metres, actual / 5 m shift / 3° yaw',tests)
    assert tests[0]<.005 and min(tests[1:])>.1

# Compare distant world extents to the close geometry independently of the
# distant assembly manifest. Check both the standalone and combined files.
def world_bounds(objects):
    vs=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    return [edge(values) for values in zip(*vs) for edge in (min,max)]
close={name:world_bounds([o for o in obs if o.name.startswith(name+'__')]) for name in lod if name in ('ocean_site','oceanografic','site','palau','hemisferic','agora','museu','umbracle','assut')}
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/'ciutat-distant.glb'))
far_obs=list(b.context.selected_objects)
for name,expected in close.items():
    group=[o for o in far_obs if o.name.startswith(name+'__')]
    measured=world_bounds(group)
    delta=max(abs(a-c) for a,c in zip(expected,measured))
    print('Distant envelope',name,delta)
    assert delta<1.0,('distant envelope',name,delta)
    if name not in ('palau','hemisferic','museu','umbracle','oceanografic'):continue
    b.ops.object.select_all(action='DESELECT')
    b.ops.import_scene.gltf(filepath=str(base/(name+'-distant.glb')))
    raw=list(b.context.selected_objects)
    loc={'oceanografic':(0,0,0),'palau':(-231.32,.87,0),'hemisferic':(0,0,0),'museu':(209.94,53.72,0),'umbracle':(105.48,-107.13,7.25)}[name]
    assert max(abs(a+loc[i//2]-c) for i,(a,c) in enumerate(zip(world_bounds(raw),measured)))<.005,name
    if name=='hemisferic':
        edge=min(v.co.z for o in raw if o.active_material.name.startswith('Trencadis') for v in o.data.vertices)
        assert any(abs(v.co.z-1.01)<.001 and abs(v.co.xy.length-16.5)<.001 for o in raw if o.active_material.name.startswith('Porcelain') for v in o.data.vertices)
        assert edge<=1.01
