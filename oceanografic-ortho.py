"""Planimetric control against the unrotated IGN PNOA raster. Standard Python."""
from pathlib import Path
from math import cos,sin,radians,atan2,dist,sqrt
from statistics import median,mean
import json,struct,hashlib,itertools,collections
base=Path(__file__).resolve().parent
url='https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=OI.OrthoimageCoverage&STYLES=&SRS=EPSG:4326&BBOX=-0.3500,39.448,-0.3420,39.457&WIDTH=2066&HEIGHT=2998&FORMAT=image/jpeg'
digest='e96aa79c2338d5270ed4f1760ead2f27e076bec2b330d7028e1210955eef53b8'
# Manual image observations on native north-up JPEG. Pixel origin top left.
# Entrance supports are the THREE sharp plan tips. The raised entrance
# crests curve away from the aerial view and are less certain.
pixels={
    'entrance feet':[(457,1383),(533,1324),(551,1422)],
    'entrance crests':[(481,1340),(557,1366),(510,1422)],
    'restaurant crests':[(789,1273),(751,1234),(697,1234),(658,1273),
                          (658,1327),(697,1365),(751,1365),(789,1327)],
    'aviary centre':[(291,1125)],
    'Arctic dome centre':[(933,1220)],
    'canopy corners':[(1046,1462),(1088,1439),(1321,1531),(1293,1491)],
    'solar panel centres':[(1463,1316),(1458,1411),(1453,1507)]}
# Reused in the 7-bay canopy and panel layout fit. Exclude these
# observations from the primary placement score.
fit={'canopy corners','solar panel centres'}
def xy(uv):
    u,v=uv
    east=(-.35+.008*u/2066+.3538811)*86072
    north=(39.457-.009*v/2998-39.4566823)*111024
    t=radians(40.56)
    return east*cos(t)-north*sin(t),east*sin(t)+north*cos(t)
def centre(points):return tuple((min(a)+max(a))/2 for a in list(zip(*points))[:2])
def clusters(pts,width):
    groups=[]
    for p in set(pts):
        found=[a for a in groups if any(dist(p[:2],q[:2])<width for q in a)]
        cur=[p]
        for a in found:cur+=a;groups.remove(a)
        groups.append(cur)
    return [centre(a) for a in groups]
def controls(data):
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    assert all(not set(node).intersection(('scale','translation','rotation','matrix')) for node in doc['nodes'])
    def read(q):
        a=doc['accessors'][q]
        b=doc['bufferViews'][a['bufferView']]
        fmt=struct.Struct('<'+{5123:'H',5125:'I',5126:'3f'}[a['componentType']])
        offset=n+28+b.get('byteOffset',0)+a.get('byteOffset',0)
        return [fmt.unpack_from(data,offset+i*b.get('byteStride',fmt.size)) for i in range(a['count'])]
    def mesh(m):
        p=next(x for x in doc['meshes'] if x['name']=='OC '+m)['primitives'][0]
        return [(x,-y,z) for x,z,y in read(p['attributes']['POSITION'])],[q[0] for q in read(p['indices'])]
    # Broad windows separate structures. The controls themselves are measured
    # directly on the exported surfaces, independent of generator parameters.
    shells=mesh('Shell')[0]
    entry=[p for p in shells if 620<p[0]<690 and -18<p[1]<40]
    food=[p for p in shells if 660<p[0]<726 and 43<p[1]<101]
    def high(pts):
        z=max(q[2] for q in pts)
        return clusters([p for p in pts if p[2]>z-.1],3)
    tent,ix=mesh('Canopy')
    edges=collections.Counter()
    for i in range(0,len(ix),3):
        triangle=[tent[k] for k in ix[i:i+3]]
        if min(p[0] for p in triangle)>800:
            for a,c in itertools.combinations(triangle,2):edges[tuple(sorted([a,c]))]+=1
    sides=collections.defaultdict(list)
    for (a,c),count in edges.items():
        if count==1:sides[a].append(c);sides[c].append(a)
    def angle(p,a,c):
        dot=sum((x-z)*(y-z) for x,y,z in zip(a[:2],c[:2],p[:2]))
        return dot/dist(p[:2],a[:2])/dist(p[:2],c[:2])
    # Each panel array has one panel-material box with its own vertices.
    panel,tri=mesh('Panel')
    components=[]
    for i in range(0,len(tri),3):
        group={panel[q] for q in tri[i:i+3]}
        for g in components.copy():
            if g.intersection(group):group.update(g);components.remove(g)
        components.append(group)
    return {'entrance feet':clusters([p for p in entry if p[2]<5],3),
            'entrance crests':high(entry),'restaurant crests':high(food),
            'aviary centre':[centre([v for v in mesh('Alloy')[0] if v[0]<600])],
            'Arctic dome centre':[centre(mesh('Ice')[0])],
            'canopy corners':[p[:2] for p,adj in sides.items() if angle(p,*adj)>-.5],
            'solar panel centres':[centre(g) for g in components]}
def measure(filename):
    data=(base/filename).read_bytes()
    points=controls(data)
    rows=[]
    for name,pix in pixels.items():
        obs=list(map(xy,pix))
        assert len(obs)==len(points[name]),(name,points[name])
        # Each measured landmark feature must appear exactly once.
        used=[]
        for uv,p in zip(pix,obs):
            q=min(points[name],key=lambda q:dist(q,p))
            assert q not in used
            used.append(q)
            rows.append((name,uv,p,q))
    pivot=tuple(map(mean,zip(*(q for _,_,q,_ in rows))))
    def score(dx=0,dy=0,yaw=0,exclude_fit=False):
        a=radians(yaw)
        residuals=[]
        for name,uv,p,q in rows:
            if exclude_fit and name in fit:continue
            x,y=q[0]-pivot[0],q[1]-pivot[1]
            u=pivot[0]+x*cos(a)-y*sin(a)+dx
            v=pivot[1]+x*sin(a)+y*cos(a)+dy
            residuals.append(dist((u,v),p))
        return round(median(residuals),3)
    result={'sha256':hashlib.sha256(data).hexdigest(),'observations':[],
            'median_m':score(),'yaw_pivot':pivot,'nonfit_median_m':score(exclude_fit=True)}
    for name,uv,p,q in rows:
        result['observations'].append({'feature':name,'calibration':name in fit,'pixel':uv,'reference_m':[round(a,3) for a in p],
            'model_m':[round(a,3) for a in q],'residual_m':round(dist(p,q),3)})
    for name in pixels:
        es=[r['residual_m'] for r in result['observations'] if r['feature']==name]
        print(name,es)
    shifts=[score(3*cos(radians(az)),3*sin(radians(az))) for az in range(0,360,5)]
    result['negative_controls_m']={'shift_3m_best_of_72':min(shifts),'yaw_-5deg':score(yaw=-5),'yaw_5deg':score(yaw=5)}
    other=[score(3*cos(radians(az)),3*sin(radians(az)),exclude_fit=True) for az in range(0,360,5)]
    result['nonfit_negative_controls_m']={'shift_3m_best_of_72':min(other),'yaw_-5deg':score(yaw=-5,exclude_fit=True),'yaw_5deg':score(yaw=5,exclude_fit=True)}
    print(filename,'16 non-fit observations',result['nonfit_median_m'],result['nonfit_negative_controls_m'])
    print(filename,'all 23 including fit',score(),result['negative_controls_m'])
    return result
report={'raster':url,'sha256':digest,'credit':'PNOA © Instituto Geográfico Nacional (Spain)','files':{}}
for file in ['oceanografic.glb','oceanografic-distant.glb']:
    report['files'][file]=measure(file)
# Two metres is a regression tolerance on the aggregate median. It is not
# a survey accuracy statement for any given placement or feature.
report['median_tolerance_m']=2
photo=base/'ocean_ref.jpg'
if photo.exists():
    assert hashlib.sha256(photo.read_bytes()).hexdigest()==digest,'Reference image changed. Re-digitise before using a new photo.'
for result in report['files'].values():
    assert result['nonfit_median_m']<=2, 'Non-fit registration drift'
    assert min(result['nonfit_negative_controls_m'].values())>2
    assert result['median_m']<=2, 'Registration drift'
    assert min(result['negative_controls_m'].values())>2,'Controls insensitive to perturbation'
(base/'oceanografic-ortho.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
