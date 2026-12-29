"""Palau de les Arts, parametric exterior. Blender 5, metres."""
import bpy as b
from math import sin,cos,pi,sqrt
from mathutils import Vector
from pathlib import Path
out=Path(__file__).parent
def build(distant):
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    def material(name,col,metal=0):
        m=b.data.materials.new(name)
        m.use_nodes=True
        m.diffuse_color=(*col,1)
        p=m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value=m.diffuse_color
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=.32 if metal else .6
        return m
    cladding=material('Shell ceramic',(.91,.93,.95))
    tile=material('Painted white',(.93,.965,1),.05)
    concrete=material('Formwork',(.78,.765,.71))
    metal=material('Feather',(.83,.88,.92),.24)
    glass=material('Sea glass',(.048,.175,.235),.49)
    dark=material('Deep blue',(.017,.036,.083),.26)
    plant=material('Garden',(.05,.13,.048))
    # Set levels before generating cross sections. Only the space under the
    # 7 m gallery floor and the storeys above the 8.7 m glass change height.
    def level(z):
        if z<14.1:return z*7/14.1
        if z<22.8:return z-7.1
        return 15.7+(z-22.8)*50/(75.02326766-22.8)
    def xyz_at_level(pt):
        x,y,z=pt
        return Vector((x,y,level(z)))
    def grid(name,func,m,n,k,physical=False):
        obj=b.data.meshes.new(name)
        if distant:
            n=max(1,n//2) if n>3 else n
            k=max(1,k//2) if k>3 else k
        xyz=[func(i/n,j/k) for i in range(n+1) for j in range(k+1)]
        if not physical:xyz=list(map(xyz_at_level,xyz))
        quads=[(a,a+k+1,a+k+2,a+1) for i in range(n) for j in range(k) for a in [i*(k+1)+j]]
        obj.from_pydata(xyz,[],quads)
        obj.update()
        assert not obj.validate()
        obj.materials.append(m)
        for p in obj.polygons:p.use_smooth=True
        ob=b.data.objects.new(name,obj)
        sc.collection.objects.link(ob)
        return ob
    groups={}
    def rod(p,q,r,m=tile,name='Support',N=6):
        if distant:
            if name not in {'Raker','Anchor','Support','Mirador edge','Lintel'}:return
            N=5
        p,q=xyz_at_level(p),xyz_at_level(q)
        d=q-p
        rot=d.to_track_quat('Z','Y')
        v,f=groups.setdefault((name,m),([],[]))
        i=len(v)
        for pt in (p,q):
            for j in range(N):
                t=2*pi*j/N
                pos=pt+rot@Vector((r*cos(t),r*sin(t),0))
                # Slice the inclined bearing flush with its horizontal footing.
                if pt is p and name in {'Raker','Anchor','Vestibule'} and p.z<.4:
                    plane=.60 if name=='Anchor' else .35
                    pos+=d*((plane-pos.z)/d.z)
                v.append(pos)
        if name=='Portal':
            rr=[(v[i+j]-p).length for j in range(N)]
            assert abs(min(rr)-r)<1e-5 and abs(max(rr)-r)<1e-5
        for j in range(N):
            k=(j+1)%N
            f.append((i+j,i+k,i+N+k,i+N+j))
        f.extend([tuple(reversed(range(i,i+N))),tuple(range(i+N,i+2*N))])
    def slab(z,h,a,c,m=concrete,x=0):
        z,h=level(z),level(z+h)-level(z)
        b.ops.mesh.primitive_cylinder_add(vertices=32 if distant else 96,radius=1,depth=h,location=(x,0,z+h/2))
        o=b.context.object
        o.name='Terrace'
        o.scale=(a,c,1)
        o.data.materials.append(m)
    def thickness(ob,depth):
        mod=ob.modifiers.new('Depth','SOLIDIFY')
        mod.thickness=depth
        mod.offset=-1
    # Lenticular shell. Tangential circular arcs on the plan and transverse sections.
    spring=level(9)
    crown=level(66)
    tip=level(35.06248)
    rise=crown-tip
    arc_r=(86**2+rise**2)/(2*rise)
    def shell(x,z):
        x=abs(x)
        a=.27
        R=277
        d=R-43.5
        w=sqrt(43.5**2-x*x) if x<=43.5*sin(a) else sqrt(R*R-(x+d*sin(a))**2)-d*cos(a)
        return sqrt(max(0,(34+w)**2-(z-spring)**2))-34
    def hi(x):return crown-arc_r+sqrt(arc_r**2-x*x)
    def lo(x):return spring+(tip-spring)*(x/86)**1.17
    def cut(z):
        t=(z-35)/ (28 if z>35 else 25)
        return 47*(max(0,1.002-sqrt(.024+t*t))**.81)
    for side in [-1,1]:
        for end in [-1,1]:
            # Fill from the diamond edge to the pointed extremity
            def piece(u,v):
                if side*end>0:v=1-v
                z0=9+57*v
                start=cut(z0)
                x=start+(85.99-start)*u
                z=lo(x)+(hi(x)-lo(x))*v
                return end*x,side*max(.015,shell(x,z)),z
            thickness(grid('Ceramic shell',piece,cladding,44,40,physical=True),.41)
    # Nominal cylindrical axis with a V section and a tapered cantilever.
    R=135
    def feather(s,t,under=False):
        a=(s*230-133.6)/R
        w=.05+14.95*(4*s*(1-s))
        r=R+w*(.452*abs(t) if under else .26*max(0,abs(t)-.1)+.218)
        return r*sin(a),t*w,68.4-R+r*cos(a)
    # Narrow paired apertures spaced about 4.3 m apart at the crown.
    slot_a,slot_b=.098,.188
    bays=84
    for sgn in [-1,1]:
        # Centre web and edge bands, interrupted by skylights
        for a,c in ([(0,1)] if distant else [(0,slot_a),(slot_b,1)]):
            for bot in [False,True]:
                def strip(u,v):
                    return feather(u,sgn*(a+(c-a)*(v if (sgn==1)^bot else 1-v)),bot)
                grid('V wing',strip,metal,100,2)
        for i in range(0 if distant else bays):
            f=i/bays
            width=1 if i<13 or i>=bays-13 else .50
            def slat(u,v,bottom):
                return feather(f+u*width/bays,sgn*(slot_a+(slot_b-slot_a)*v),bottom)
            for bottom in [False,True]:
                grid('Feather slats',lambda u,v:slat(u,v if (sgn==1)^bottom else 1-v,bottom),metal,1,1)
            if width<1:
                for edge in [0,1]:
                    grid('Blade',lambda u,v:Vector(slat(edge,u,False)).lerp(Vector(slat(edge,u,True)),v),metal,1,1)
        for t in ([] if distant else [slot_a,slot_b]):
            grid('Skylight reveal',lambda u,v:Vector(feather(u,t*sgn)).lerp(Vector(feather(u,t*sgn,True)),v),metal,72,1)
        rod((-117.5,sgn*1.6,.6),feather(.019,sgn*.68),1.2,metal,"Anchor")
        rod((-114.5,sgn*1.6,.55),feather(.055,sgn*.68),.5,metal,"Anchor")
        rod((-12,sgn*5,49),feather(.5,sgn*.09,True),2.1,metal)
    # Compact bearing seat on the +0.25 m limestone promenade. Geometry under
    # the plaza is buried, avoiding a coincident bottom cap on the pavement.
    slab(.30,.65*14.1/7-.30,5.0,4.0,concrete,-115.7)
    # Split-level circulation decks, east and west glazed viewing galleries.
    slab(0,.80,62,34)
    slab(.29,8.21,35,25)
    slab(8.5,1.3,41,26,tile)
    slab(9.8,16.9,42,29,glass)
    slab(26.6,1.95,61,34,tile)
    slab(28.55,2.55,65,35.8,tile)
    slab(31.1,1.1,55,33,glass)
    slab(32.2,6.1,54,33,concrete)
    slab(38.3,1.3,55,33.6,tile)
    slab(39.6,11,45,20,dark)
    slab(39.6,13,31,24,concrete)
    slab(50.6,1,46,21,tile)
    slab(51.6,8,31,15,concrete)
    slab(59.6,1.2,32,15.8,tile)
    slab(60.8,2.8,19,14,glass)
    slab(63.6,1,16,14,tile)
    # A sequence of punched openings with external reveals and a slender railing.
    foliage=material('Olive',(.12,.19,.04))
    for i in range(82):
        t=i*2*pi/82
        x,y=54*cos(t),33*sin(t)
        rod((x*.993,y*.993,35.8),(x*1.006,y*1.006,35.8),.75,concrete,'Reveal',16)
        rod((x*1.002,y*1.002,35.8),(x*1.009,y*1.009,35.8),.64,dark,'Oculus',16)
        if abs(cos(t))<.71:
            def edge(a,z):
                return 54.85*cos(a),33.5*sin(a),z
            rod(edge(t,39.6),edge(t,40.8),.052,metal,'Balustrade',4)
            for z in [40,40.78]:
                rod(edge(t,z),edge(t+2*pi/82,z),.055,metal,'Balustrade',4)
            for j in range(3):
                a=t+j*.025
                p=Vector((51*cos(a),30*sin(a),39.6))
                h=1.8+.44*cos(33*a)+.24*sin(49*a)
                rod(p,p+Vector((0,0,h)),.86,plant,'Boxwood')
                if i%3==0 and j==0:
                    rod(p,p+Vector((0,0,3.8)),.13,concrete,'Trunk')
                    for k in range(6):
                        rod(p+Vector((0,0,3.7)),p+Vector((cos(k)*.65,sin(k)*.65,4.7+.35*sin(k))),.31,foliage,'Crown',4)
    for side in [-1,1]:
        # Inset side curtain wall and two concrete piers below the terrace
        def facade(t,z):
            return 45*sin(t),side*29*cos(t),z
        for j in range(-23,24):
            t=.04*j
            rod(facade(t,9.8),facade(t,26.6),.124,metal,'Mullion',4)
            if j<23:
                for z in [10.4,15.3,21.2,25.9]:
                    rod(facade(t,z),facade(t+.04,z),.082,metal,'Transom',4)
        for end in [-1,1]:
            rod((end*21,side*25.8,10),(end*35,side*20.8,27),1.3,concrete,'Raker')
            rod((end*8,side*26.7,0),(end*26,side*24.2,15),1.4,concrete,'Raker')
        # Glazed cube, maintenance walk and exposed lift shaft
        for a in range(-6,7):
            rod((a*1.2,side*29.2,10),(a*1.2,side*29.2,26.65),.37,tile,'Lift grille',4)
        for z in [10.1,26.3,29.3]:
            rod((-12,side*29,z),(12,side*29,z),.32,concrete,'Lintel')
        rod((0,side*26.9,10),(0,side*42.95,9.3),1.1)
        rod((0,side*14,49),(0,side*19,64),.8)
        for end in [-1,1]:
            rod((end*17,side*13,48),(0,side*19,64),.8)
    # The east mirador has a vertical parabolic base, followed by glazing
    # sloping at 55 degrees. Its upper limit falls towards the ends.
    from math import tan
    for end in [-1,1]:
        span=28.6 if end==1 else 26.5
        def pt(t,i,offset=0):
            base=(60.1 if end==1 else 57)-30*t*t
            z=14.1
            roof=8.70*sqrt(max(.001,1-t*t))
            bend=2.65*(1-t*t)
            rise=[0,bend,roof][i]
            return end*(base+max(0,rise-bend)/tan(55*pi/180)+offset),end*span*t,z+rise
        grid('Mirador',lambda u,v:pt((u-.5)*1.999,round(v*2)),glass,40,2)
        for j in range(41):
            t=(j/40-.5)*1.999
            for i in range(2):
                rod(pt(t,i,.17),pt(t,i+1,.17),.20,tile,'Mirador fin',4)
            if j!=40:
                t2=t+1.999/40
                for i,r in [(0,.45),(2,.84)]:
                    rod(pt(t,i),pt(t2,i),r,concrete,'Mirador edge',6)
        def front(t):
            return (79 if end==1 else 73)-28*t*t
        # Curved apron below the upper promenade
        def deck(u,v):
            t=u*2-1
            return end*(front(t)-v*26),end*t*25.5,25.9
        thickness(grid('Apron',deck,tile,40,1),2.2)
        for j in range(40):
            for z in (26.1,27.15):
                def rail(k):
                    t=k/20-1
                    return end*front(t),end*t*25.5,z
                rod(rail(j),rail(j+1),.115,metal,'Apron rail',5)
            rod(rail(j),Vector(rail(j))-Vector((0,0,1.3)),.069,metal,'Apron rail',4)
        def slope(t,h):
            return end*(35+1.3*h-17*t*t),end*t*23,h
        grid('Entrance',lambda u,v:slope(2*u-1,v*14.1),glass,32,1)
        for j in range(-16,17):
            rod(slope(j/16,0),slope(j/16,14.1),.14,metal,'Vestibule',4)
        def underside(u,v):
            t=(2*u-1)*.999
            return (end*(46-21*t*t+v*14),end*t*28.5,14.1)
        thickness(grid('Observation floor',underside,tile,40,1),.6)
        def brow(u,v):
            t=(u*2-1)*.999
            x,y,z=pt(t,2)
            return x-end*3*v,y,z+v*(25.9-z)
        grid('Haunch',brow,concrete,40,1)
        for side in [-1,1]:
            rod((end*34,side*19,0),(end*50,side*18,14.1),1.75,concrete,'Raker')
            rod((end*42,side*17,6.7),(end*43.1,side*18.6,6.7),1.58,glass,'Portal',18)
        # Upper gallery over the triangular observation window
        for j in range(-12,13):
            y=j*1.45
            x=53-.022*y*y
            rod((end*x,y,30.5),(end*(x+3.1),y,43.4),.15,tile,'High gallery',4)
        grid('Upper glazing',lambda u,v:(end*(53-.022*((u-.5)*34.8)**2+v*3.1),end*(u-.5)*34.8,30.5+v*12.9),glass,24,1)
    for (name,m),(v,f) in groups.items():
        data=b.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        assert not data.validate()
        data.materials.append(m)
        sc.collection.objects.link(b.data.objects.new(name,data))
    # Bake the shell offsets before joining objects by material.
    for ob in list(sc.objects):
        if len(ob.modifiers):
            b.context.view_layer.objects.active=ob
            outside=len(ob.data.polygons)
            b.ops.object.modifier_apply(modifier=ob.modifiers[0].name)
            ob.data.set_sharp_from_angle(angle=pi/4)
            if ob.active_material==cladding:
                # The original grid is the outward skin. Solidify appends
                # its inward copy and the narrow returns around the perimeter.
                import bmesh
                assert all(f.normal.y*f.center.y>0 for f in list(ob.data.polygons)[:outside])
                for outer in (False,True):
                    bm=bmesh.new()
                    bm.from_mesh(ob.data)
                    bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.index<outside)!=outer],context='FACES')
                    if outer:dst=ob.data
                    else:
                        dst=b.data.meshes.new('Shell lining')
                        dst.materials.append(tile)
                        sc.collection.objects.link(b.data.objects.new('Shell lining',dst))
                    bm.to_mesh(dst)
                    bm.free()
                    dst.update()
    for mat in list(b.data.materials):
        obs=[ob for ob in sc.objects if ob.active_material==mat]
        if not obs:continue
        b.ops.object.select_all(action='DESELECT')
        for ob in obs:ob.select_set(True)
        b.context.view_layer.objects.active=obs[0]
        if len(obs)>1:b.ops.object.join()
        obs[0].name=mat.name
    b.ops.object.select_all(action='SELECT')
    # Every shell section has a continuous slope through the deck elevations.
    for x in range(1,86):
        assert abs(lo(x+.01)-2*lo(x)+lo(x-.01)) < .00001
    b.ops.object.transform_apply(location=True,rotation=True,scale=True)
    import runpy
    runpy.run_path(str(out/"trencadis.py"))["apply"](cladding,"Palau",distant=distant)
    b.ops.export_scene.gltf(filepath=str(out/('palau-distant.glb' if distant else 'palau.glb')),export_apply=True,export_yup=True,
        export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. PNOA © Instituto Geográfico Nacional (Spain).')
    return sc,material

build(True)
sc,material=build(False)
sc.world=b.data.worlds.new('Sky')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.72,1,1)
b.ops.object.light_add(type='SUN',rotation=(.74,.22,-.3))
b.context.object.data.energy=3
b.ops.mesh.primitive_plane_add(size=2200)
b.context.object.data.materials.append(material('Pool',(.04,.31,.4),.45))
b.ops.object.camera_add(location=(153,-247,54))
cam=b.context.object
cam.rotation_euler=(Vector((-5,0,31))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=44
sc.camera=cam
sc.render.engine='CYCLES'
sc.cycles.samples=8
sc.cycles.use_denoising=True
sc.render.resolution_x=1024
sc.render.resolution_y=640
sc.render.resolution_percentage=100
sc.render.filepath=str(out/'palau-preview.png')
b.ops.render.render(write_still=True)
