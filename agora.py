"""L'Àgora. Exterior study of the fixed roof in metres, Blender 5."""
from math import sin,cos,pi,sqrt
from mathutils import Vector
from pathlib import Path
import bpy as b
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
out=Path(__file__).parent
# Mesh batches are accumulated per material.
batches={}
def material(name,col,metal=0,rough=.42):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    m.diffuse_color=(*col,1)
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m
blue=material('Cobalt ceramic',(.032,.026,.148),.25,.25)
indigo=material('Indigo steel',(.012,.012,.065),.36,.27)
night=material('Dark bronze',(.016,.03,.044),.32)
glass=material('Solar glass',(.13,.295,.355),.54,.18)
lobby=material('Lobby glass',(.21,.41,.42),.34,.14)
silver=material('Aluminium',(.64,.67,.68),.54)
white=material('Crown',(.88,.85,.82))
def face(m,*pts):
    v,f=batches.setdefault(m,([],[]))
    f.append(tuple(range(len(v),len(v)+len(pts))))
    v.extend(pts)
def bar(m,p,q,r,d=None,n=6):
    p,q=Vector(p),Vector(q)
    rot=(q-p).to_track_quat('Z','Y')
    v,f=batches.setdefault(m,([],[]))
    i=len(v)
    for pt,rad in [(p,r),(q,d or r)]:
        for j in range(n):
            t=2*pi*j/n
            v.append(pt+rot@Vector((rad*cos(t),rad*sin(t),0)))
    for j in range(n):
        k=(j+1)%n
        f.append((i+j,i+k,i+n+k,i+n+j))
    f.extend((tuple(reversed(range(i,i+n))),tuple(range(i+n,i+2*n))))
def mix(a,c,t):
    return Vector(a).lerp(Vector(c),t)
# A lens with pointed tips, two circular arcs tangent to the central width.
seal_z=-.1
L=51.72
R=(L*L+33.1**2)/(2*33.1)
def section(y,s):
    t=abs(y)/L
    a=sqrt(R**2-y*y)-R+33.1
    h=6.1*(1-t*t)
    b=sqrt(1-(y/49)**2)
    return [Vector((s*x,y,z)) for x,z in (
       (a-.35*(1-t),seal_z),(a,h),(a,h+.76),
       (a-.48,h+1.48),(17.65*b,49*b),
       (6.2*b,70*b),(1.2,65.4*b),(0,65.4*b))]
def panel(m,p,q,i,j,s):
    pts=(p[i],q[i],q[j],p[j])
    face(m,*pts[::s])
for s in [-1,1]:
    def shift(a,dx=0,dz=0):return a+Vector((s*dx,0,dz))
    for j in range(-24,25):
        y=j*2
        p=section(y,s)
        bar(silver,p[0],p[1],.084,n=4)
        if abs(j)<=20:
            # Tapered exterior props at the structural module.
            a=shift(p[3],.29)
            c=shift(p[4],.76,-1.7)
            mid=shift(mix(a,c,.5),.03)
            bar(indigo,a,mid,.162,.375,8)
            bar(indigo,mid,c,.375,.162,8)
            bar(indigo,shift(p[2]),a,.44,.32,6)
            bar(silver,c,shift(c,0,.28),.19)
            bar(indigo,shift(c,-.85),c,.31,.23,6)
            bar(night,p[4],p[5],.078,n=4)
            bar(silver,p[5],p[6],.10,n=4)
            if s==1:bar(silver,section(y,-1)[6],p[6],.07,n=4)
        if j==24:continue
        q=section(y+2,s)
        for i,m in enumerate([lobby,indigo,blue]):
            panel(m,p,q,i,i+1,s)
        bar(night,shift(p[0],0,-seal_z),shift(q[0],0,-seal_z),.115)
        bar(night,p[1],q[1],.095)
        if -20<=j<20:
            # Recessed belly behind straight props and glazed gable
            k=shift(mix(p[3],p[4],.5),-.7)
            l=shift(mix(q[3],q[4],.5),-.7)
            face(blue,*[p[3],q[3],l,k][::s])
            face(blue,*[k,l,q[4],p[4]][::s])
            for i,m in [(4,glass),(5,white),(6,glass)]:
                panel(m,p,q,i,i+1,s)
            bar(white,p[4],q[4],.32)
            bar(white,p[5],q[5],.165)
            bar(silver,p[6],q[6],.12)
            for i in range(1,11):
                bar(night,mix(p[4],p[5],i/11),mix(q[4],q[5],i/11),.042,n=4)
            # Stepped triangular trim at the tops of the roof panels
            d=abs(j+.5)/20
            u,v=(p,q) if j>=0 else (q,p)
            # A thin closed plate, with the exposed normal pointing away
            # from the longitudinal centre plane on both halves of the arch.
            tri=[u[5],v[5],mix(v[5],v[4],d*.125+.009)]
            if (tri[1]-tri[0]).cross(tri[2]-tri[0]).x*s<0:tri.reverse()
            # Leave a fine expansion joint between independent trims.
            centre=(tri[0]+tri[1]+tri[2])/3
            tri=[t.lerp(centre,.014) for t in tri]
            front=[shift(t,.040) for t in tri]
            back=[shift(t,-.012) for t in tri]
            face(white,*front)
            face(white,*back[::-1])
            for i in range(3):
                face(white,front[i],front[i-1],back[i-1],back[i])
    for end in [-1,1]:
        # Dark end caps, orienting each triangle outwards.
        def cap(m,*pts):
            q=Vector(pts[0])
            outward=Vector((s*.2,end,0))
            normal=(Vector(pts[1])-q).cross(Vector(pts[2])-q)
            face(m,*(pts if outward.dot(normal)>0 else pts[::-1]))
        a=section(end*40,s)
        # Stitch the recessed midline to the straight seam at the end returns.
        face(blue,*[a[3],shift(mix(a[3],a[4],.5),-.7),a[4]][::-end*s])
        tip=Vector((0,end*L,seal_z))
        c=section(end*48,s)
        for i,m in enumerate([lobby,indigo,blue]):
            cap(m,c[i],c[i+1],tip)
        for j in range(20,24):
            p,q=section(end*j*2,s),section(end*(j*2+2),s)
            cap(blue,p[3],q[3],a[4])
        cap(blue,c[3],tip,a[4])
        cap(blue,tip,a[4],a[5])
        cap(blue,tip,a[5],a[6])
        cap(indigo,tip,a[6],a[7])
        bar(indigo,tip,a[4],.12,.24)
        bar(indigo,tip,a[6],.08,.14)
        bar(indigo,a[4],a[5],.25)
        bar(indigo,a[5],a[6],.2)
# Seal ground plane. Model rotation accounts for mapped tip alignment.
for j in range(-24,24):
    face(night,section(j*2,-1)[0],section((j+1)*2,-1)[0],section((j+1)*2,1)[0],section(j*2,1)[0])
for end in [-1,1]:
    face(night,*[section(end*48,-1)[0],section(end*48,1)[0],(0,end*L,seal_z)][::-end])
for m,(v,f) in batches.items():
    data=b.data.meshes.new(m.name)
    # Share vertices on a common skin and choose the quad diagonal
    # deterministically. Keep intentional edges between different panels.
    lookup={}
    verts=[]
    ix=[]
    for p in v:
        key=tuple(p)
        if key not in lookup:
            lookup[key]=len(verts)
            verts.append(p)
        ix.append(lookup[key])
    fs=[]
    for face_ids in f:
        ids=[ix[k] for k in face_ids]
        if len(ids)==4:
            fs.extend([ids[:3],(ids[0],ids[2],ids[3])])
        else:fs.append(ids)
    data.from_pydata(verts,[],fs)
    data.update()
    assert not data.validate()
    data.materials.append(m)
    ob=b.data.objects.new(m.name,data)
    sc.collection.objects.link(ob)
    ob.rotation_euler[2]=3.15*pi/180
b.ops.object.select_all(action='SELECT')
import runpy
runpy.run_path(str(out/"trencadis.py"))["apply"](blue,"Agora","blue")
b.ops.export_scene.gltf(filepath=str(out/'agora.glb'),export_apply=True,export_yup=True,
    export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. PNOA © Instituto Geográfico Nacional (Spain).')
sc.world=b.data.worlds.new('Sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.72,1,1)
b.ops.object.light_add(type='SUN',rotation=(.74,.52,.45))
b.context.object.data.energy=3
b.ops.mesh.primitive_plane_add(size=2200)
b.context.object.data.materials.append(material('Plaza',(.68,.68,.66)))
b.ops.object.camera_add(location=(142,-151,54))
cam=b.context.object
cam.rotation_euler=(Vector((0,0,31))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=53
sc.camera=cam
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.use_denoising=True
sc.render.resolution_x=1024
sc.render.resolution_y=740
sc.render.resolution_percentage=100
sc.render.filepath=str(out/'agora-preview.png')
b.ops.render.render(write_still=True)
