"""L'Umbracle • procedural pavilion, plaza and Mediterranean planting, metres."""
import bpy as b, math, random
from pathlib import Path
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector
from collections import defaultdict
path=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
distant=False
groups=defaultdict(lambda:([],[]))
colors={'Turrets':(.9,.925,.934),'Ceramic':(.9,.925,.934),'Steel':(.67,.75,.765),'Shade':(.075,.102,.11),'Teak':(.48,.35,.24),'Trunk':(.245,.148,.085),'Stone':(.674,.68,.675),'Earth':(.11,.14,.073),'Palm':(.108,.29,.085),'Pistachio':(.29,.437,.103),'Laurel':(.042,.18,.067),'Blossom':(.595,.088,.18),'Citrus':(.81,.248,.01),'Tile':(.14,.41,.475)}
def poly(m,*pts):
    v,f=groups[m]
    f.append(tuple(range(len(v),len(v)+len(pts))))
    v.extend(pts)
def loft(m,loops,caps=True,wrap=True):
    v,f=groups[m]
    n=len(loops[0])
    start=len(v)
    for i,ring in enumerate(loops):
        k=len(v)
        v.extend(ring)
        if i:
            for j in range(n if wrap else n-1):
                u=(j+1)%n
                f.append((k-n+j,k-n+u,k+u,k+j))
    if caps:
        f.extend([tuple(reversed(range(start,start+n))),tuple(range(k,k+n))])
def rod(a,c,r,m='Ceramic',n=5,r2=None):
    if distant and ((r<.18 and m!='Trunk') or m=='Tile'):return
    a,c=Vector(a),Vector(c)
    d=(c-a).normalized()
    u=d.cross(Vector((1,0,0)) if abs(d.x)<.99 else Vector((0,1,0))).normalized()
    w=d.cross(u)
    rings=[[p+(u*cos(t*tau/n)+w*sin(t*tau/n))*width for t in range(n)] for p,width in ((a,r),(c,r2 or r))]
    loft(m,rings,n>4)
def box(x,y,z,l,w,h,m='Ceramic'):
    loft(m,[[(x+dx*l/2,y+dy*w/2,k) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (z,z+h)])
def ring(x,y,z,r,n=28):
    return [(x+cos(i*tau/n)*r,y+sin(i*tau/n)*r,z) for i in range(n)]
# Retaining block, suspended promenade and parking shadow line.
def cut_deck(a,c,low,high,m):
    # A radius-8 well around each lift shaft. The strip spans the square
    # between the circular void and the edges of the rectangular floor.
    box(0,(a+5.05)/2,low,360,5.05-a,high-low,m)
    box(0,13.05,low,319.1,16,high-low,m)
    if c>21.05:box(0,(c+21.05)/2,low,360,c-21.05,high-low,m)
    for sign in (-1,1):
        cx=sign*167.55
        box(sign*177.775,13.05,low,4.45,16,high-low,m)
        for j in range(64):
            angles=[j*tau/64,(j+1)*tau/64]
            def pt(t,z,outer):
                r=8/max(abs(cos(t)),abs(sin(t))) if outer else 8
                return cx+r*cos(t),13.05+r*sin(t),z
            a0,a1=angles
            corners=[pt(a0,high,False),pt(a0,high,True),pt(a1,high,True),pt(a1,high,False)]
            if j%16==0:corners.pop(1)
            elif (j+1)%16==0:corners.pop(2)
            poly(m,*corners)
            poly(m,pt(a1,low,False),pt(a0,low,False),pt(a0,high,False),pt(a1,high,False))
# Distant export first. The remaining scene renders the close version.
for distant in (True,False):
    b.ops.wm.read_factory_settings(use_empty=True)
    groups.clear()
    cut_deck(-18.37,21.05,-8.31,-.57,'Stone')
    cut_deck(-18.37,28.86,-.57,0,'Stone')
    box(0,21.078,-8.31,359,.04,7.60,'Shade')
    box(0,24.09,0,319,8.48,.055,'Teak')
    for s in (-1,1):
        for x in range(-135,136,5):box(x,s*16.4,.02,.56,.63,.24)
        box(0,s*16.4,0,271,.5,.18)
    for i in range(37):
        x=-180+10*i
        for side in (-1,1):
            if abs(x+5*side)>180:continue
            arcs=[]
            for j in range(13):
                t=j/12
                y=34-6*t-1.6*t*t
                z=-8.28+11.5*t-3.68*t*t
                a=x+side*5*t*t
                arcs.append([(a-.29,y-.33,z),(a+.29,y-.33,z),(a+.29,y+.33,z),(a-.29,y+.33,z)])
            loft('Ceramic',arcs,caps=False)
            rod((x+side*1.25,30.6,-3.45),(x+side*4.85,27.7,-.51),.21)
            rod((x+side*1.25,30.6,-3.45),(x,24.95,-.46),.28)
        rod((x,33.8,-8.25),(x,19,-.37),.42,r2=.65)
        post=max(-179.88,min(179.88,x))
        rod((post,28.6,-.05),(post,28.6,1.14),.07)
    for k in range(4):rod((-180,28.6,.36+.26*k),(180,28.6,.36+.26*k),.042,'Steel')
    # Curved paired steel flanges and web. Ties follow corresponding points on
    # two parabolas, offset vertically by 2.08 m. The floating arches stop short.
    def rib(x,t,high):
        return (x,t*16.4,15.78*(1-t*t)+high*2.08)
    for i in range(109):
        x=-135+2.5*i
        high=i%2
        span=.866 if high else 1
        rings=[]
        segments=20 if distant else 40
        for j in range(segments+1):
            t=span*(2*j/segments-1)
            p=Vector(rib(x,t,high))
            normal=Vector((0,31.56*t,16.4)).normalized()
            rings.append([p+Vector((w,0,0))+normal*h for w,h in [(-.128,-.139),(.128,-.139),(.128,-.11),(.0105,-.11),(.0105,.11),(.128,.11),(.128,.139),(-.128,.139),(-.128,.11),(-.0105,.11),(-.0105,-.11),(-.128,-.11)]])
        if distant:rings=[[q[k] for k in (0,1,6,7)] for q in rings]
        loft('Ceramic',[list(reversed(q)) for q in rings],caps=distant)
        if not distant:
            # Triangulate each flange along the web intersections. The two
            # web triangles share both inner edges with their neighbours.
            cap=[(0,1,3),(1,2,3),(0,3,10),(0,10,11),(10,3,4),(10,4,9),
                 (5,6,4),(6,9,4),(6,7,9),(7,8,9)]
            for station,winding in [(0,1),(-1,-1)]:
                section=rings[station]
                area=0
                for a,c,d in cap:
                    area+=(section[c]-section[a]).cross(section[d]-section[a]).length/2
                    poly('Ceramic',*[section[i] for i in (a,c,d)[::winding]])
                assert abs(area-(2*.256*.029+.021*.22))<.00001

        if high and not distant:
            for j in range(-32,33):
                t=j/32
                for sign in (-1,1):rod(rib(x,.866*t,1),rib(x+sign*2.5,.87*t,0),.035,'Steel',4)
    # Conical stair and lift turrets. Surface around the core is split into
    # radial steps, wrapping partway around the cone to the lower plaza.
    for s in (-1,1):
        x=s*167.55
        y=13.05
        loft('Turrets',[ring(x,y,0,4.92,44),ring(x,y,15,.07,44)])
        for i in range(4):
            for j in range(9):
                a=tau*(j+.5*(i%2))/9
                r=4.94-(i*2.5+3)*.323
                z=i*2.5+3
                rod((x+r*cos(a),y+r*sin(a),z),(x+(r+.045)*cos(a),y+(r+.045)*sin(a),z),.116,'Shade',6)
        for j in range(48):
            t0=pi*.5+s*(.48+j*5.22/48)
            t1=t0+s*5.22/48
            low=-(j+1)*8.25/49
            def wedge(r,t,h):return x+r*cos(t),y+r*sin(t),h
            def step(z):
                return [wedge(r,t,z) for r,t in ((4.85,t0),(8,t0),(8,t1),(4.85,t1))][::s]
            loft('Stone',[step(low-8.25/49-(.06 if j==47 else 0)),step(low)])
            rod(wedge(8,t0,1.14),wedge(8,t1,1.14),.062,'Steel')
            if j%3==0:rod(wedge(8,t0,0),wedge(8,t0,1.14),.06)
        rod((x,y,-8.28),(x,y,.04),4.87,'Shade',40)
        rod((x,y-4.92,.1),(x,y-4.05,2.4),.84,'Shade',12,r2=.65)
        # Semicircular terminal planting and curved parking ramp parapets.
        for j in range(25):
            a,b0=(j/25-.5)*pi,((j+1)/25-.5)*pi
            def edge(r,t,z):return s*(135+r*cos(t)),1.6+r*sin(t),z
            poly('Earth',*[edge(.08,a,.08),edge(10,a,.08),edge(10,b0,.08),edge(.08,b0,.08)][::s])
            poly('Shade',*[edge(10.3,a,.06),edge(16.6,a,.06),edge(16.6,b0,.06),edge(10.3,b0,.06)][::s])
            for r in [10.1,16.7]:rod(edge(r,a,.27),edge(r,b0,.27),.21)
    # Precise bed outlines from the OSM garden polygons, placed relative to roof.
    # Embedded OpenStreetMap polygons in local metres, © OpenStreetMap contributors (ODbL 1.0).
    data={"1103927457": [[35.518, -108.358], [90.217, -108.597], [90.13, -118.171], [75.484, -118.109], [75.463, -120.056], [35.416, -119.873], [35.518, -108.358]], "1103927458": [[35.798, -104.713], [90.497, -104.953], [90.577, -95.37], [75.918, -95.305], [75.933, -93.364], [35.886, -93.195], [35.798, -104.713]], "1103927459": [[-14.59, -104.349], [24.825, -104.547], [24.923, -93.225], [-14.485, -93.022], [-14.59, -104.349]], "1103927460": [[-15.172, -108.91], [24.807, -108.961], [24.751, -120.583], [-15.236, -120.524], [-15.172, -108.91]], "1103927462": [[118.287, -107.983], [118.171, -117.947], [173.631, -117.871], [173.747, -107.893], [118.287, -107.983]], "1103927463": [[128.409, -95.506], [128.45, -104.794], [173.482, -103.97], [173.439, -94.668], [128.409, -95.506]], "1103927464": [[124.986, -95.703], [118.267, -95.901], [118.497, -104.72], [125.209, -104.514], [124.986, -95.703]], "1103927465": [[186.065, -108.149], [185.943, -118.119], [221.091, -118.403], [221.214, -108.433], [186.065, -108.149]], "1103927466": [[186.404, -94.05], [186.287, -104.014], [221.429, -104.303], [221.552, -94.334], [186.404, -94.05]]}
    rng=random.Random(334)
    def shrub(x,y,z,r,h,m):
        a=rng.random()*tau
        loops=[[(x+r*k*cos(a+j*tau/6),y+r*k*sin(a+j*tau/6),z+h*t+rng.uniform(-.07,.07)) for j in range(6)] for t,k in [(0,.7),(.45,1),(1,.54)]]
        if not distant or z>1 and h>2.6:loft(m,loops)
    def palm(x,y):
        height=rng.uniform(6,11.4)
        rod((x,y,.26),(x,y,height),.236,'Trunk',7,r2=.16)
        rod((x,y,height-.8),(x,y,height+.14),.175,'Trunk',7,r2=.47)
        for i in range(15):
            a=i*2.4+x
            d=Vector((cos(a),sin(a),0))
            c=Vector((-sin(a),cos(a),0))
            h=Vector((0,0,1))
            p=Vector((x,y,height))
            l=rng.uniform(2.15,3.8)
            dz=-1.52+3.68*i/14
            tip=p+l*d+h*dz
            mid=p+.47*l*d+h*(.68+dz*.72)
            a1,a2=mid+c*.52-h*.26,mid-c*.52-h*.26
            m=('Palm','Pistachio','Laurel')[i%3]
            if distant:
                if i%2==0:poly(m,p,a2,tip,a1)
                continue
            poly(m,p,mid,a1);poly(m,p,a2,mid)
            poly(m,a1,mid,tip+c*.42,tip+c*.78-h*.21)
            poly(m,mid,a2,tip-c*.78-h*.21,tip-c*.42)
            poly(m,mid,tip-c*.42,tip+h*.15,tip+c*.42)
    def citrus(x,y):
        rod((x,y,.05),(x,y,2.4),.15,'Trunk',6,r2=.09)
        shrub(x,y,1.57,1.7,2.77,'Laurel')
        for s in (-1,1):shrub(x+s*.88,y,1.61,1.16,2.24,'Palm')
        for i in range(5):
            a=rng.random()*tau
            shrub(x+1.6*cos(a),y+1.41*sin(a),2.56,.105,.2,'Citrus')
    beds=[]
    for ident in range(1103927457,1103927467):
        if ident==1103927461:continue
        xy=[(u-105.48,v+107.13) for u,v in data[str(ident)][:-1]]
        xs,ys=zip(*xy)
        beds.append((min(xs),max(xs),min(ys),max(ys)))
        ccw=sum(x*v-y*u for (x,y),(u,v) in zip(xy,xy[1:]+xy[:1]))>0
        poly('Earth',*[(x,y,.13) for x,y in (xy if ccw else xy[::-1])])
        for (x,y),(xx,yy) in zip(xy,xy[1:]+xy[:1]):
            rod((x,y,.15),(xx,yy,.15),.14,'Stone',5)
        for _ in range(round((max(xs)-min(xs))*1.6)):
            shrub(rng.uniform(min(xs)+1,max(xs)-1),rng.uniform(min(ys)+1,max(ys)-1),.13,rng.uniform(.71,1.6),rng.uniform(.32,1.16),rng.choice(['Laurel','Pistachio','Palm','Palm','Laurel','Blossom']))
    def plant(n,fn,offset):
        widths=[b-a-2 for a,b,c,d in beds]
        for i in range(n):
            xx=sum(widths)*(i+.5)/n
            for (a,b,c,d),width in zip(beds,widths):
                if xx<=width:
                    fn(a+1+xx,(c+d)/2+offset*(1 if i%2 else -1))
                    break
                xx-=width
    plant(80,palm,2.01)
    plant(29,citrus,.78)
    for s in [-1,1]:
        for j in range(30):
            a=rng.uniform(-1.48,1.48)
            r=rng.uniform(3.9,8.7)
            shrub(s*(135+cos(a)*r),1.6+sin(a)*r,.12,1.2,rng.uniform(1,2.4),rng.choice(['Laurel','Pistachio','Palm']))
        rod((s*135,1.53,.1),(s*135,1.53,.38),3.92,'Tile',24)
    for i in range(-13,14):
        rod((10*i,26.8,0),(10*i,26.8,3.8),.079,'Steel')
        for s in (-1,1):
            rod((10*i,26.8,3.8),(10*i+.45*s,26.8,3.6),.136,'Steel')
    
    for x in ([] if distant else range(-126,127,9)):
        for y in (-17.35,17.41):
            rod((x,y,.06),(x,y,2.17),.64,'Tile',10,r2=.95)
            rod((x,y,1.65),(x,y,3.47),.87,'Tile',10,r2=.042)
            rod((x,y,2.01),(x,y+.79,2.01),.58,'Shade',10)
    for name,(verts,faces) in groups.items():
        data=b.data.meshes.new(name)
        # Garden now sits at +7.25 m, with supporting arcade feet at +0.25 m.
        # Preserve all profiles at and above the garden.
        # The adjoining esplanade closes the two ends of the podium.
        # Avoid wall-on-wall coincidence at the shared boundary.
        if name=='Stone':
            faces=[f for f in faces if not any(all(abs(verts[i][0]-side)<1e-5 for i in f)
                                              for side in (-180,180)) and not all(abs(verts[i][1]+18.37)<1e-5 for i in f)]
        data.from_pydata([(x,y,z if z>=0 else z*7/8.25) for x,y,z in verts],[],faces)
        data.update()
        assert not data.validate()
        mat=b.data.materials.new(name)
        mat.diffuse_color=(*colors[name],1)
        mat.use_nodes=True
        node=mat.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value=(*colors[name],1)
        if name in ['Steel','Laurel','Pistachio','Palm','Trunk','Blossom','Citrus']:
            for f in data.polygons:f.use_smooth=True
        data.materials.append(mat)
        ob=b.data.objects.new('Umbracle · '+name,data)
        b.context.scene.collection.objects.link(ob)
        if name in ['Tile','Turrets']:
            import runpy
            runpy.run_path(str(path/"trencadis.py"))["apply"](mat,"Umbracle","white" if name=="Turrets" else "azure",distant=distant)
    b.ops.export_scene.gltf(filepath=str(path/('umbracle-distant.glb' if distant else 'umbracle.glb')),export_format='GLB',export_yup=True,export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0. PNOA © Instituto Geográfico Nacional (Spain).')
sc=b.context.scene
sc.world=b.data.worlds.new('Sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.67,.91,1)
b.ops.mesh.primitive_plane_add(size=3500,location=(0,0,-7.01))
b.ops.object.light_add(type='SUN',rotation=(.72,.35,1.6))
b.context.object.data.energy=3
b.ops.object.camera_add(location=(-270,175,112))
cam=b.context.object
sc.camera=cam
cam.rotation_euler=(Vector((-63,0,3))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=31
sc.render.engine='CYCLES'
sc.cycles.samples=32
sc.cycles.use_denoising=True
sc.render.resolution_x=1440
sc.render.resolution_y=740
sc.render.resolution_percentage=100
sc.render.filepath=str(path/'umbracle-preview.png')
b.ops.render.render(write_still=True)
