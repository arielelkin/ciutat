"""Generate seamless procedural ceramic maps. Run with Blender's bundled NumPy."""
from pathlib import Path
import math, random, struct, zlib
import numpy as np
rng=random.Random(286144)
base=Path(__file__).parent
N=1024
REPEAT_MM=1750
def png(name,rgb):
    def pack(v):return struct.pack('>I',v)
    def chunk(t,v):return pack(len(v))+t+v+pack(zlib.crc32(t+v))
    a=np.clip(np.rint(rgb),0,255).astype('uint8')
    data=b''.join(b'\x00'+row.tobytes() for row in a)
    (base/('trencadis-'+name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack(N)+pack(N)+bytes([8,2,0,0,0]))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
def area(p):
    return sum(x*yy-y*xx for (x,y),(xx,yy) in zip(p,p[1:]+p[:1]))/2
def shards():
    # A periodic Poisson disc cloud. Keep copies in a guard band so
    # triangles and diagonal removal are identical across the four edges.
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    grid={}
    m=40
    cloud=[]
    for _ in range(40000):
        x,y=rng.random()*N,rng.random()*N
        i,j=int(x*m/N),int(y*m/N)
        if any((min(abs(x-a),N-abs(x-a))**2+min(abs(y-b),N-abs(y-b))**2)<25**2
              for u in range(i-2,i+3) for v in range(j-2,j+3)
              for a,b in grid.get((u%m,v%m),[])):continue
        grid.setdefault((i,j),[]).append((x,y))
        cloud.append((x,y))
    points=[];ids=[]
    for k,(x,y) in enumerate(cloud):
        for i in [-N,0,N]:
            for j in [-N,0,N]:
                if -156<x+i<N+156 and -156<y+j<N+156:
                    points.append(Vector((x+i,y+j)));ids.append(k)
    _,_,faces,orig,_,_=delaunay_2d_cdt(points,[],[],0,.0001)
    tris={}
    edges={}
    for face in faces:
        a,b,c=[orig[i][0] for i in face]
        x,y=(points[a]+points[b]+points[c])/3
        if not (0<=x<N and 0<=y<N):continue
        k=len(tris)
        tris[k]=[tuple(points[i]) for i in (a,b,c)]
        for u,v,t in [(a,b,c),(b,c,a),(c,a,b)]:
            edges[ids[u],ids[v]]=k,points[u],points[v],points[t]
    used=set()
    candidates=list(edges);rng.shuffle(candidates)
    for i,j in candidates:
        a,u,v,p=edges[i,j]
        b,w,_,q=edges[j,i]
        if a in used or b in used:continue
        q=q+(v-w)
        poly=[u,q,v,p]
        # Delete some diagonals, rejecting concave and needle-like pieces.
        if any((t-s).cross(r-t)<.52*(t-s).length*(r-t).length for s,t,r in zip(poly[-1:]+poly[:-1],poly,poly[1:]+poly[:1])):continue
        if rng.random()<.30:continue
        used.update((a,b))
        yield list(map(tuple,poly))
    for k,t in tris.items():
        if k not in used:yield t
def smooth(v):
    a=np.clip(v,0,1)
    return a*a*(3-2*a)
def maps():
    ps=list(shards())
    assert abs(sum(map(area,ps))-N*N)<1
    print('triangles',sum(len(p)==3 for p in ps))
    print('longest spans, mm', np.percentile([max(math.dist(a,b) for a in p for b in p)*REPEAT_MM/N for p in ps],[10,50,90]))
    print(len(ps),'fragments, equivalent square side mm 10/50/90%',np.percentile(np.sqrt(list(map(area,ps)))*REPEAT_MM/N,[10,50,90]))
    # Mean caliper width of the glazed polygon after the grout inset.
    widths=[]
    for p in ps:
        pts=np.array(p)*REPEAT_MM/N
        edges=np.roll(pts,-1,0)-pts
        normals=edges[:,[1,0]]*[-1,1]/np.linalg.norm(edges,axis=1)[:,None]
        corners=pts+np.array([np.linalg.solve(normals[[i-1,i]], [1.1,1.1]) for i in range(len(p))])
        widths.append(np.linalg.norm(np.roll(corners,-1,0)-corners,axis=1).sum()/math.pi)
    print('mean caliper width mm 10/50/90%',np.percentile(widths,[10,50,90]))
    assert 60<=np.median(widths)<=70
    d=np.full((N,N),-100.,float)
    idx=np.zeros((N,N),int)
    for h,p in enumerate(ps):
        (x0,y0),(x1,y1)=np.floor(np.min(p,axis=0)).astype(int),np.ceil(np.max(p,axis=0)).astype(int)
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
        q=np.full_like(xx,100.,float)
        for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
            e,f=u-x,v-y
            edge=(e*(yy-y)-f*(xx-x))/math.hypot(e,f)
            # Straight joints meet at a sharp corner without a widened node.
            q=np.minimum(q,edge)
        good=q>d[yy%N,xx%N]
        ix=(yy[good]%N,xx[good]%N)
        idx[ix]=h
        d[ix]=q[good]
    assert d.min()>-4
    rs=np.random.default_rng(550)
    def vary(z):return rs.uniform(-z,z,len(ps))[idx]
    mm=d*REPEAT_MM/N
    # Narrow white latex grout, hand-broken edges and slight piece tilt.
    joint=1.10
    glaze=smooth((mm-joint)/2.1+.5)
    print('grout area fraction',1-glaze.mean())
    h=smooth((mm-joint+.44)/2.1)*(.52+vary(.10))
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*N/(2*REPEAT_MM)+glaze*vary(.022)
    dy=(np.roll(h,-1,0)-np.roll(h,1,0))*N/(2*REPEAT_MM)+glaze*vary(.022)
    normal=np.stack([dx,dy,np.ones_like(h)],axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    png('normal',normal*127.5+127.5)
    for name,color,grout,noise in [('white',(239,240,239),(204,205,202),5),('blue',(49,43,107),(98,100,132),8),('azure',(91,168,185),(135,168,179),9),('porcelain',(252,252,251),(225,226,223),3)]:
        tile=np.array(color)+vary(noise)[...,None]+np.stack([vary(2),vary(2),vary(3)],axis=-1)
        mortar=np.array(grout)-3*(1-h[...,None])
        png(name,tile*glaze[...,None]+mortar*(1-glaze[...,None]))
if __name__=='__main__':maps()
