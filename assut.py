"""Pont de l'Assut de l'Or, metre-scale geometry, common site coordinates."""
import bpy as b, math, json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
base=Path(__file__).resolve().parent
import runpy
levels=runpy.run_path(str(base/'levels.py'))
db=json.loads((base/'site.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
mats=[]
def material(name,rgb,m=0,r=.5):
    mat=b.data.materials.new(name)
    mat.diffuse_color=(*rgb,1);mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*rgb,1)),('Roughness',r),('Metallic',m)]:node.inputs[k].default_value=v
    data=(mat,[],[]);mats.append(data)
    return data
white=material('White painted steel',(.91,.935,.96),.09)
silver=material('Cable sleeves',(.44,.55,.61),.3)
concrete=material('Concrete',(.655,.66,.64))
road=material('Asphalt',(.105,.114,.12))
cycle=material('Cycle tracks',(.375,.28,.24))
s0=90
end,start=db['ways']['738978514']
P0=Vector((*start,0))
north=(Vector((*end,0))-P0).normalized()
east=Vector((north.y,-north.x,0))
def pt(x,y,z):
    return P0+x*east+y*north+Vector((0,0,z))
level=levels["approach"]
def ratio(y):return min(1,max(0,(y-s0)/160))
def half(y):return 19.6-1.85*ratio(y)
def push(mat,ring):
    _,v,f=mat;ids=list(range(len(v),len(v)+len(ring)))
    v.extend(ring);return ids
def loft(mat,rings,bank=False):
    _,v,f=mat;prev=None
    for ring in rings:
        ids=push(mat,ring)
        if prev is None:
            if not bank:f.append(ids[::-1])
            elif max(p.z for p in ring)>level(0):
                # The bank closes the buried cross-section. Cap only the exposed edge.
                f.append(push(mat,[(p.x,p.y,max(level(0),p.z)) for p in ring])[::-1])
        else:
            for i in range(len(ring)):f.append((prev[i-1],prev[i],ids[i],ids[i-1]))
        prev=ids
    f.append(ids)
def rod(mat,a,c,r,r2=None,n=7):
    d=(c-a).normalized()
    u=d.cross(east if abs(d.dot(east))<.95 else north).normalized()
    w=d.cross(u)
    loft(mat,[[p+rad*(u*cos(2*pi*i/n)+w*sin(2*pi*i/n)) for i in range(n)] for p,rad in [(a,r),(c,r2 or r)]])
def section(mat,ys,fn):
    loft(mat,[[pt(x,y,z+level(y)) for x,z in fn(y)] for y in ys],bank=ys[0]==0)
def bar(mat,ys,center,w,z,d):
    section(mat,ys,lambda y:[(center(y)+a*w/2,z+h*d) for a,h in [(-1,0),(1,0),(1,-1),(-1,-1)]])
ys=list(range(0,346,5))
section(white,ys,lambda y:[(-half(y),0),(half(y),0),(half(y)-.15,-.68),(-half(y)+.15,-.68)])
section(white,ys,lambda y:[(a*(4.7-ratio(y)*1.8-h*.5),-.3-h*(3-.4*ratio(y))) for a,h in [(-1,0),(1,0),(1,1),(-1,1)]])
for s in [-1,1]:
    def edge(y):return s*half(y)
    bar(road,ys,lambda y:edge(y)-s*6.72,12,.04,.05)
    bar(cycle,ys,lambda y:edge(y)-s*13.85,1.9,.05,.06)
    bar(concrete,ys,lambda y:edge(y)-s*12.83,.24,.33,.36)
    bar(white,ys,lambda y:edge(y)-s*.18,.36,.91,.94)
    bar(white,ys,lambda y:edge(y)-s*12.83,.12,1.13,.14)
    for y in range(0,346,5):
        x=edge(y)-s*12.83
        rod(white,pt(x,y,level(y)+.25),pt(x,y,level(y)+1.08),.065)
    for k in range(1,4):
        for y in range(0,343,9):
            bar(white,[y,y+3],lambda q:edge(q)-s*(.72+3*k),.13,.072,.036)
    for y in range(72,249,5):
        a=4.4-1.8*ratio(y)
        section(white,[y-.24,y+.24],lambda q:[(s*x,z) for x,z in [(a,-.55),(a+14.2,-.55),(a+14.2,-.7),(a+7,-1.3),(a,-2.9)]][::s])
    for y in [12,45,250,297,339]:
        rod(concrete,pt(6*s,y,-.25),pt(6*s,y,level(y)-.49),1.35,3.8,12)
for y in [345]:
    section(concrete,[max(0,y-1),min(345,y+1)],lambda q:[(-half(q),-.45),(half(q),-.45),(half(q),-level(q)-.25),(-half(q),-level(q)-.25)])
def mast_y(t):
    # Cubic Hermite with a 40 degree foot tangent and vertical crown.
    return s0-67*(3*t*t-2*t**3)-117/math.tan(math.radians(40))*t*(1-t)**2
z0=level(s0)
def mast(t):
    return pt(0,mast_y(t),z0+117*t)
def panel(t):
    u=3.95-2.85*t; v=7.15-5.62*t
    return [mast(t)+east*(u*x)+north*(v*y) for x,y in [(-.6,-1),(.6,-1),(1,-.38),(.81,.64),(.32,1),(-.32,1),(-.81,.64),(-1,-.38)]]
loft(white,[panel(i/65) for i in range(66)])
loft(white,[[pt(x,s0+y+4,-.25) for x,y in [(-3,-6),(3,-6),(5,-1),(4,5),(2,9),(-2,9),(-4,5),(-5,-1)]],panel(0)])
for j in range(29):
    y=s0+15+5*j
    lo=0;hi=1
    for _ in range(32):
        t=(lo+hi)/2
        if z0+117*t-level(y)<math.tan(math.radians(26))*(y-mast_y(t)):lo=t
        else:hi=t
    a=pt(0,y,level(y)+.04);c=mast(t)
    rod(white,a,c,.09+.025*j/28)
    rod(silver,a,a.lerp(c,min(.20,2/(c-a).length)),.23,.17)
# Estimated bearing block beneath the four back stays, kept beneath the deck.
# The buried portion of the counterweight is outside this exterior model.
loft(concrete,[[pt(x,y,z) for x,y in [(-3.8,20.8),(3.8,20.8),(3.8,25.2),(-3.8,25.2)]]
               for z in (-.25,level(23)-.32)])
for x in [-1.5,-.5,.5,1.5]:
    rod(white,pt(x*1.9,s0-67,level(s0-67)),mast(.976)+east*(x*.62),.254,.254,10)
    rod(silver,pt(x*1.9,s0-67,level(s0-67)),pt(x*1.87,s0-67,level(s0-67)+1.55),.46,.38)
for m,v,f in mats:
    me=b.data.meshes.new(m.name);me.from_pydata(v,[],f);me.update()
    assert not me.validate(verbose=True)
    me.materials.append(m)
    obj=b.data.objects.new(m.name,me);b.context.scene.collection.objects.link(obj)
b.ops.export_scene.gltf(filepath=str(base/'assut.glb'),export_format='GLB',export_copyright=db['attribution']+'; PNOA © Instituto Geográfico Nacional (Spain)')
s=b.context.scene
s.world=b.data.worlds.new('Day');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.235,.41,.62,1)
b.ops.object.light_add(type='SUN',rotation=(.68,-.68,.22));b.context.object.data.energy=4
b.ops.object.camera_add(location=(40,171,126))
cam=b.context.object
cam.rotation_euler=(pt(0,172,51)-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=375;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.filepath=str(base/'assut-preview.png');b.ops.render.render(write_still=True)
