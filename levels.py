"""Metres above the reflecting pools. See levels.md for IGN surface sampling."""
PODIUM=7.25
STREET=5.0
PROMENADE=.25
def approach(station):
    # Interpolate at the deck sampling interval, easing over the crown.
    from math import cos,pi
    anchors=[(0,STREET),(100,9.0),(160,8.0),(280,4.5),(345,4.0)]
    for (a,za),(c,zc) in zip(anchors,anchors[1:]):
        if station<=c:
            return za+(zc-za)*(.5-.5*cos(pi*(station-a)/(c-a)))
    return anchors[-1][1]

def top_level(x,y):
    # The upper esplanade meets the road to the south and the bridge abutment
    # to the east. Do not bend the Umbracle support line.
    f=min(1,max(0,(x-300)/61,(-125.5-y)/8.5))
    # The north-running bridge crowns over the old riverbed.
    if y>-67 and x>-134 or y>=0:
        return PODIUM+1.6*max(0,min(1,(y+67)/46,(143-y)/105))
    west=min(1,max(0,(-x-160)/48))
    return PODIUM+f*(STREET-PODIUM)-west*(1-f)

def calibrate(objects):
    import bmesh
    for ob in objects:
        if ob.type!='MESH': continue
        me=ob.data
        bm=bmesh.new()
        bm.from_mesh(me)
        # Introduce break lines so long triangles follow the same grade on
        # the two sides of each material boundary.
        for axis,limit in [(0,-208),(0,-160),(1,-67),(1,-21),(1,38),(0,300),(0,361),(1,-125.5),(1,-134)]:
            if ob.name in ('Canopy','Tree trunks'):continue
            co=[0.,0.,0.];co[axis]=limit
            normal=[0.,0.,0.];normal[axis]=1.
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=co,plane_no=normal)
        for v in bm.verts:
            x,y,z=v.co
            if z<=.25:continue
            dz=top_level(x,y)-8.5
            if ob.name in ('Canopy','Tree trunks'):
                if y<-126:v.co.z+=dz
            elif z>=7:v.co.z+=dz
            elif z>4.01 or (ob.name=='Ivory coping' and x < -133 and -77 < y < -28):v.co.z+=dz*(z-.25)/6.75
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-8],context='FACES')
        bm.to_mesh(me)
        me.update()
        bm.free()
