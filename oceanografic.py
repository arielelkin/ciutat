"""L'Oceanogràfic • world-space procedural campus architecture, metres.
Blender -b -P oceanografic.py emits both detail levels. See oceanografic.md.
"""
import bpy as b,math,json,os
from pathlib import Path
from math import sin,cos,tan,sqrt,pi,tau,radians
from mathutils import Vector
from collections import defaultdict
path=Path(__file__).resolve().parent
osm=json.loads((path/'ocean_data.json').read_text())
GRADE=4.25
credit='Map data © OpenStreetMap contributors, ODbL 1.0. PNOA © Instituto Geográfico Nacional (Spain).'
palette={'Shell':(.94,.949,.926),'Lining':(.786,.815,.806),'Ice':(.83,.894,.92),'Glass':(.039,.145,.205),'Azure':(.028,.079,.13),'Stone':(.614,.596,.54),'Pewter':(.45,.516,.545),'Alloy':(.156,.222,.241),'Canopy':(.96,.935,.85),'Deck':(.38,.244,.124),'Shade':(.067,.093,.122),'Panel':(.082,.154,.205),'Blue':(.047,.23,.36)}
def osm_poly(i):
    ps=[tuple(p) for p in osm['ways'][str(i)]]
    if ps[0]==ps[-1]:ps.pop()
    return ps
def ccw(v):
    return v if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(v,v[1:]+v[:1]))>0 else v[::-1]
def centre(i):
    x,y=zip(*osm_poly(i))
    return (min(x)+max(x))/2,(min(y)+max(y))/2
def point(c,r,a,z):return (c[0]+r*cos(a),c[1]+r*sin(a),z)
def rot(c,x,y,angle):return (c[0]+x*cos(angle)-y*sin(angle),c[1]+x*sin(angle)+y*cos(angle))
def mix(a,c,t):return tuple(Vector(a).lerp(Vector(c),t))
def face(m,*pts,smooth=False):
    v,f,s=meshes[m]
    ids=[v.setdefault(tuple(round(q,6) for q in pt),len(v)) for pt in pts]
    ids=tuple(dict.fromkeys(ids))
    if len(ids)<3:return
    f.append(ids);s.append(smooth)
def strip(m,lo,hi,loop=False,smooth=False):
    for j in range(0 if loop else 1,len(lo)):face(m,lo[j-1],lo[j],hi[j],hi[j-1],smooth=smooth)
def beam(p,q,r,m='Pewter',n=5,r2=None):
    if far and r<.19 and m!='Alloy':return
    p,q=Vector(p),Vector(q)
    d=(q-p).normalized()
    if not d.length:return
    v=d.cross(Vector((0,0,1)) if abs(d.z)<.98 else Vector((1,0,0))).normalized()
    u=d.cross(v)
    if far:n=3
    rings=[[a+w*(cos(t*tau/n)*v+sin(t*tau/n)*u) for t in range(n)] for a,w in ((p,r),(q,r2 or r))]
    strip(m,*rings,True,True)
    if r>.22:
        face(m,*reversed(rings[0]));face(m,*rings[1])
def rods(pts,r,m='Pewter',n=5):
    for a,c in zip(pts,pts[1:]):beam(a,c,r,m,n)
def prism(plan,z,h,wall='Stone',roof='Lining',bottom=False):
    p=ccw(plan);a=[(*q,z) for q in p];c=[(*q,h) for q in p]
    strip(wall,a,c,True)
    if roof:face(roof,*c)
    if bottom:face(wall,*reversed(a))
def rect(c,l,w,ang=0):
    return [rot(c,x*l/2,y*w/2,ang) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def box(c,l,w,z,h,m='Stone',ang=0):
    prism(rect(c,l,w,ang),z,h,m,m,z>.07)
def circle(c,r,n=48):
    if far:n=max(12,n//2)
    return [point(c,r,i*tau/n,0)[:2] for i in range(n)]
def ring(c,r,z,w,m='Lining',n=48):
    lo=[(*p,z) for p in circle(c,r,n)]
    hi=[(*p,z) for p in circle(c,r-w,n)]
    strip(m,lo,hi,True)
def cylinders(c,r,base,h,m='Glass',top='Lining',n=48):
    prism(circle(c,r,n),base,h,m,top,base>.07)
def arc(c,r,angle,extent,n,z):
    return [point(c,r,angle+extent*j/n,z) for j in range(n+1)]
def sector(c,r0,r1,angle,extent,n,z,h,m,roof=None):
    a=arc(c,r0,angle,extent,n,z);d=arc(c,r1,angle,extent,n,z)
    q=arc(c,r0,angle,extent,n,h);e=arc(c,r1,angle,extent,n,h)
    strip(m,d,e);strip(m,q,a);strip(roof or m,e,q)
    if z>.05:strip(m,a,d)
    face(m,a[0],d[0],e[0],q[0]);face(m,d[-1],a[-1],q[-1],e[-1])
def shell(c,N,theta,H,peak,R,glass,entry=False):
    # Height on each petal z = H + A u² - B v². A and B follow from
    # centre, clear-span and crown. The restaurant's edge is a plane cut.
    half=pi/N;foot=.23
    t0=R*cos(half);s0=R*sin(half)
    slope=tan(radians(61))
    reach=14.45 if entry else t0+(peak-foot)/slope
    A=(peak-H)/reach**2
    B=(H+A*t0*t0-foot)/(s0*s0)
    def coeff(t):return A*cos(t)**2-B*sin(t)**2
    depth=.12 if entry else .19
    if entry:
        # Convex crown and two concave tangent flanks through the bearings.
        off=3.10;rc=reach-off;join=half/2
        def crown(t):return off*cos(t)+sqrt(rc*rc-(off*sin(t))**2)
        x,y=rot((0,0),crown(join),0,join)
        nx,ny=(x-off)/rc,y/rc
        dx,dy=t0-x,s0-y
        rad=(dx*dx+dy*dy)/(2*(nx*dx+ny*dy))
        cx,cy=x+rad*nx,y+rad*ny
    def rim(t):
        if entry:
            if abs(t)<=join:return crown(t)
            proj=cx*cos(t)+cy*sin(abs(t))
            return proj-sqrt(proj*proj-cx*cx-cy*cy+rad*rad)
        k=slope*cos(t);q=H-foot+slope*t0
        return 2*q/(k+sqrt(k*k-4*q*coeff(t)))
    cylinders(c,glass+.38,-.46,.16,'Stone','Lining',96)
    for k in range(N):
        a=theta+tau*k/N
        panels=(24 if entry else 12)
        seg=panels if far else panels*2
        n=6 if far else 15
        angles=[half*(j*2/seg-1) for j in range(seg+1)]
        def profile(t,r,drop=0):return point(c,r,a+t,H+coeff(t)*r*r-drop)
        # Growth from a shared centre. Explicit underside and edge band.
        layers=[]
        for i in range(n+1):
            layers.append([profile(t,rim(t)*i/n) for t in angles])
        for lo,hi in zip(layers,layers[1:]):
            strip('Shell',hi,lo,smooth=True)
            if not far:
                down=lambda row:[(x,y,z-depth) for x,y,z in row]
                strip('Lining',down(lo),down(hi),smooth=True)
        roof=layers[-1]
        strip('Shell',[(x,y,z-depth) for x,y,z in roof],roof)
        if not far:
            rods(roof,.059,'Shell',5)
            rods([(row[0][0],row[0][1],row[0][2]-depth+.03) for row in layers],.115,'Lining',6)
        shoe=point(c,R,a-half,0)
        cylinders(shoe,.49,-.42,.25,'Lining','Shell',14)
        # Cylindrical glass wall trimmed by each hyperbolic paraboloid.
        north=[profile(t,glass,depth-.02) for t in angles]
        south=[point(c,glass,a+t,.12) for t in angles]
        strip('Glass',south,north)
        if not far:
            for j in range(0,seg,2):
                beam(south[j],north[j],.086,'Pewter')
            for z in [1.1,2.4,3.8,5.2,6.6,8,9.4,10.8,12.2,13.6,15,16.4]:
                for j in range(seg):
                    p,q=north[j:j+2]
                    if min(p[2],q[2])>z:
                        beam((*p[:2],z),(*q[:2],z),.041,'Pewter',4)
        # Entrance doors and raised secondary lintels.
        if entry:
            sector(c,glass+.1,glass+.65,a-.28,.56,10,2.74,2.98,'Lining')
            for da in [-.185,.185]:
                centrepoint=point(c,glass+.32,a+da,0)
                cylinders(centrepoint,1.207,-.21,2.67,'Azure','Pewter',24)
                cylinders(centrepoint,1.32,2.56,2.75,'Shell','Shell',24)
                if not far:
                    for theta0 in range(8):
                        xyz=point(centrepoint,1.21,theta0*pi/4,0)
                        beam(xyz,(*xyz[:2],2.65),.058)
def aviary():
    c=centre(23433778)
    r=16.09;h=26-r
    low=-math.asin((h-.19)/r)
    cylinders(c,r*cos(low)+.15,-.45,.2,'Stone',None,72)
    ring(c,r*cos(low)+.15,.2,.39)
    n=20 if far else 32
    levels=10 if far else 16
    def node(i,j):
        t=low+(pi/2-low)*j/levels
        return point(c,r*cos(t),i*tau/n,h+r*sin(t))
    for j in range(levels):
        for i in range(n):
            a=node(i,j);d=node(i,j+1);e=node(i+1,j)
            beam(a,d,.057 if i%2 else .081,'Alloy',4)
            beam(a,e,.054 if j%2 else .085,'Alloy',4)
            if j<levels-1 and not far:
                beam(e,d,.032,'Alloy',3)
                beam(a,node(i+1,j+1),.027,'Alloy',3)
            if j==0:beam((*a[:2],-.29),a,.16,'Pewter')
    cylinders(c,.46,25.78,26,'Alloy','Pewter',16)
def arctic():
    c=(731.42,137.51)
    r,h=22,11.5
    R=(r*r+h*h)/(2*h)
    n,k=(36,8) if far else (72,21)
    def pt(i,j):
        t=math.asin(r/R)*(1-j/k)
        return point(c,R*sin(t),tau*i/n,h-R+R*cos(t))
    for j in range(k):
        strip('Ice',[pt(i,j) for i in range(n)],[pt(i,j+1) for i in range(n)],True,True)
    cylinders(c,22,-.48,.13,'Lining',None,72)
    if not far:
        for i in range(0,n,3):rods([pt(i,j) for j in range(k-1)],.038,'Pewter',4)
        for j in [3,6,9,12,15]:rods([pt(i,j) for i in range(n+1)],.036,'Pewter',4)
    sector(c,18,28.1,radians(-10),radians(162),48,-.4,4.27,'Lining','Shell')
    for deg in [-176,153,-11]:
        a=radians(deg);q=point(c,22.94,a,0)
        box(q,6.7,3.8,-.4,3.15,'Lining',a)
        box(point(c,26.35,a,0),.16,2.76,-.07,2.62,'Glass',a)
def redsea():
    # The fan of transverse ribs curves down to the edge of the auditorium.
    c=(764.77,69.28);a=radians(-78);width=radians(116.7)
    n=18 if far else 42;k=6 if far else 16
    def p(i,j):
        t=i/n;v=j/k
        return point(c,35*v,a+width*t,3.77+(2.6*sin(pi*t)+.8)*sin(v*pi*.87)+.68*v)
    for i in range(n):
        strip('Shell',[p(i,j) for j in range(k+1)],[p(i+1,j) for j in range(k+1)],smooth=True)
        if i%3==0:rods([p(i,j) for j in range(k+1)],.068,'Pewter')
    rim=[p(0,j) for j in range(k)]+[p(i,k) for i in range(n)]+[p(n,j) for j in range(k,0,-1)]
    strip('Glass',[(*q[:2],-.3) for q in rim],rim,True)
    strip('Shell',[(*q[:2],q[2]-.32) for q in rim],rim,True)
    for q in rim:beam((*q[:2],-.2),q,.119,'Lining')
def tent(c,r,phase,h,n=6):
    # Membrane with pointed anchors and a low central crown.
    def p(i,t):
        a=phase+tau*i/(n*10)
        bump=(.5+.5*cos(n*(a-phase)))**3
        return point(c,r*(.764+.236*bump)*t,a,h*(1-.23*t*t)+t*t*(2.66*bump-1.42))
    for j in range(5):strip('Canopy',[p(i,(j+1)/5) for i in range(n*10)],[p(i,j/5) for i in range(n*10)],True,True)
    for j in range(n):
        tip=p(j*10,1)
        beam((*tip[:2],-.35),tip,.158,'Pewter')
        rods([p(j*10,k/5) for k in range(6)],.071,'Lining')
    cylinders(c,r*.61,-.3,h*.612,'Glass','Shade',36)
def dolphin():
    c=(836.4,151.8);a=radians(-121);width=radians(110.7)
    # Arc of stepped stands, outer tensile roof and inclined back stays.
    k=7;n=42 if far else 84
    for i in range(17):
        r=35.55+i*.90
        z=.31+i*.495
        sector(c,r,r+.90,a,width,n,-.33 if i==0 else z-.496,z,'Stone','Blue' if i%4 else 'Lining')
    sector(c,50.85,51.48,a,width,n,-.3,8.35,'Stone')
    # Recessed arena access gallery and continuous soffit under the seats.
    strip('Shade',arc(c,50.85,a,width,n,8.12),arc(c,35.55,a,width,n,.13))
    for k0 in range(9):
        az=a+width*k0/8
        beam(point(c,47.5,az,-.18),point(c,47.5,az,6.1),.213,'Stone')
    # Concrete aprons returning to grade at the two ends of the stands.
    for angle in (a,a+width):
        face('Lining',point(c,35.55,angle,.21),point(c,50.85,angle,8.21),point(c,50.85,angle,-.33),point(c,35.55,angle,-.33))
    # Fit an annular sector to the four PNOA corners, independently
    # of the stands. Slightly concave tensioned hems between seven bays.
    origin=(837.55,155.95);start=radians(-114.89);span=radians(102.63)
    def cover(i,j):
        u=i/n;t=j/6
        w=cos(k*tau*u)
        r=44.85+16.09*t+.48*(1-w)*(1-2*t)
        return point(origin,r,start+span*u,14.54+2.6*t+.77*w-.94*sin(t*pi))
    for j in range(6):strip('Canopy',[cover(i,j+1) for i in range(n+1)],[cover(i,j) for i in range(n+1)],smooth=True)
    for i in range(0,n+1,n//k):
        d=cover(i,6)
        az=start+span*i/n
        p=point(origin,66.45,az,-.37)
        beam(p,d,.231,'Pewter')
        beam(point(c,51,a+width*i/n,7.79),cover(i,2),.204,'Pewter')
        rods([cover(i,j) for j in range(7)],.115)
        for sign in (-1,1):
            m=i+sign*n//(2*k)
            if 0<=m<=n:
                anchor=point(origin,68.25,start+span*m/n,-.37)
                beam(anchor,d,.147,'Lining')
                if sign==1:cylinders(anchor,.32,-.4,.33,'Stone','Lining',8)
    for r in [0,6]:rods([cover(i,r) for i in range(n+1)],.13,'Lining')
    for i in range(0,n+1,n//k):
        beam(point(c,35.55,a+width*i/n,.54),point(c,51,a+width*i/n,8.93),.13,'Lining')
def service():
    for wid,H in [(23433782,4.35),(454324310,4),(454324311,4.65),(454324312,8.85),(454324313,6.6),(634990649,3),(634990650,3),(634992769,3.8),(634992770,4.3),(697629772,4.8),(697629773,4.65),(697632524,5.5),(1111483946,3.6),(1111483969,4.2)]:
        shape=osm_poly(wid)
        edge=wid in (454324311,1111483946)
        if edge:
            # The OSM way is also the shore. Keep the low concrete sill just
            # inside the bank, above the coping, with inset glazing behind.
            inset=[]
            for j,q in enumerate(shape):
                def n(a,c):
                    dx,dy=c[0]-a[0],c[1]-a[1]
                    return Vector((-dy,dx)).normalized()
                u=n(shape[j-1],q);v=n(q,shape[(j+1)%len(shape)])
                dr=(u+v)*(.13/max(.23,1+u.dot(v)))
                if ccw(shape)!=shape:dr=-dr
                inset.append(tuple(Vector(q)+dr))
            prism(inset,-.6,.24,'Stone','Stone')
            shape=inset
        prism(shape,.24 if edge else -.38,H-.47,'Stone' if wid in [454324312,697632524] else 'Glass',None)
        prism(shape,H-.47,H,'Lining','Shell')
        for q,p in zip(shape,shape[1:]+shape[:1]):
            l=math.dist(q,p)
            for i in range(math.ceil(l/4)):
                v=mix(q,p,i/math.ceil(l/4))
                beam((*v,-.17),(*v,H-.38),.117,'Lining')
    # Northern service building array and rooftop panel grids.
    a=radians(-52.5)
    for i in (-1,0,1):
        c=rot((904.3,200.3),31.26*i,0,a)
        box(c,30.75,29.3,-.48,15.78,'Stone',a)
        box(c,31,29.55,15.78,16.81,'Lining',a)
        # Dark panel rectangles are offset on the pale roofs. Their
        # long edges run across, not along, the row of service buildings.
        if not far:
            for sign in (-1,1):
                box(rot(c,15.28*sign,0,a),.23,29.42,16.79,17.33,'Shell',a)
                box(rot(c,0,14.61*sign,a),30.29,.21,16.79,17.33,'Shell',a)
        c=rot((905.90,202.62),31.88*i,0,radians(-52.44))
        box(c,8.94,14.50,16.81,17.05,'Panel',a)
        if not far:
            for t in range(-5,6):
                box(rot(c,t*.89,0,a),.078,14.49,17.045,17.13,'Pewter',a)
            for t in range(-3,4):
                box(rot(c,0,t*2.40,a),8.94,.081,17.045,17.14,'Pewter',a)
    # Museum-shop sector, ticket office canopies and shaded entry gates.
    c=(521.75,97.3)
    sector(c,2,12.4,radians(-76.3),pi/2,24,-.35,6.18,'Glass','Shell')
    sector(c,15.6,35.63,radians(-76.3),pi/2,32,-.35,10.56,'Glass','Shell')
    for j in range(13):
        t=radians(-76.3)+pi*j/24
        beam(point(c,15.6,t,10.55),point(c,35.63,t,10.55),.074)
        beam(point(c,35.63,t,-.2),point(c,35.63,t,10.54),.143)
    for j in range(8):
        t=radians(-76.3)+pi*j/14
        beam(point(c,12.4,t,4.7),point(c,15.6,t,7.5),.154)
    turn=radians(18.9)
    for offset in [-21,-16,-11,0,5,10,20]:
        c=rot((667,-16),offset,0,turn)
        box(c,4.74,5.98,3.25,3.58,'Canopy',turn)
        for u in (-2.03,2.03):
            for v in (-2.59,2.59):
                p=rot(c,u,v,turn)
                beam((*p,-.13),(*p,3.32),.127,'Alloy')
        box(c,.93,2.63,-.31,1.25,'Blue',turn)
    for c in [(602.21,-55.66),(630.71,-46.19),(681.93,-29.65),(710.47,-20.3)]:
        box(c,5.42,5.73,-.37,2.78,'Glass',turn)
        box(c,5.88,6.18,2.78,3.2,'Lining',turn)
    # Aquatic facilities and treatment plant.
    for i in range(7):
        c=rot((816.42,189.68),5.41*i-17,0,radians(28))
        a=radians(-47)
        beam((*rot(c,-5,0,a),2.28),(*rot(c,5,0,a),2.28),1.75,'Lining',14)
        box(c,10,2.86,-.37,1.69,'Stone',a)
def entrance_name():
    # Plain text, with each character tangent to the circular arrival façade.
    # No logo or image textures. Blender's own built-in font.
    text='OCEANOGRÀFIC'
    for k,glyph in enumerate(text):
        curve=b.data.curves.new('Letter','FONT')
        curve.body=glyph
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.size=1.02
        curve.resolution_u=4
        curve.fill_mode='FRONT'
        ob=b.data.objects.new('Letter',curve)
        b.context.scene.collection.objects.link(ob)
        b.context.view_layer.update()
        data=ob.evaluated_get(b.context.evaluated_depsgraph_get()).to_mesh()
        angle=radians(-71.5)+(k-(len(text)-1)*.5)*.069
        def xyz(i):
            p=data.vertices[i].co
            return point((659.30,7.34),13.11,angle+p.x/13.11,4.59+p.y)
        for f in data.polygons:
            if f.area>1e-6:face('Lining',*[xyz(i) for i in f.vertices])
        b.data.objects.remove(ob,do_unlink=True)
        b.data.curves.remove(curve)
def generate():
    shell((659.30,7.34),3,radians(48.5),11,21,30/sqrt(3),12.8,True)
    shell((695.28,71.96),8,radians(18.55),8,12,17.75,13.4)
    aviary();arctic();redsea();dolphin()
    tent((564.07,-24.86),17.95,radians(18.4),8.56)
    tent((775.96,98.78),12.3,radians(13.7),9.2,5)
    tent((757.22,26.28),11.85,radians(5.5),5.49,4)
    service()
    if not far:entrance_name()
    for name,(v,f,smooth) in meshes.items():
        data=b.data.meshes.new('OC '+name)
        data.from_pydata([(x,y,z+GRADE) for x,y,z in v],[],f)
        data.update()
        assert not data.validate(verbose=True),name
        for p,s in zip(data.polygons,smooth):p.use_smooth=s
        mat=b.data.materials.new('OC '+name)
        mat.use_nodes=True
        mat.diffuse_color=(*palette[name],1)
        node=mat.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value=mat.diffuse_color
        node.inputs['Metallic'].default_value=.47 if name in ['Glass','Azure','Alloy','Pewter','Panel'] else .014
        node.inputs['Roughness'].default_value=.17 if name in ['Glass','Azure','Panel'] else .54
        data.materials.append(mat)
        ob=b.data.objects.new('OC '+name,data)
        b.context.scene.collection.objects.link(ob)
    out='oceanografic-distant.glb' if far else 'oceanografic.glb'
    b.ops.export_scene.gltf(filepath=str(path/out),export_yup=True,export_format='GLB',export_copyright=credit)
for far in (True,False):
    b.ops.wm.read_factory_settings(use_empty=True)
    meshes=defaultdict(lambda:({},[],[]))
    generate()
def render():
    sc=b.context.scene
    sc.world=b.data.worlds.new('Daylight')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.71,.96,1)
    if (path/'ocean_site.glb').exists():b.ops.import_scene.gltf(filepath=str(path/'ocean_site.glb'))
    else:b.ops.mesh.primitive_plane_add(size=3500,location=(710,56,GRADE))
    b.ops.object.light_add(type='SUN',rotation=(.74,-.45,.12))
    b.context.object.data.energy=3
    b.context.object.data.angle=.11
    b.ops.object.camera_add()
    cam=b.context.object
    sc.camera=cam
    sc.render.engine='CYCLES'
    sc.cycles.samples=8
    sc.cycles.use_denoising=True
    sc.render.resolution_x=1440
    sc.render.resolution_y=860
    sc.render.resolution_percentage=100
    cam.data.clip_end=1600
    for name,position,aim,focal in [('preview',(445,-275,320),(706,58,11),29),('shells',(680,-61,32),(663,19,12),41),('restaurant',(640,113,29),(695,72,10),44)]:
        cam.location=Vector(position)
        cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=focal
        sc.render.filepath=str(path/('oceanografic-'+name+'.png'))
        b.ops.render.render(write_still=True)
if not os.environ.get('SKIP_RENDER'):render()
