"""Generate the pool-level precinct from the selected local OSM features."""
import bpy as b, json, math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from pathlib import Path
base=Path(__file__).parent
db=json.loads((base/'site.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
def points(w):
    p=[Vector(x) for x in db['ways'][str(w)]]
    return p[:-1] if p[0]==p[-1] else p
def mat(name,rgb,m=0,r=.65):
    a=b.data.materials.new(name)
    a.diffuse_color=(*rgb,1);a.metallic=m;a.roughness=r
    a.use_nodes=True
    node=a.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Metallic'].default_value=m
    node.inputs['Roughness'].default_value=r
    return a
water=mat('Reflecting basins',(.042,.49,.53),.45,.095)
paving=mat('Limestone',(.725,.698,.625))
path=mat('Granite paving',(.51,.525,.52))
white=mat('Ivory coping',(.92,.926,.90))
grey=mat('Concrete',(.53,.55,.57))
tar=mat('Road deck',(.13,.14,.15))
grass=mat('Park margin',(.24,.38,.195))
def mesh(name,v,f,m):
    geo=b.data.meshes.new(name)
    geo.from_pydata(v,[], f); geo.update()
    assert not geo.validate(verbose=True),name
    geo.materials.append(m)
    obj=b.data.objects.new(name,geo)
    b.context.scene.collection.objects.link(obj)
    return obj
def ccw(v):
    if sum(a.x*c.y-c.x*a.y for a,c in zip(v,v[1:]+v[:1]))<0:return v[::-1]
    return v
# Planar coverings are partitioned once per level, including overlapping strips.
# Each output triangle is assigned to exactly one highest-priority material.
layers={.25:[],8.5:[],9.3:[]}
def cover(z,ring,m,rank):
    layers[z].append((ccw(ring),m,rank))
def top(name,v,z,m):
    if name in ['Street','Pont de Montolivet','Assut landing']:
        cover(8.5,v,m,1 if m==paving else 2)
        return
    v=ccw(v)
    mesh(name,[(*p,z) for p in v],[list(range(len(v)))],m)
def side(name,v,z0,z1,m):
    n=len(v)
    mesh(name,[(*p,z) for z in [z0,z1] for p in v],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def stripe(name,v,z,w,m,closed=False,h=0):
    a=[];f=[]
    for i,p in enumerate(v):
        def normal(du):
            d=du.normalized()
            return Vector((-d.y,d.x))
        n1=normal(p-v[i-1]) if i or closed else normal(v[1]-p)
        n2=normal(v[(i+1)%len(v)]-p) if closed or i<len(v)-1 else n1
        mid=(n1+n2).normalized()
        offset=.5*w*mid/max(.6,n1.dot(mid))
        a.extend([(*(p-offset),z),(*(p+offset),z)])
        if i<len(v)-1 or closed:
            j=2*((i+1)%len(v))
            f.append((2*i,j,j+1,2*i+1))
    if .25<=z<.30 or 8.5<=z<=8.57:
        for tri in f:
            cover(.25 if z<1 else 8.5,[Vector(a[i][:2]) for i in tri],m,4 if m in [white,grey] else 3)
        return
    if h:
        if z==9.3:
            for tri in f:cover(z,[Vector(a[i][:2]) for i in tri],m,1)
            rail_faces=len(f)
        n=len(a)
        a.extend([(x,y,z-h) for x,y,z in a[:]])
        for i,j,k,l in f[:]:
            f.extend([(i+n,j+n,j,i),(k+n,l+n,l,k)])
        if z==9.3:f=f[rail_faces:]
    mesh(name,a,f,m)
# Outer site and principal terrace are study limits, independent of the mapped pools.
outer=[Vector(p) for p in [(-374,-32),(-374,-107),(-160,-185),(-95,-185),(-40,-152),(278,-152),(297,-222),(338,-257),(399,-257),(455,-212),(499,-181),(544,-112),(540,-90),(498,97),(494,134),(458,245),(419,250),(378,218),(321,134),(-240,134),(-303,88),(-372,76)]]
terrace=[Vector(p) for p in [(-368,-12),(-368,-55),(-246,-85),(-167,-95),(-90,-128),(440,-128),(539,-96),(500,81),(400,85),(335,115),(88,115),(88,77),(-150,77),(-229,65),(-314,39),(-356,21)]]
loops=[outer,terrace]+[points(w) for w in db['groups']['pools']]
# Keep the mapped curved returns. The stair flights above the pool have
# dedicated dry landings at both ends of w1103649055.
stairwell=loops[2+db['groups']['pools'].index(23433772)]
stairwell[13:19]=[Vector(v) for v in [(299.6,-40),(299.6,-8.92),(120.6,-9),(120.6,-40)]]
verts=[];polys=[]
for ring in loops:
    polys.append(list(range(len(verts),len(verts)+len(ring))))
    verts.extend(ccw(ring))
v,_,f,_,_,src=delaunay_2d_cdt(verts,[],polys,1,.0001)
cover(.25,outer,grass,0);cover(.25,terrace,paving,1)
for loop in loops[2:]:cover(.25,loop,None,9)
for idx in range(len(loops)):
    tris=[tri for tri,ids in zip(f,src) if ids and max(ids)==idx]
    assert tris and all(0 in ids for ids in src if idx in ids), idx
    if idx<2:
        continue
    else:
        way=db['groups']['pools'][idx-2]
        mesh('Basin w%d'%way,[(*p,0) for p in v],tris,water)
        side('Basin lining',ccw(loops[idx])[::-1],-.1,.25,white)
        stripe('Coping',loops[idx],.31,.45,white,True,.31)
side('Study perimeter',ccw(outer),-1,.25,grey)
for w in db['groups']['paths']:
    p=points(w)
    if w==143066560:p=p[14:]
    if w==408150264:p=[p[0],p[0].lerp(p[1],.91)]
    stripe('Promenade w%d'%w,p,.26,3 if w not in [398677916,522287713] else 5,path)
# Crop the actual Pont de Montolivet footprint to the study area.
def clip(v,y,closed=True):
    out=[]
    for a,c in zip(v,v[1:]+(v[:1] if closed else [])):
        if a.y<=y:out.append(a)
        if (a.y<=y)!=(c.y<=y):out.append(a.lerp(c,(y-a.y)/(c.y-a.y)))
    if not closed and v[-1].y<=y:out.append(v[-1])
    return out
# Join by material for affordable draw calls.
def vlist(arr):return [Vector(a) for a in arr]
def block(name,pts,z,m,zmin=.24):
    p=ccw(vlist(pts));top(name,p,z,m);side(name,p,zmin,z,m)
def line(arr,z,w,m):stripe('Line',vlist(arr),z,w,m)
def disc(x,y,r,z,m,zmin=-.07,n=20):
    block('Round',[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)],z,m,zmin)
# Reference islands in the IGN orthoimage, 10 m between centres.
def inside(x,y,ring):
    return sum(1 for a,c in zip(ring,ring[1:]+ring[:1]) if (a.y>y)!=(c.y>y) and x<(c.x-a.x)*(y-a.y)/(c.y-a.y)+a.x)%2
block('Lagoon island',points(1103649045),.26,grass,-.12)
leaf=mat('Canopy',(.125,.295,.088))
bark=mat('Tree trunks',(.19,.105,.055))
for oid,(x,y) in db['trees'].items():
    island=abs(x)<85 and abs(y)<24 or 440<x<500 and -62<y<-45
    if not inside(x,y,outer) or (x<-300 and y<-29):continue
    z=.25
    if island:
        disc(x,y,2.52,.36,white);disc(x,y,1.91,.39,grey);disc(x,y,1.32,.42,grass)
        z=.42
    elif y<-126:
        if not (-46<x<300 and -133<y<-127):continue
        z=8.5
    elif y<80 and x>-310 or -217<x<-76 and y>80 or 385<x<464 and y>125:continue
    elif any(inside(x,y,loop) for loop in loops[2:]):continue
    elif -310<x<320 and y<112:continue
    h=4.5+int(oid)%23*.108
    width=h*.27
    disc(x,y,.155,z+.77*h,bark,z,7)
    vs=[]
    for r,hh in [(.42,.46),(1,.61),(.78,.89),(.12,1)]:
        for i in range(7):
            a=2*math.pi*i/7+int(oid)%13
            vs.append((x+width*r*math.cos(a),y+width*r*math.sin(a),z+h*hh))
    faces=[(i*7+j,i*7+(j+1)%7,i*7+(j+1)%7+7,i*7+j+7) for i in range(3) for j in range(7)]
    mesh('Crown',vs,faces+[tuple(range(21,28)),tuple(range(6,-1,-1))],leaf)
# Street level
# 10 m structural rhythm on the curved bank, fitted to the IGN aerial.
def front(t):
    return Vector((-324+190*t,-29.3-43*(2*t-t*t)))
def normal(t):
    d=Vector((190,-86*(1-t))).normalized()
    return Vector((-d.y,d.x))
edge=[front(i/38) for i in range(39)]
back=[p-5*normal(i/38) for i,p in enumerate(edge)]
assut_end,assut_start=points(738978514)
heading=(assut_end-assut_start).normalized()
cross=Vector((heading.y,-heading.x))
abut_left=assut_start-cross*19.6
abut_right=assut_start+cross*19.6
street=[(-372,-18),(-342,-27),*back,(-134,-72),(-86,-72),(-74.52,-78.3),(-74.52,-125.5),(285.48,-125.5),(285.48,-78.3),(330,-79),abut_left,abut_right,(451,-100),(493,-103),(540,-90),(544,-112),(492,-146),(493,-178),(448,-209),(397,-253),(338,-253),(300,-218),(281,-148),(-40,-148),(-96,-183),(-159,-183),(-372,-105)]
block('Street',street,8.5,paving)
# Arcade fascia and continuous soffit. The recessed gallery remains walkable.
arc=ccw(edge+list(reversed(back)))
cover(8.5,arc,paving,1)
side('Cornice',arc,7.81,8.5,white)
mesh('Gallery soffit',[(*p,7.81) for p in arc],[tuple(reversed(range(len(arc))))],white)
stripe('Arcade parapet',edge,9.35,.18,white,False,.85)
for i in range(19):
    vs=[];fs=[]
    for j in range(15):
        u=(1-math.cos(j*math.pi/14))*.5
        t=(i+u)/19
        z=.25+7.05*math.sin(math.pi*j/14)**.82
        p=front(t);n=normal(t)
        vs.extend([(*p,z),(*p,7.83),(*(p-2.45*n),7.83),(*(p-2.45*n),z)])
        if j:
            for k in range(4):
                a=(j-1)*4+k;c=(j-1)*4+(k+1)%4
                fs.append((a,c,c+4,a+4))
    mesh('Arch',vs,fs,white)
    # Projecting ribs frame the curved promenade on the pool side.
    for sign in (-1,1):
        rings=[]
        for j in range(13):
            u=j/12
            t=(i+.5+sign*.5*(1-u*u))/19
            p=front(t)+normal(t)*(4.15*(1-u)+.06)
            z=.18+10.3*u-3.1*u*u
            half=.3+.1*(1-u)
            rings.extend([(*(p+Vector((dx,dy))),z) for dx,dy in [(-half,-.33),(half,-.33),(half,.33),(-half,.33)]])
        faces=[(4*j+k,4*j+(k+1)%4,4*j+(k+1)%4+4,4*j+k+4) for j in range(12) for k in range(4)]
        mesh('Projecting rib',rings,faces,white)
# Features are clipped to the edge of the street mesh by the planar partition.
# OSM depicts a through-running pair of lanes crossing the west junction,
# but the east roundabout has an uninterrupted central island.
def ring(name):
    result=[]
    for w in db['groups'][name]:
        p=points(w)
        if result:assert (result[-1]-p[0]).length<.001
        result.extend(p[1:] if result else p)
    assert (result[0]-result[-1]).length<.001
    return result[:-1]
def markings(pts,offsets,period=9,dash=3):
    travel=0
    for a,c in zip(pts,pts[1:]):
        length=(c-a).length
        d=(c-a).normalized()
        for k in range(math.floor(travel/period),math.ceil((travel+length)/period)):
            start=max(0,k*period-travel);end=min(length,k*period-travel+dash)
            if end-start<.05:continue
            for x in offsets:
                p=a+Vector((-d.y,d.x))*x
                stripe('Marking',[p+d*start,p+d*end],8.53,.145,white)
        travel+=length
for key,width in [('west_ring',14.2),('east_ring',13.5)]:
    loop=ring(key)
    cover(8.5,loop,grass,2)
    stripe('Ring',loop,8.52,width,tar,True)
    markings(loop+loop[:1],[-3.4,0,3.4],7,2.1)
for w,width in zip(db['groups']['street'][:8],[7,7,12,12,12,12,12,9]):
    p=points(w)
    if w in [12206860,12206869]:
        end=Vector((-161,-141) if w==12206860 else (-157,-121))
        if w==12206860:p.append(end)
        else:p.insert(0,end)
    stripe('West road',p,8.52,width,tar)
    if w in [12206870,39734773,12206860,12206869]:
        markings(p,[-3,0,3] if width==12 else [0])
for w in [12164350,23446725,253851526,469051368]:
    p=points(w)
    if w==23446725:p[-1]=assut_start+cross*12.88+heading*.96
    if w==253851526:p[0]=assut_start-cross*12.88+heading*.96
    stripe('Access',p,8.52,10 if w==12164350 else 12,tar)
    markings(p,[-3,0,3] if w!=12164350 else [-1.65,1.65])
# Eduardo Primo Yúfera. Crop the two directed ways at the eastern bank.
for w,width,offsets in [(143066563,9.3,[-1.55,1.55]),(437056169,6.2,[0])]:
    p=points(w)
    if p[0].x>p[-1].x:p.reverse()
    p[-1]=p[-2].lerp(p[-1],(555-p[-2].x)/(p[-1].x-p[-2].x))
    stripe('East road',p,8.52,width,tar)
    markings(p,offsets)
# Guard the exposed northern face of the east approach.
stripe('East parapet',[Vector((285.48,-78.3)),Vector((330,-79)),abut_left],9.3,.22,white,False,.81)
stripe('East parapet',[abut_right,Vector((451,-100)),Vector((493,-103)),Vector((540,-90))],9.3,.22,white,False,.81)
# Link both sides of the Assut foot to the plaza. Retain the protected pedestrian median.

line([(419,-1),(426,-1)],.262,3,path)
# Pont de Montolivet through to the northern cut, no barriers across road ends.
# Follow the outer edge only through the lower crossing. The northern
# spans remain independent. Support the side wings and the northern cut.
outline=points(738981357)
# Follow the mapped inner return too, preserving the opening between decks.
assert len(outline)==59
deck=ccw(clip(outline,133))
for a,c in zip(deck,deck[1:]+deck[:1]):
    if min(a.y,c.y)>132.99:
        d=Vector((0,-1.7))
        q=ccw([a,c,c+d,a+d])
        side('North abutment',q,-.12,7.52,grey)
for x,y in [(-158.5,79.7),(-84,81.7)]:
    disc(x,y,.88,7.56,white,-.25,12)
top('Pont de Montolivet',deck,8.5,grey)
soffit=mesh("Bridge soffit",[(*p,7.3) for p in deck],[tuple(reversed(range(len(deck))))],grey)
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([v.co for v in soffit.data.vertices],[tuple(p.vertices) for p in soffit.data.polygons])
pier_heads=[]
side('Fascia',deck,7.3,8.5,white)
for a,c in zip(deck,deck[1:]+deck[:1]):
    if abs(c.y-a.y)>3:stripe('Rail',[a,c],9.3,.24,white,False,.81)
for w in [14309848,14362238]:
    p=clip(points(w),133,False)
    stripe('Carriageway',p,8.52,12.3,tar)
    for a,c in zip(p,p[1:]):
        length=(a-c).length
        d=(c-a).normalized()
        for i in range(3):
            off=Vector((-d.y,d.x))*3*(i-1)
            for k in range(0,int(length)-3,7):
                stripe('Lane marking',[a+off+d*k,a+off+d*(k+3)],8.53,.125,white)
    for t in (-63,-32,0,32,63,94,126):
        for a,c in zip(p,p[1:]):
            if min(a.y,c.y)<=t<max(a.y,c.y):
                q=a.lerp(c,(t-a.y)/(c.y-a.y))
                for dx in [-1,1]:
                    # Forked legs meet a deck saddle.
                    u=Vector((q.x+dx*3.1,q.y,7.72));v0=Vector((*q,-.12))
                    up=Vector((0,0,1));r=Vector((1,0,0))
                    ss=up.cross(r)
                    vs=[p0+rr*(r*math.cos(j*math.pi/6)+ss*math.sin(j*math.pi/6)) for p0,rr in [(v0,.9),(u,1.22)] for j in range(12)]
                    mesh('Pier',vs,[(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)]+([tuple(range(11,-1,-1))] if dx==-1 else [])+[tuple(range(12,24))],white)
                    pier_heads.append(tuple(u))
                    for corner in [u]+vs[12:]:
                        hit=bv.ray_cast((corner.x,corner.y,7.29),(0,0,1),.015)
                        assert hit[0] is not None,corner
for w in [738981369,738981373]:
    stripe('Walkway',clip(points(w),133,False),8.56,3,white)
# Promenade joints and marker lights.
for x in range(-65,310,5):
    line([(x,-70),(x,-66.8)],.272,.06,grey)
for x in range(-70,308,10):
    disc(x,-71.1,.145,3.8,grey,.25,8)
    disc(x,-71.1,.45,4.0,white,3.8,8)
for x in range(120,309,5):
    line([(x,-2.35),(x,2.35)],.275,.06,grey)
for x in range(-77,84,10):
    disc(x,70.7,.145,3.8,grey,.25,8)
    disc(x,70.7,.45,4.0,white,3.8,8)
assert len(pier_heads)==28
(base/'site_contacts.json').write_text(json.dumps(pier_heads))
for z,items in layers.items():
    coords=[];faces=[]
    for ring,m,rank in items:
        faces.append(list(range(len(coords),len(coords)+len(ring))))
        coords.extend(ring)
    vv,_,tris,_,_,origin=delaunay_2d_cdt(coords,[],faces,1,.0005)
    groups={}
    for tri,ids in zip(tris,origin):
        ctr=sum((vv[k] for k in tri),Vector((0,0)))/len(tri)
        ids=[j for j in ids if inside(ctr.x,ctr.y,items[j][0])]
        if not ids or not any(items[j][2]<=2 for j in ids):continue
        if z==.25 and 0 not in ids:continue
        idx=max(ids,key=lambda j:(items[j][2],j))
        m=items[idx][1]
        if m is not None:groups.setdefault(m,[]).append(tri)
    for m,ts in groups.items():
        mesh(m.name,[(*p,z) for p in vv],ts,m)
for m in list(b.data.materials):
    obs=[o for o in b.context.scene.objects if o.active_material==m]
    if len(obs)<2:continue
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]
    b.ops.object.join()
    obs[0].name=m.name
b.ops.object.select_all(action='SELECT')
b.ops.object.mode_set(mode='EDIT')
b.ops.mesh.select_all(action='SELECT')
b.ops.mesh.delete_loose()
b.ops.object.mode_set(mode='OBJECT')
# Convert the common construction level to a graded final deck.
import runpy
lev=runpy.run_path(str(base/'levels.py'))
lev['calibrate'](b.context.scene.objects)
(base/'site_contacts.json').write_text(json.dumps([(x,y,z+lev['top_level'](x,y)-8.5) for x,y,z in pier_heads]))
b.ops.export_scene.gltf(filepath=str(base/'site.glb'),export_format='GLB',export_copyright=db['attribution']+'; PNOA © Instituto Geográfico Nacional (Spain)')
