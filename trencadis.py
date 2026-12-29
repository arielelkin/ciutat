"""UV charts in real metres, using the same materials in Blender and glTF."""
from pathlib import Path
from math import atan2, asin, sin, cos, copysign, sqrt, pi, hypot
from itertools import product
from mathutils import Vector
import bpy as b

BASE=Path(__file__).parent
REPEAT=1.75
DIRECTIONS=[Vector(v).normalized() for v in product((-1,0,1), repeat=3) if any(v)]
def planar(face):
    # Snap to a shared chart on adjacent panels. Projection along a nearby
    # normal avoids the severe stretching of long narrow wedge facets.
    n=max(DIRECTIONS,key=lambda t:t.dot(face.normal))
    x=n.cross(Vector((0,0,1) if abs(n.z)<.93 else (0,1,0))).normalized()
    y=n.cross(x)
    return lambda v:(v.dot(x),v.dot(y))

def shell(p):
    # Meridional arc along the 3 tangent circles, then distance up the
    # transverse section from a datum partway up the shell.
    x,y,z=p
    u=abs(x)
    a=.27
    if u<43.5*sin(a):distance=43.5*asin(u/43.5)
    else:distance=43.5*a+277*(asin((u+(277-43.5)*sin(a))/277)-a)
    q=z-9*7/14.1
    r=hypot(abs(y)+34,q)
    return copysign(distance,x),r*(atan2(q,abs(y)+34)-.48)
def dome(face):
    # Three 120° gores, each centred above the equator. Their joints are
    # meridians of the mesh, away from the principal ±Y sight lines. Blend
    # equal-area (exponent .5) and stereographic (1) radial projection.
    w=2*pi/3
    az=(int((atan2(face.center.y,face.center.x)%(2*pi))/w)+.5)*w
    lat=.49
    axis=Vector((cos(az)*cos(lat),sin(az)*cos(lat),sin(lat)))
    east=Vector((-sin(az),cos(az),0))
    up=axis.cross(east)
    def mapping(p):
        q=.952*(2/(1+p.dot(axis)/p.length))**.70
        return p.dot(east)*q,p.dot(up)*q
    return mapping
def turret(face):
    # Unroll the conical frustum around one seam, retaining slant length.
    x0=copysign(167.55,face.center.x)
    y0=13.05
    theta0=atan2(face.center.y-y0,face.center.x-x0)
    slope=4.85/hypot(4.85,15)
    def mapping(p):
        t=atan2(p.y-y0,p.x-x0)
        t=theta0+(t-theta0+pi)%(2*pi)-pi
        l=hypot(p.y-y0,p.x-x0)/slope
        return l*cos(t*slope),l*sin(t*slope)
    return mapping
def charts(data,building,color):
    repeat=REPEAT
    uv=data.uv_layers.new(name='Trencadis metres')
    for f in data.polygons:
        pts=[data.vertices[k].co for k in f.vertices]
        if building=='Hemisferic':mapping=dome(f)
        elif building=='Palau' and abs(f.normal.y)>.35:mapping=shell
        elif building=='Umbracle' and color=='white' and abs(f.normal.z)<.9:mapping=turret(f)
        else:mapping=planar(f)
        coords=[Vector(mapping(p)) for p in pts]
        # At rim caps and bevels fall back to a dominant direction if
        # edge lengths would be compressed or expanded excessively.
        if building!='Hemisferic':
            for i,p in enumerate(pts):
                size=(p-pts[i-1]).length
                if not .73*size<=(coords[i]-coords[i-1]).length<=1.33*size:
                    coords=list(map(planar(f),pts))
                    break
        for i,(u,v) in zip(f.loop_indices,coords):
            uv.data[i].uv=(u/repeat,v/repeat)
    data.update()
def apply(mat,building,color='white',distant=False):
    mat.name=f'Trencadis {color} {building}'
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.31
    p.inputs['Metallic'].default_value=0
    avg={'white':(.826,.834,.823),'blue':(.033,.027,.145),'azure':(.118,.394,.477)}
    mat.use_backface_culling=True
    if building=='Palau':avg['white']=(.948,.95,.94)
    if distant:
        mat.diffuse_color=(*avg[color],1)
        p.inputs['Base Color'].default_value=mat.diffuse_color
        return
    mat.diffuse_color=(1,1,1,1)
    p.inputs['Base Color'].default_value=mat.diffuse_color
    for o in b.context.scene.objects:
        if o.type=='MESH' and o.active_material==mat:charts(o.data,building,color)
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    def texture(name,y):
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=b.data.images.load(str(BASE/('trencadis-'+name+'.png')),check_existing=True)
        tex.location=(-690,y)
        tex.extension='REPEAT'
        if name=='normal':tex.image.colorspace_settings.name='Non-Color'
        return tex.outputs['Color']
    link(texture("porcelain" if building=="Palau" else color,350),p.inputs['Base Color'])
    normal=nodes.new('ShaderNodeNormalMap')
    normal.location=(-280,-25)
    link(texture('normal',-25),normal.inputs['Color'])
    link(normal.outputs['Normal'],p.inputs['Normal'])

def lining():
    # Cycles ignores viewport culling. Add a plain reverse shader only after
    # GLB export so the portable material remains a single-sided PBR surface.
    for m in b.data.materials:
        if not m.name.startswith('Trencadis ') or not m.use_nodes:continue
        nodes=m.node_tree.nodes
        output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
        surface=output.inputs['Surface']
        original=surface.links[0].from_socket
        geometry=nodes.new('ShaderNodeNewGeometry')
        reverse=nodes.new('ShaderNodeBsdfDiffuse')
        reverse.inputs['Color'].default_value=(.68,.7,.72,1)
        mix=nodes.new('ShaderNodeMixShader')
        geometry.location=(240,470)
        reverse.location=(240,-300)
        mix.location=(515,120)
        output.location=(740,120)
        link=m.node_tree.links.new
        link(geometry.outputs['Backfacing'],mix.inputs[0])
        link(original,mix.inputs[1])
        link(reverse.outputs[0],mix.inputs[2])
        link(mix.outputs[0],surface)
