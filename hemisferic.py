"""Generate an original, waterline reconstruction in metres. Blender 5."""
import bpy as b, math
from math import sin,cos,pi,sqrt
from mathutils import Vector
from pathlib import Path
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
scene=b.context.scene
def mat(name,rgb,metal=0,rough=.4,alpha=1):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=(*rgb,alpha)
    for k,v in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough),('Alpha',alpha)]:p.inputs[k].default_value=v
    if alpha<1:m.surface_render_method='BLENDED'
    return m
white=mat('Porcelain',(.94,.97,.99))
steel=mat('Aluminium',(.49,.65,.71),.58)
glass=mat('Blue glazing',(.045,.31,.43),.34,.15,.21)
dome=mat('Trencadis',(.88,.86,.81),.04)
roof_finish=mat('Coated roof panels',(.48,.50,.53),.38,.36)
grey=mat('Concrete',(.38,.48,.54))
dark=mat('Recess',(.023,.055,.079))
def mesh(name,verts,faces,m,smooth=True):
    data=b.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    assert not data.validate()
    data.materials.append(m)
    for f in data.polygons:f.use_smooth=smooth
    ob=b.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    return ob
def grid(name,func,n,k,m):
    vs=[func(i/n,j/k) for i in range(n+1) for j in range(k+1)]
    fs=[]
    for i in range(n):
        for j in range(k):
            a=i*(k+1)+j
            if name=='Raised shutter' and i==0:fs.append((0,a+k+1,a+k+2))
            elif name=='Raised shutter' and i==n-1:fs.append((a,n*(k+1),a+1))
            else:fs.append((a,a+k+1,a+k+2,a+1))
    return mesh(name,vs,fs,m)
def tube(name,pts,r,m,N=6):
    if name in ('Gate fin','Gate stay') and abs(pts[0][0])>39.999:return
    v=[];f=[]
    for i,pt in enumerate(pts):
        d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
        u=d.cross(Vector((0,0,1)) if abs(d.z)<.95 else Vector((1,0,0))).normalized() if i==0 else w.cross(d).normalized()
        w=d.cross(u)
        for j in range(N):
            t=2*pi*j/N
            v.append(Vector(pt)+r*(u*cos(t)+w*sin(t)))
            if i:
                a=(i-1)*N+j;c=(i-1)*N+(j+1)%N
                f.append((a,c,c+N,a+N))
    if name not in {'Soffit purlin','Soffit rib','Standing seam','Panel joint','Cross brace','Diagonal','Gate fin','Link'}:
        f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    mesh(name,v,f,m)
def plinth(name,a,c,z,h,m):
    b.ops.mesh.primitive_cylinder_add(vertices=96,radius=1,depth=h,location=(0,0,z+h/2))
    o=b.context.object;o.scale=(a,c,1);o.name=name;o.data.materials.append(m)
    if name=='Circular trim':
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-.99],context='FACES')
        bm.to_mesh(o.data)
        bm.free()
# The pointed spindle is a circular segment revolved around its chord.
# A 24 m rise on a 100 m chord gives the generating radius.
rise=24
R=(50**2+rise**2)/(2*rise)
def radius(x):return sqrt(R**2-x*x)-(R-rise)
def shell(x,t,r=0):
    a=radius(x)+r
    return (x,a*sin(t),.72+a*cos(t))
def arch(name,t,r,width,m,lim=49):
    tube(name,[shell(lim*i/48,t,r) for i in range(-48,49,2 if width<.03 else 1)],width,m,4 if width<.03 else 8)
# Ground apron follows the mapped perimeter with an outer lip.
import json
ring=json.loads((base/'site.json').read_text())['ways']['23433774']
if ring[0]==ring[-1]: ring.pop()
if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))<0:ring.reverse()
def deck(name,scale,z,h,m):
    n=len(ring)
    v=[(x*scale,y*scale,k) for k in (z,z+h) for x,y in ring]
    faces=[tuple(range(n,2*n))]
    if name=="Apron":faces.append(tuple(reversed(range(n))))
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    mesh(name,v,faces,m,False)
deck('Apron',1.033,-.05,.41,white)
deck('Walkway',1.012,.36,.05,grey)
# Perimeter coping, expansion joints and recessed fittings
walk=mat('Pale limestone',(.61,.63,.61))
deck('Surface',1.008,.41,.026,walk)
for edge,pt in enumerate(ring):
    end=ring[(edge+1)%len(ring)]
    if math.dist(pt,end)<.01:continue
    for frac in [1.019,.972]:
        if abs(pt[1])>5 and abs(end[1])>5:
            tube('Deck trim',[(x*frac,y*frac,.432) for x,y in (pt,end)],.048 if frac>1 else .018,white if frac>1 else steel,5)
    if abs(pt[1])>10:
        x,y=pt
        tube('Recessed lamp',[(x*1.024,y*1.024,.36),(x*1.024,y*1.024,.40)],.079,dark,8)
# Frame the two access approaches with curved steel balustrades.
for e in (-1,1):
    for side in (-1,1):
        def step(i,h):return (e*(39.5+i*1.00),side*(8.6-i*.815),.435+h)
        for i in range(10):
            tube('Baluster',[step(i,0),step(i,1.05)],.045,steel)
        for h in (.18,.55,1.05):
            tube('Rail',[step(0,h),step(9,h)],.049 if h>1 else .022,steel)
plinth('Dome footing',16.65,16.65,.41,.42,dark)
plinth('Circular trim',16.5,16.5,.83,.18,white)
# Welded hemisphere with one shared apex
def hemisphere():
    N,K=96,32
    lat=lambda j:math.asin(.97/16)+(pi/2-math.asin(.97/16))*j/K
    vs=[(16*cos(i*2*pi/N)*cos(lat(j)),16*sin(i*2*pi/N)*cos(lat(j)),16*sin(lat(j))) for j in range(K) for i in range(N)]
    vs.append((0,0,16.0))
    fs=[]
    for j in range(K):
        for i in range(N):
            a,c=j*N+i,j*N+(i+1)%N
            fs.append((a,c,c+N,a+N) if j+1<K else (a,c,N*K))
    mesh('Planetarium',vs,fs,dome)
hemisphere()
# A segmented handrail around the lower theatre.
for h in (.62,1.36):
    tube('Gallery rail',[(16.94*cos(i*pi/64),16.94*sin(i*pi/64),h) for i in range(129)],.036,steel)
for i in range(64):
    x,y=16.94*cos(i*pi/32),16.94*sin(i*pi/32)
    tube('Gallery post',[(x,y,.43),(x,y,1.36)],.037,steel)

angle=.535
grid('Roof',lambda u,v:shell(99.98*u-49.99,(2*v-1)*angle),96,24,roof_finish)
grid('Soffit',lambda u,v:shell(97*u-48.5,(1-2*v)*angle,-.66),72,16,grey)
for k in range(-7,8):
    arch('Soffit purlin',k*angle/8,-.72,.083,white,47)
for x in range(-46,47,2):
    tube('Soffit rib',[shell(x,angle*j/10,-.77) for j in range(-10,11)],.095,white)
for j in range(-12,13):
    arch('Standing seam',j*angle/13,.01,.027,steel,49.8)
for i in range(-24,25):
    tube('Panel joint',[shell(i*2,j*angle/12,.003) for j in range(-12,13)],.014,steel,4)
aqua=mat('Moving glass',(.042,.28,.25),.28,.12,.48)
for s in (-1,1):
    arch('Edge beam',s*angle,-.18,.46,white)
    grid('Upper glazing',lambda u,v:shell(s*(72*u-36),s*(angle+v*.49),-.2),52,12,glass)
    for j in range(1,6):arch('Rail',s*(angle+j*.098),-.13,.069,steel,36)
    for i in range(-13,14):
        x=i*36/13
        tube('Facade rib',[shell(x,s*(angle+j*.049),-.04) for j in range(11)],.155,white)
    # A separate, raised glazed gate and its trussed frame
    def gate(x,v,offset=0):
        # Span a fan of straight generators between two nested edge arcs.
        h=1-(x/40)**2
        y=9.4+(13.15+1.48*v)*h
        z=.83+(13.05-5.0*v)*h
        return (x,s*(y+offset),z+.25*offset)
    grid('Raised shutter',lambda u,v:gate(s*(80*u-40),v),104,8,aqua)
    for j in range(5):
        tube('Shutter rail',[gate(i,j/4) for i in range(-40,41)],.105 if j%4 else .18,steel)
    for i in range(-26,27):
        x=i*40/26
        tube('Gate fin',[gate(x,j/8,.06) for j in range(9)],.072,steel)
        tube('Gate stay',[gate(x,0),gate(x,.55,-.86),gate(x,1)],.067,white)
        if i<26:tube('Diagonal',[gate(x,.55,-.86),gate(x+40/26,.13)],.04,steel,4)
    # Close the clerestory down to the shutter knuckle.
    def infill(u,v):
        x=s*(72*u-36)
        return Vector(shell(x,s*(angle+.49),-.2)).lerp(Vector(gate(x,0)),v)
    grid('Clerestory reveal',infill,52,1,glass)
    for i in range(27):
        tube('Link',[infill(i/26,0),infill(i/26,1)],.108,white)
    for e in (-1,1):
        p=shell(e*36,s*angle,-.2)
        def beam(name,stations):
            verts=[];faces=[]
            for j,(x,y,z,dy,dz) in enumerate(stations):
                for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    verts.append((e*x,s*(y+a*dy),z+c*dz))
                if j:
                    for i in range(4):
                        k=4*(j-1)
                        faces.append((k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i))
            faces.extend([(3,2,1,0),tuple(range(len(verts)-4,len(verts)))])
            if e*s<0:faces=[f[::-1] for f in faces]
            mesh(name,verts,faces,white,False)
        # A tapered concrete saddle continuous with the edge beam
        def saddle(t):
            x=36+13.92*t
            _,y,z=shell(x,angle,-.17*(1-t))
            return (x,y,z-.2-.28*sin(pi*t),.78-.57*t,.91-.66*t)
        beam('Saddle',[saddle(j/28) for j in range(29)])
        # The outer leg flares into a broad foot. The cheek below the
        # roof beam flows into it with a rounded triangular intrados.
        verts=[];faces=[]
        sections=[(.31,35.65,39.77,11.02,.96),(.52,35.76,39.67,11.01,.92),
                  (.95,36.03,39.04,10.82,.8),(1.55,36.28,38.39,10.54,.70),
                  (7.5,35.44,37.75,7.61,.71),(8.2,35.34,37.96,7.18,.74),
                  (8.85,35.23,38.45,6.74,.76),(9.42,35.15,39.28,6.19,.76),
                  (10.,35.16,39.22,5.84,.69),(10.65,35.32,38.26,5.55,.62),
                  (p[2]+.28,35.46,36.64,abs(p[1]),.57)]
        # Straight cheek planes with small corner bevels and a tapered knee.
        profile=[(1,.84),(.91,1),(-.91,1),(-1,.84),(-1,-.84),(-.91,-1),(.91,-1),(1,-.84)]
        N=len(profile)
        for j,(h,lo,hi,y,r) in enumerate(sections):
            for i,(dx,dy) in enumerate(profile):
                x=(lo+hi)/2+(hi-lo)*dx/2
                verts.append((e*x,s*(y+r*dy-.28*(x-(lo+hi)/2)),h))
                if j:
                    k=(j-1)*N+i;l=(j-1)*N+(i+1)%N
                    faces.append((k,l,l+N,k+N))
        faces.extend([tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))])
        mesh('Fork',verts,faces if e*s==1 else [f[::-1] for f in faces],white,False)
        tube('Recessed hinge',[gate(e*40,1),(e*38,s*10.15,.66)],.28,steel)
    for i in range(-13,13):
        x=i*36/13
        tube('Cross brace',[shell(x,s*angle,-.76),shell(x+36/13,s*(angle+.49),-.2)],.061,steel)
# Batch copies of the main surfaces and simplify only the distant version.
saved=list(scene.objects)
distant=[]
for ob in saved:
    label=ob.name.split('.')[0]
    if label not in {'Roof','Planetarium','Raised shutter','Upper glazing','Clerestory reveal',
                     'Dome footing','Circular trim','Fork','Saddle','Apron','Walkway','Surface','Edge beam'}:continue
    copy=ob.copy()
    copy.data=ob.data.copy()
    scene.collection.objects.link(copy)
    distant.append(copy)
    if label in {'Roof','Planetarium','Raised shutter','Upper glazing'}:
        lod=copy.modifiers.new('Distance','DECIMATE')
        lod.ratio=.42
        b.context.view_layer.objects.active=copy
        b.ops.object.modifier_apply(modifier=lod.name)
batches=[]
for m in list(b.data.materials):
    group=[o for o in scene.objects if o not in saved and o.active_material==m]
    if not group:continue
    b.ops.object.select_all(action='DESELECT')
    for o in group:o.select_set(True)
    b.context.view_layer.objects.active=group[0]
    if len(group)>1:b.ops.object.join()
    batches.append(group[0])
b.ops.object.select_all(action='DESELECT')
for ob in batches:ob.select_set(True)
b.ops.object.transform_apply(location=True,rotation=True,scale=True)
assert len(batches)<=8
import runpy
trencadis=runpy.run_path(str(base/'trencadis.py'))['apply']
trencadis(dome,'Hemisferic',distant=True)
b.ops.export_scene.gltf(filepath=str(base/'hemisferic-distant.glb'),export_format='GLB',use_selection=True,export_yup=True,export_copyright='Footprint © OpenStreetMap contributors (ODbL). PNOA © Instituto Geográfico Nacional')
b.ops.object.delete()
# Keep batches manageable in the viewer.
for m in list(b.data.materials):
    group=[o for o in scene.objects if o.type=='MESH' and o.active_material==m]
    if len(group)>1:
        b.ops.object.select_all(action='DESELECT')
        for o in group:o.select_set(True)
        b.context.view_layer.objects.active=group[0]
        b.ops.object.join()
        group[0].name=m.name
b.ops.object.select_all(action='SELECT')
trencadis(dome,'Hemisferic')
b.ops.export_scene.gltf(filepath=str(base/'hemisferic.glb'),export_format='GLB',use_selection=True,export_yup=True,export_copyright='Footprint © OpenStreetMap contributors (ODbL). PNOA © Instituto Geográfico Nacional')
# Presentation only
water=mat('Reflecting pool',(.038,.41,.49),.46,.065)
b.ops.mesh.primitive_plane_add(size=1500)
b.context.object.data.materials.append(water)
scene.world=b.data.worlds.new('Sky')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.55,.81,1)
b.ops.object.light_add(type='SUN',rotation=(.62,-.52,-.4))
b.context.object.data.energy=4.5
b.context.object.data.angle=.13
b.ops.object.camera_add(location=(44,-144,9))
cam=b.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=47
scene.camera=cam
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.view_settings.look="AgX - Medium High Contrast"
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.filepath=str(base/'preview.png')
runpy.run_path(str(base/'trencadis.py'))['lining']()
b.ops.wm.save_as_mainfile(filepath=str(base/'hemisferic.blend'))
b.ops.render.render(write_still=True)

# Alternate oblique and low-light material checks.
(base/"review").mkdir(exist_ok=True)
cam.location=(102,-112,20)
cam.rotation_euler=(Vector((0,0,9))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.cycles.samples=6
scene.render.resolution_percentage=65
scene.render.filepath=str(base/'review'/'fork.png')
b.ops.render.render(write_still=True)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.04
next(o for o in scene.objects if o.type=='LIGHT').data.energy=.04
scene.render.filepath=str(base/'review'/'night.png')
b.ops.render.render(write_still=True)
