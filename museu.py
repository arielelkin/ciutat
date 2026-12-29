"""València science museum shell, in metres relative to the lower plaza."""
from pathlib import Path
import bpy as b, math
from mathutils import Vector
from math import sin, cos, pi, sqrt
from collections import defaultdict
path=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
groups=defaultdict(lambda:([],[]))
colors={'Ceramic':(.89,.94,.96),'Silver':(.48,.57,.59),'Roof':(.72,.74,.72),'Glazing':(.072,.24,.31),'Shadow':(.033,.095,.135),'Plaza':(.64,.65,.63),'Steel':(.56,.75,.81)}
def poly(m,*points):
    v,f=groups[m]
    f.append(tuple(range(len(v),len(v)+len(points))))
    v.extend(points)
def beam(a,z,r=.22,w=None,m='Ceramic',n=6):
    if distant:
        if max(r,w or r)<.205:return
        n=4
    a,z=Vector(a),Vector(z)
    d=(z-a).normalized()
    u=d.cross(Vector((0,0,1)) if abs(d.z)<.98 else Vector((1,0,0))).normalized()
    v=d.cross(u)
    ring=[u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
    start=[a+p*r for p in ring]
    end=[z+p*(r if w is None else w) for p in ring]
    verts,faces=groups[m]
    k=len(verts)
    verts.extend(start+end)
    faces.extend([(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n)])
    # Keep exposed caps. Thin glazing bars terminate inside the rails.
    if not distant and r>=.12:
        faces.extend([tuple(reversed(range(k,k+n))),tuple(range(k+n,k+n*2))])
def box(x,y,z,l,w,h,m='Ceramic',bottom=True):
    corners=lambda a:[(x+i*l/2,y+j*w/2,a) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    lo,hi=corners(z),corners(z+h)
    if bottom:poly(m,*reversed(lo))
    poly(m,*hi)
    for i in range(4):poly(m,lo[i-1],lo[i],hi[i],hi[i-1])
def line(pts,r,m='Ceramic',n=6):
    for a,c in zip(pts,pts[1:]):beam(a,c,r,m=m,n=n)
def mix(a,c,t):
    return Vector(a).lerp(Vector(c),t)
for distant in (True,False):
    b.ops.wm.read_factory_settings(use_empty=True)
    groups.clear()
    # lower hall, display levels and suspended north promenade
    box(0,-5,0,197,54,6.6,'Shadow')
    for xx in range(-95,100,10):
        for sign in (-1,1):
            for j in range(7):
                def arc(t):
                    return (xx+sign*5*t,-32.17,5.86*sqrt(max(0,1-t*t)))
                a,c=arc(j/7),arc((j+1)/7)
                poly('Ceramic',a,c,(c[0],-32.17,6.62),(a[0],-32.17,6.62))
                beam(a,c,.18)
    box(0,11,6.38,200,94,0.62)
    box(0,-9,7,197,44,10,'Glazing',bottom=False)
    box(0,-4,16.58,200,50,.82)
    box(0,-46,16.68,201,10,.72)
    box(0,-46,17.4,200,8,.08,'Silver',bottom=False)
    for y in [-50.9,-41.1]:
        box(0,y,17.4,182 if y < -45 else 200,.22,1)
    for x in range(-100,101,10):
        beam((x,28,0),(x,24,7),1.3,1)
        beam((x,26,2),(x,57,6.7),1.28,.19)
        for y in [-30,10]:
            beam((x,y,0),(x,y,17.3),.87)
        for s in (-1,1):
            if s==1:beam((x,-23,0),(x,-35,7),1.22,.96)
            beam((x,-35,7),(x+s*4.8,-28,13),.88,.68)
            beam((x+s*4.8,-28,13),(x,-35,18),.68,.7)
            beam((x,-35,18),(x+s*4.8,-28,24),.83,.56)
            beam((x+s*4.8,-28,24),(x,-35,31.7),.56,.3)
            if s==1:beam((x,-35,7),(x,-50,17),1,.3)
        beam((x,-35,18),(x,-50,17),.85,.29)
        beam((x,-35,18),(x,-25,30),1.3,.85)
        beam((x,-25,30),(x,-40,36),.86,.13)
        for k in (-5,5):
            beam((x,-40,36),(x+k,-32,28),.19,.64)
            beam((x,-40,36),(x+k,-25,34),.22,.58)
            beam((x+k,-32,28),(x,-35,18),.64,.79)
        beam((x,-40,36),(x,-32,33.3),.12,.62)
        beam((x,-32,33.3),(x,-25,30),.62,.8)
        beam((x,-32,7),(x,-32,24),.46)
    box(0,-26,17.4,199,1,11,'Shadow',bottom=False)
    # North and south terrace balustrades, tilted portal sun-breakers.
    for y,z,extent in [(57.9,7,120),(-50.9,18.1,91),(-41.1,18.1,100)]:
        for x in range(-extent,extent+1,4):
            beam((x,y,z),(x,y,z+1),.061,m='Steel')
        for k in range(3):beam((-extent,y,z+.32*k+.32),(extent,y,z+.32*k+.32),.054,m='Steel')
    for xx in range(-95,100,10):
        for j in range(7):
            t=j/6
            beam((xx-4.9,-27-t,22+1.5*j),(xx+4.9,-27-t,22+1.5*j),.089,m='Steel',n=4)
        for side in (-1,1):
            # The reveal curves towards each outer tip just inside its concrete frame.
            line([(xx+side*(4.88*sin(pi*t/2)), -31.3-8.3*t,28.2+7.61*t) for t in (0,.25,.5,.75,1)],.164)
    
    # Arched main roof with alternating outward and inward folds and pointed eaves
    def roof(t,i,x):
        y=-32+53*t+(1-2*t)*abs(i)*7
        d=y+30
        return (x+5*i,y,34.65+.638*d-.00572*d*d-3.3*abs(i)+1.06*t**5)
    for x in range(-100,101,10):
        for s in (-1,1):
            for j in range(16):
                u,v=j/16,(j+1)/16
                a,c,d,e=roof(u,0,x),roof(u,s,x),roof(v,s,x),roof(v,0,x)
                poly('Roof',*( [a,c,d,e] if s>0 else [a,e,d,c]))
            for t in (0,1):
                a,c=roof(t,0,x),roof(t,s,x)
                beam(a,c,.19)
                pivot=(x,15,49.5) if t else (x,-25,28)
                poly('Silver',a,c,pivot)
                beam(c,pivot,.22)
        # Battens along each folded vault. The light edge follows the parabolic ridge.
        line([roof(j/16,0,x) for j in range(17)],.145)
        for side in [-1,1]:
            ridge=[Vector(roof(j/16,0,x))-Vector((0,0,1.3)) for j in range(17)]
            sidewall=[Vector(roof(j/16,side,x)) for j in range(17)]
            for j in range(0,16,2):
                beam(ridge[j],sidewall[j+1],.121)
                beam(ridge[j+2],sidewall[j+1],.121)
            if side==1:line(ridge,.19)
        for side in (-1,1):
            if abs(x+5*side)<101:
                beam((x,15,49.5),(x+side*5,15,39.7),.38,.29)
                beam((x+side*5,15,39.7),(x,15,38),.3)
        if x<100:beam((x,15,38),(x+10,15,38),.55)
        beam((x,15,49.5),(x,21,53.39),.67,.09)
        beam((x,15,49.5),(x,23,41.6),.61,.51)
        beam((x,15,49.5),(x,15,38),.53)
        beam((x,15,38),(x,23,41.6),.53)
    # Five forked tree piers at 40 m centres
    through=set()
    for x in range(-80,81,40):
        # Tapered, faceted piers, divided into paired fins either side of the main web.
        def stem(z,half,depth):
            y=17-z*.057
            return [(x+u*half,y+v*depth,z) for u,v in
                [(-1,-.28),(-.21,-.8),(0,-1),(.21,-.8),(1,-.28),(1,.42),(.18,.79),(0,1),(-.18,.79),(-1,.42)]]
        sections=[stem(0,2.52,2.4),stem(17,2.38,1.87),stem(20,2.82,1.72),stem(23,4.27,1.5)]
        for a,c in zip(sections,sections[1:]):
            for j in range(10):poly('Ceramic',a[j-1],a[j],c[j],c[j-1])
        poly('Ceramic',*sections[-1])
        for s in (-1,1):
            p=(x+s*10,16,32)
            beam((x+s*2.7,16,21.5),p,1.65,1.11,n=8)
            beam((x+s*2,16,18.7),(x+s*5.7,16,25.9),.77,.87)
            for k in (-10,0,10):
                beam(p,(x+s*10+k,15,42),1.2,.64)
                station=x+s*10+k
                if station not in through:
                    through.add(station)
                    beam((station,15,42),(station,22,41.5),.64,.45)
            for k in (-5,5):beam((x+s*10,16,31.8),(x+s*10+k,15,39.7),.77,.55)
            # Web openings and through members visible in the atrium.
            beam((x+2.35*s,17,7),(x+2.23*s,16,21),.26)
        for z in [7,17.4]:beam((x,16,z),(x,25,z+.57),.48,.21)
    # Curved north curtain. Parabolic rails and transverse metal glazing bars.
    def rail(x,i,t):
        y=41.4-14*t-6.2*t**14
        z=7+45*t-10*t**7
        return (x+i*5,y-2.55*(1-abs(i)),z-2.3*t*(1-abs(i)))
    glass_steps=10 if distant else 24
    for x in range(-95,100,10):
        for i in [-1,0,1]:
            if i==1 and x!=95:continue
            line([rail(x,i,j/glass_steps) for j in range(glass_steps+1)],.215 if i else .138)
        for s in (-1,1):
            for j in range(glass_steps):
                u,v=j/glass_steps,(j+1)/glass_steps
                a,c,d,e=rail(x,0,u),rail(x,s,u),rail(x,s,v),rail(x,0,v)
                poly('Glazing' if distant else 'North curtain',*([a,e,d,c] if s>0 else [a,c,d,e]))
                beam(a,c,.068,m='Steel',n=4)
                beam(mix(a,c,.52),mix(e,d,.52),.042,m='Steel',n=4)
            a,c=rail(x,0,1),rail(x,s,1)
            poly('Shadow',*([a,c,(x+s*5,15,49.5),(x,15,46)][::-s]))
            beam(a,(x+s*5,15,49.5),.24)
    # Sloping glazed gables, giant flying buttresses, thin atrium trusses and stairs
    for sign in (-1,1):
        def end(y,z):return (sign*100,y,z)
        top=[(42,7),(31,36),(24,42),(14,50),(4,47),(-6,43.5),(-16,38),(-26,30),(-35,20),(-39,17.4)]
        low=[(42,7),(31,30),(24,41),(14,38),(4,34),(-6,29),(-16,23),(-26,16),(-30,12),(-39,7)]
        for j in range(1,len(top)):
            a,c=end(*top[j-1]),end(*top[j])
            d,e=end(*low[j-1]),end(*low[j])
            panel=[a,c,(sign*100,c[1],7)]
            if j>1:panel.append((sign*100,a[1],7))
            poly('Glazing',*panel[::sign])
            beam(a,c,.63);beam(d,e,.54);beam(c,e,.49);beam(d,c,.42)
            for k in range(1,5):
                p=mix(a,c,k/4)
                beam(p,(p.x,p.y,7),.115,m='Steel')
        for j in range(2,7):
            a=end(*low[j])
            p=(sign*119.5,23-10*(j-2),0)
            beam(p,a,1.02,.52)
            beam((p[0],p[1],0),end(p[1],7),.62,.46)
        beam((sign*119.5,23,0),end(31,30),.83,.5)
        # Two circular segmental arches define a ruled conical tympanum. The upper
        # ring leans over a 30 m by 5 m leaf with fine vertical steel battens.
        def portal(t,outer):
            span,rise=(31,17.4) if outer else (15,5)
            r=(span*span+rise*rise)/(2*rise)
            h=sqrt(max(0,r*r-(span*t)**2))+rise-r
            return (sign*(100.32+(.31*h if outer else .02*h)),-9+t*span,max(0,h))
        portal_steps=20 if distant else 60
        for j in range(portal_steps):
            t,u=2*j/portal_steps-1,2*(j+1)/portal_steps-1
            a,c=portal(t,True),portal(u,True)
            d,e=portal(t,False),portal(u,False)
            poly('Plaza',a,c,e,d)
            beam(a,c,.63)
            beam(d,e,.213)
            if j%2==0:beam(d,a,.048)
            if j:
                beam(d,(sign*100.33,d[1],0),.059,m='Steel')
            if j==0:poly('Silver',d,e,(sign*100.33,e[1],0))
            elif j==portal_steps-1:poly('Silver',d,e,(sign*100.33,d[1],0))
            else:poly('Silver',d,e,(sign*100.33,e[1],0),(sign*100.33,d[1],0))
        # Draw visible glass horizontal joints inside the end buttresses.
        for j in range(1,len(top)):
            a,c=end(*top[j-1]),end(*top[j])
            for z in range(9,int(min(a[2],c[2])),2):
                beam((sign*100.05,a[1],z),(sign*100.05,c[1],z),.056,m='Steel',n=4)
        # A single continuous notched plate around the two inclined buttresses.
        outline=[(100,20),(113.4,20),(113.4,26.2),(118.25,26.2),
                 (118.25,20),(120,20),(120,58),(100,58)][::sign]
        slab=lambda z:[(sign*x,y,z) for x,y in outline]
        lo,hi=slab(6.36),slab(7)
        poly('Ceramic',*hi)
        poly('Ceramic',*reversed(lo))
        for k in range(len(hi)):
            poly('Ceramic',lo[k-1],lo[k],hi[k],hi[k-1])
        for xx in (113.4,118.25):
            beam((sign*xx,20,8),(sign*xx,26.2,8),.07,m='Steel')
            for yy in (20,26.2):beam((sign*xx,yy,7),(sign*xx,yy,8),.075,m='Steel')
        beam((sign*113.4,26.2,8),(sign*118.25,26.2,8),.07,m='Steel')
        box(115 if sign>0 else -112,43 if sign>0 else 47,0,9,10,6.4,'Plaza')
        for xx in [104,119]:
            beam((sign*xx,28,0),(sign*xx,37,6.4),.84,.49)
            beam((sign*xx,28,0),(sign*xx,24,6.4),.84,.49)
        # Single continuous 45 m flight. Tread zero meets the balcony. The final
        # vertical riser meets the 25 cm apron. No boxes or hidden internal caps.
        apron=.25
        rise=17.4-apron
        def flight(t):return 17.4-rise*t
        def span(t,z):return [(sign*95.5+w,-51-45*t,z) for w in (-4.35,4.35)]
        def underside(t):return span(t,max(apron,flight(t)-.72))
        stations=1 if distant else 99
        for j in range(stations):
            t,u=j/stations,(j+1)/stations
            a,c=span(t,flight(t))
            d,e=span(u,flight(u) if distant else flight(t))
            f,g=span(u,flight(u))
            h,k=underside(t)
            l,m=underside(u)
            poly('Plaza',a,d,e,c)
            if not distant:poly('Plaza',d,f,g,e)
            if h[2]>apron:poly('Plaza',h,k,m,l)
            for side,pts in [(1,[a,h,l,f,d]),(-1,[c,k,m,g,e])]:
                polygon=list(dict.fromkeys(pts))
                poly('Plaza',*polygon[::side])
        for x in (91,95.5,100):
            start=1 if x==95.5 else 0
            beam((sign*x,-51-3*start,flight(start/15)+.9),(sign*x,-96,apron+.9),.109)
            for j in range(start,16):
                p=(sign*x,-51-3*j,flight(j/15))
                beam(p,(p[0],p[1],p[2]+.91),.067)
            if x!=95.5:
                beam((sign*x,-51,17),(sign*x,-96,apron+.16),.36)
                beam((sign*x,-51,17.5),(sign*x,-96,apron+.1),.28)
    
    for name,(verts,faces) in groups.items():
        data=b.data.meshes.new(name)
        if not faces:continue
        # Share identical positions and keep material seams distinct.
        unique={}
        ids=[unique.setdefault(tuple(v),len(unique)) for v in verts]
        seen={}
        for f in faces:
            ordered=tuple(ids[i] for i in f)
            key=tuple(sorted(ordered))
            # Shared construction caps at beam joints face into each other.
            seen[key]=None if key in seen else ordered
        data.from_pydata(list(unique),[],[f for f in seen.values() if f])
        data.update()
        assert not data.validate(verbose=True),name
        mat=b.data.materials.new(name)
        mat.use_nodes=True
        node=mat.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value=(*colors.get(name,colors['Glazing']),1)
        if name=='North curtain':
            node.inputs['Metallic'].default_value=.24
            node.inputs['Roughness'].default_value=.17
            node.inputs['Alpha'].default_value=.62
            mat.surface_render_method='BLENDED'
        if name=='Glazing':
            node.inputs['Metallic'].default_value=.37
            node.inputs['Roughness'].default_value=.19
            # Opaque low-roughness glass avoids per-object depth sorting artifacts.
        if name=='Steel':
            for f in data.polygons:f.use_smooth=True
        data.materials.append(mat)
        ob=b.data.objects.new('Museu · '+name,data)
        b.context.scene.collection.objects.link(ob)
    b.ops.export_scene.gltf(filepath=str(path/('museu-distant.glb' if distant else 'museu.glb')),export_format='GLB',export_yup=True,export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0. PNOA © Instituto Geográfico Nacional (Spain).')
sc=b.context.scene
sc.world=b.data.worlds.new('Sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.5,.67,.91,1)
b.ops.mesh.primitive_plane_add(size=3500)
b.ops.object.light_add(type='SUN',rotation=(.72,.35,1.6))
b.context.object.data.energy=3
b.ops.object.camera_add(location=(-254,-296,100))
cam=b.context.object
sc.camera=cam
cam.rotation_euler=(Vector((0,-7,15))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=47
sc.render.engine='CYCLES'
sc.cycles.samples=32
sc.cycles.use_denoising=True
sc.render.resolution_x=1140
sc.render.resolution_y=650
sc.render.resolution_percentage=100
sc.render.filepath=str(path/'museu-preview.png')
b.ops.render.render(write_still=True)
cam.location=Vector((-245,290,90))
cam.rotation_euler=(Vector((0,3,14))-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(path/'museu-preview-north.png')
b.ops.render.render(write_still=True)
