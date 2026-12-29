"""L'Oceanogràfic site, registered to the existing Blender metre frame. Run with Blender 5."""
from pathlib import Path
from collections import defaultdict,Counter
from random import Random
from math import sin,cos,pi,tau,ceil,hypot,sqrt
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import bpy as b,json,math,sys
base=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
data=json.loads((base/'ocean_data.json').read_text())
rng=Random(275)
grade=4.25
def pts(k):return [Vector(a) for a in data['ways'][str(k)]]
def vec(arr):return [Vector(a) for a in arr]
def ccw(v):
    if (v[0]-v[-1]).length<.001:v=v[:-1]
    if sum(a.x*c.y-c.x*a.y for a,c in zip(v,v[1:]+v[:1]))<0:return v[::-1]
    return v
def inside(x,y,ring):
    return sum(1 for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]) if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a)%2
def bound(v):return (min(p.x for p in v),min(p.y for p in v),max(p.x for p in v),max(p.y for p in v))
def inside_ring(p,box,v):
    x,y=p
    return box[0]<=x<=box[2] and box[1]<=y<=box[3] and inside(x,y,v)
def circle(x,y,r,n=28):return [Vector((x+r*cos(tau*j/n),y+r*sin(tau*j/n))) for j in range(n)]
def normal(v):return Vector((-v.y,v.x)).normalized()
def clamp(a):return min(1.,max(0.,a))
outer=vec([(544,-112),(565,-112),(689,-72),(782,-36),(903,23),(968,54),(970,143),(894,256),(829,293),(774,277),(684,238),(620,196),(588,188),(480,177+1/6),(494,134),(498,97),(540,-90)])
park=ccw(pts(23433776))
river=ccw(pts(4787619)[27:36]+vec([(490.5,151.5),(486,165)])+pts(4787619)[40:51])
lagoon=[454324308,454324307,454324306,454324304]
ponds=[23433783,194346759,194346760,194346761,437061659,454324302,454324303,454324305,1111483948,1111483949,1111564649]
wet={k:ccw(pts(k)) for k in lagoon+ponds}
gardens=[int(k) for k,t in data['tags'].items() if t.get('leisure')=='garden' and inside(*pts(k)[0],outer)]
gardens+=[1111483971]
buildings=[int(k) for k,t in data['tags'].items() if 'building' in t and (inside(*pts(k)[0],park) or int(k) in [23446737,23433777,697632524])]
# The approach matches the deck at the western abutment and grades down toward the sea.
def roadz(x):return 5.-clamp((x-545)/65)*1.75-clamp((x-610)/250)*1.15
def street_y(x):
    pp=[(540,-98.6),(607,-77.7),(666,-57.7),(719,-39.9),(764,-20.5),(820,4.2),(846,17.3),(890,39.5),(935,63),(970,80)]
    for (u,y),(v,h) in zip(pp,pp[1:]):
        if x<v:return y+(h-y)*(x-u)/(v-u)
    return 80
def height(p):
    x,y=p
    if y<=street_y(x)+9:return roadz(x)
    return grade+(roadz(x)-grade)*clamp((street_y(x)+15-y)/6)
def surface(p,m):
    if m=='Turia channel':return -.70
    if m in ['Ocean pools','Lago vivo']:return 4.
    return height(p)
# Materials store linear RGB. All geometry is batched by material once.
palette={
 'Turia channel':(.022,.106,.114),'Lago vivo':(.034,.252,.189),'Ocean pools':(.038,.24,.46),
 'Granite':(.65,.62,.56),'Terra cotta':(.55,.28,.218),'Planting':(.195,.32,.115),
 'Sand':(.71,.61,.45),'Pine':(.045,.18,.081),'Olive':(.18,.33,.109),'Palm':(.08,.255,.077),
 'Bark':(.24,.143,.075),'Concrete':(.8,.828,.819),'Tarmac':(.12,.133,.145),
 'Grey steel':(.206,.269,.292),'Timber':(.44,.289,.157),'Basalt':(.29,.284,.257)}
batches=defaultdict(lambda:([],[]))
def add(m,v,f):
    verts,faces=batches[m];n=len(verts)
    verts.extend(v)
    faces.extend([tuple(a+n for a in face) for face in f])
def face(m,*v):add(m,v,[tuple(range(len(v)))])
def loft(m,rings,caps=True):
    size=len(rings[0])
    faces=[]
    for i in range(len(rings)-1):
        for j in range(size):
            a=i*size+j;c=i*size+(j+1)%size
            faces.append((a,c,c+size,a+size))
    if caps:
        faces.extend([tuple(reversed(range(size))),tuple(range((len(rings)-1)*size,len(rings)*size))])
    add(m,[p for ring in rings for p in ring],faces)
def rod(m,a,c,r,r2=None,n=6,caps=True):
    a=Vector(a);c=Vector(c);d=(c-a).normalized()
    u=d.cross(Vector((0,0,1)) if abs(d.z)<.94 else Vector((1,0,0))).normalized()
    v=d.cross(u)
    loft(m,[[p+rad*(cos(tau*i/n)*u+sin(tau*i/n)*v) for i in range(n)] for p,rad in [(a,r),(c,r2 or r)]],caps)
def band(m,v,z1,z2,closed=False):
    for a,c in zip(v,v[1:]+(v[:1] if closed else [])):
        lo=lambda p:z1(p) if callable(z1) else z1
        hi=lambda p:z2(p) if callable(z2) else z2
        face(m,(*a,lo(a)),(*c,lo(c)),(*c,hi(c)),(*a,hi(a)))
def quads(v,w,closed=False):
    if (v[0]-v[-1]).length<.001:v=v[:-1];closed=True
    pairs=[]
    for i,p in enumerate(v):
        n1=normal(p-v[i-1]) if i or closed else normal(v[1]-p)
        n2=normal(v[(i+1)%len(v)]-p) if closed or i<len(v)-1 else n1
        avg=(n1+n2).normalized()
        off=avg*(.5*w/max(.60,n1.dot(avg)))
        pairs.append((p-off,p+off))
    return [[a,c,d,b0] for (a,b0),(c,d) in zip(pairs,pairs[1:]+(pairs[:1] if closed else []))]
# Constrained planar overlay. No equal-height surfaces are stacked.
layers=[]
def area(m,v,rank):
    ring=ccw(v)
    if len(ring)>=3:layers.append((rank,m,ring,bound(ring)))
def strip(m,v,w,rank,closed=False):
    for q in quads(v,w,closed):area(m,q,rank)
area('Planting',outer,0)
area('Granite',park,2)
area('Turia channel',river,45)
area('Sand',vec([(841,218),(943,92),(969,118),(887,254)]),1)
area('Granite',vec([(826,231),(940,80),(950,88),(848,242)]),2)
for k in gardens:area('Planting',pts(k),5)
for k in [437061651,437061653,437061656]:area('Tarmac',pts(k),5)
for k in [634990648,1315939256]:area('Sand',pts(k),6)
for k,v in wet.items():
    area('Lago vivo' if k in lagoon else 'Ocean pools',v,40)
    band('Concrete' if k in ponds else 'Basalt',v,3.98,grade,True)
band('Basalt',river,-.70,grade,True)
# Main walks around the lagoons plus side branches and timber crossings.
walks=[];wood=[]
for key,t in data['tags'].items():
    k=int(key)
    if t.get('highway') not in ['footway','steps'] or t.get('layer')=='-1':continue
    v=pts(k)
    if not any(inside(*p,park) for p in v):continue
    if k in [469515205,454324325,454324328,454324327]:continue
    if not all(inside(*p,outer) for p in v):continue
    timber=t.get('surface')=='wood'
    width=3.1 if timber else (6.4 if k in [23439000,454324315,23438996,437061664] else 4.25)
    m='Timber' if timber else ('Granite' if t.get('surface')=='concrete' else 'Terra cotta')
    strip(m,v,width,9)
    walks.extend([(a,c,width) for a,c in zip(v,v[1:])])
    if timber:wood.append((v,width))
# Link clipped OSM paths across the campus at the mapped entrance plaza.
strip('Granite',pts(469515205)[4:15],4.7,7)
strip('Sand',pts(657409242)[:9],3,6)
for k in [454324325,454324328,454324327]:
    strip('Timber' if k==454324327 else 'Granite',pts(k),2.6,10)
for x,y,r in [(591.3,36.9,10),(561,73,4.6),(753.9,38.8,16.3)]:area('Terra cotta',circle(x,y,r),8)
# Eduardo Primo Yúfera road, track and shoulders. The end of the left pair
# is clipped by the common edge, which is already present in site.glb.
def markings(v,offsets):
    distance=0
    for a,c in zip(v,v[1:]):
        d=(c-a).normalized();length=(c-a).length
        for j in range(int(distance//9),ceil((distance+length)/9)):
            lo=max(0,j*9-distance);hi=min(length,j*9+3-distance)
            if hi-lo<.15:continue
            for x in offsets:
                origin=a+normal(d)*x
                strip('Concrete',[origin+d*lo,origin+d*hi],.145,34)
        distance+=length
for w,width,offsets in [(143066563,9.3,[-1.55,1.55]),(437056169,6.2,[0])]:
    p=pts(w)
    if p[0].x>p[-1].x:p.reverse()
    p=p[-2:]
    strip('Tarmac',p,width,30)
    markings(p,offsets)
road=[pts(437070964)[-1]]
for k in [437070964,465295129,1241216992,643436581,35101705]:
    road.extend(pts(k)[-2::-1])
road.append(Vector((973,82)))
strip('Tarmac',road,15.2,30)
markings(road,[-3.65,0,3.65])
for offset in [-7.32,7.32]:
    strip('Concrete',[p+normal(road[min(i+1,len(road)-1)]-road[max(0,i-1)])*offset for i,p in enumerate(road)],.19,34)
strip('Terra cotta',pts(111976904),1.6,11)
for k in [1315384781,1315384784,1315384786,1315384787]:strip('Granite',pts(k),1.8,10)
# Form the planar subdivision. Long edges of the bank follow the street slope.
coords=[];polys=[]
for _,_,v,_ in layers:
    polys.append(list(range(len(coords),len(coords)+len(v))))
    coords.extend(v)
# The embankment is bilinear between the cross-slope and longitudinal grades.
# Split at both borders, every plan bend and every longitudinal break.
# Limit each cross-grade strip to 2 m in the sloping segment.
edges=[]
xs=sorted(set([480,540,545,607,610,666,719,764,820,846,860,890,935,970]+list(range(540,971,2))))
for i,x in enumerate(xs):
    n=len(coords)
    coords.extend([Vector((x,street_y(x)+off)) for off in [9,15]])
    edges.append((n,n+1))
    if i:edges.extend([(n-2,n),(n-1,n+1)])
    if x in (545,610,860):
        coords.append(Vector((x,-120)))
        edges.append((n+2,n))
verts,_,tris,_,_,origin=delaunay_2d_cdt(coords,edges,polys,1,.00035)
counts=Counter()
for tri,ids in zip(tris,origin):
    if 0 not in ids:continue
    v=[verts[j] for j in tri]
    mid=sum(v,Vector((0,0)))/3
    ids=[i for i in ids if inside_ring(mid,layers[i][3],layers[i][2])]
    if not ids:continue
    i=max(ids,key=lambda i:(layers[i][0],i))
    m=layers[i][1]
    counts[m]+=1
    face(m,*[(*p,surface(p,m)) for p in v])
# South road joins at both common end vertices, x 540 / 544.
# Split perimeter fascia wherever the graded ground meets its edge.
for j,(a,c) in enumerate(zip(outer,outer[1:])):
    d=c-a
    seq=[a]+[p for p in verts if .0001<(p-a).dot(d)/d.length_squared<.9999 and abs((p-a).cross(d))<.0002*d.length]+[c]
    seq.sort(key=lambda p:(p-a).dot(d))
    band('Basalt' if j<11 else 'Concrete',seq,-1 if j<11 else .25,height)
# A clean line of coping on each pool; water surface Z stays constant.
for k,v in wet.items():
    width=.41 if k in ponds else .31
    m='Concrete' if k in ponds else 'Basalt'
    for q in quads(v,width,True):
        face(m,*[(*p,4.29) for p in q])
        # Return the dry edge to the terrace and the wet edge below water.
        band(m,q[:2],4.24,4.29)
        band(m,q[2:],3.99,4.29)
        face(m,(*q[2],3.99),(*q[3],3.99),(*q[0],4.24),(*q[1],4.24))
# Timber rails at crossings and perimeter. Avoid disconnected fence ends
# through the entrance plaza.
supports=[]
def fence(v,z=grade,r=1.12,steps=4.2,m='Grey steel',post=.055):
    for a,c in zip(v,v[1:]):
        if (c-a).length<.02:continue
        n=ceil((c-a).length/steps)
        zz=lambda p:z(p) if callable(z) else z
        for i in range(n):
            p=a.lerp(c,i/n)
            anchor=zz(p)-.08
            if z!=4.34 and any(inside(*p,ring) for ring in wet.values()):anchor=min(anchor,3.8)
            supports.append(['post',*p,anchor])
            rod(m,(*p,anchor),(*p,zz(p)+r),post,n=5,caps=False)
        for h in [r*.46,r]:rod(m,(*a,zz(a)+h),(*c,zz(c)+h),post*.7,n=5,caps=False)
fence(pts(697627921)[:15],r=1.85)
fence(pts(697627922)[:5],z=height,r=1.65)
fence(pts(697627922)[6:],z=height,r=1.65)
for v,w in wood:
    for sgn in [-1,1]:
        a,c=v[0],v[-1]
        if (c-a).length<1:continue
        n=normal(c-a)
        fence([p+sgn*n*w*.48 for p in v],r=1.08,m='Timber',post=.069)
# Northern channel service bridge and continuous draw rails.
v=pts(657409243)
v=[v[0].lerp(v[-1],-.18),v[-1].lerp(v[0],-.12)]
q=quads(v,3.8)[0]
face('Concrete',*[(*p,4.34) for p in q])
face('Concrete',*[(*p,3.86) for p in reversed(q)])
band('Basalt',q,3.86,4.34,True)
# Place rail centrelines inside the slab and embed post ends below the deck.
for s in [-1,1]:
    a,c=v
    n=normal(c-a)
    d=(c-a).normalized()
    fence([a+d*.2+n*s*1.73,c-d*.2+n*s*1.73],4.34)
# Plant only where the PNOA candidate centre is on dry ground, clear of the
# mapped buildings, footways, road and tanks. Crown and species are estimates.
obstacles=[(bound(v),v) for v in [*wet.values(),river]+[pts(k) for k in buildings]]
def clearance(p,a,c):
    d=c-a
    return (p-a-d*clamp((p-a).dot(d)/max(d.length_squared,.00001))).length
def tree(x,y,z,r,h,palm=False):
    supports.append(["tree",x,y,z-.12])
    c=Vector((x,y,z+h*.66))
    rod('Bark',(x,y,z-.12),c,.105+h*.012,.102,5,False)
    # Keep the canopy sampling stream independent of the leaf geometry.
    leaf=Random(f'{x:.4f}/{y:.4f}')
    if palm:
        for i in range(13):
            a=i*2.39996+leaf.uniform(-.12,.12)
            d=Vector((cos(a),sin(a),0));w=Vector((-sin(a),cos(a),0))*min(.43,.17*r)
            length=r*(.98-.44*i/12)
            lift=.43+.53*i/12
            spine=[c+d*(length*t)+Vector((0,0,h*(lift*t-.58*t*t))) for t in (0,.34,.69,1)]
            # Fold a single tapered blade along its midrib.
            low=spine[1]-Vector((0,0,.07*r))
            end=spine[2]-Vector((0,0,.06*r))
            add('Palm',[spine[0],low-w,spine[1],low+w,end-w*.78,spine[2],end+w*.78,spine[3]],
                [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)])
        for _ in range(9):rng.random()
    else:
        phase=rng.random()*tau
        for _ in range(28):rng.random()
        shade=rng.choice(['Pine','Pine','Olive'])
        # Three asymmetric secondary crowns overlap a taller central shoot.
        for j in range(4):
            a=phase+j*tau/3+leaf.uniform(-.24,.24)
            radial=leaf.uniform(.36,.49)*r if j<3 else 0
            centre=Vector((x+radial*cos(a),y+radial*sin(a),z+h*(leaf.uniform(.56,.71) if j<3 else .78)))
            radius=(r-radial)*leaf.uniform(.88,1.05) if j<3 else .60*r
            rings=[]
            for scale,dh,turn in [(.42,-.19,0),(1,0,.43),(.54,.18,.7)]:
                ring=[]
                for i in range(5):
                    t=a+i*tau/5+turn
                    rr=scale*radius*leaf.uniform(.88,1.10)
                    ring.append(centre+Vector((rr*cos(t),rr*sin(t),h*(dh+leaf.uniform(-.043,.043)))))
                rings.append(ring)
            loft(shade,rings)
trees=[]
for x,y,r in json.loads((base/'ocean_canopy.json').read_text()):
    p=Vector((x,y))
    if not inside(x,y,outer) or any(inside_ring(p,a,v) for a,v in obstacles):continue
    if y<street_y(x)+10:continue
    if any(clearance(p,a,c)<w*.5+.35 for a,c,w in walks):continue
    if x>820 and y>147 and not inside(*p,park):continue
    if 580<x<744 and y<street_y(x)+33:continue
    trees.append((x,y))
    tree(x,y,height(p),r,r*rng.uniform(1.43,2.38),rng.random()<.12)
for i in range(13):
    a=i*2.40;rr=3+9*sqrt(i/13)
    x=548.3+rr*cos(a);y=22.5+rr*sin(a)
    tree(x,y,4.25,2.25,rng.uniform(4.5,8.7),i%3==0)
(base/'ocean_supports.json').write_text(json.dumps(supports))
# Export one mesh per material.
for name,(v,f) in batches.items():
    m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*palette[name],1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    if name in ['Ocean pools','Lago vivo','Turia channel']:
        bs.inputs['Metallic'].default_value=.31
        bs.inputs['Roughness'].default_value=.115
    if name=='Grey steel':bs.inputs['Metallic'].default_value=.55
    me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    assert not me.validate(verbose=True),name
    me.materials.append(m)
    obj=b.data.objects.new(name,me);b.context.scene.collection.objects.link(obj)
    if name in ['Olive','Pine']:
        for poly in me.polygons:poly.use_smooth=True
print('Ground materials:',counts,'Trees',len(trees)+13)
b.ops.export_scene.gltf(filepath=str(base/'ocean_site.glb'),export_format='GLB',export_copyright=data['attribution']+'; PNOA © Instituto Geográfico Nacional (Spain)')
