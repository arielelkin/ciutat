"""Check actual GLB metadata, triangles and projected canopy profiles. Python 3."""
import json,struct,math
from pathlib import Path
def check(name):
    data=Path(__file__).with_name(name+'.glb').read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    meta=json.loads(data[20:20+n])
    assert 'OpenStreetMap' in meta['asset']['copyright'] and 'PNOA' in meta['asset']['copyright']
    def read(i):
        a=meta['accessors'][i]
        buf=meta['bufferViews'][a['bufferView']]
        fmt=struct.Struct('<'+{5123:'H',5125:'I',5126:'3f'}[a['componentType']])
        offset=28+n+buf.get('byteOffset',0)+a.get('byteOffset',0)
        return [fmt.unpack_from(data,offset+j*buf.get('byteStride',fmt.size)) for j in range(a['count'])]
    faces=set()
    num=0
    arch={}
    smallest=math.inf
    for mesh in meta['meshes']:
        for p in mesh['primitives']:
            points=read(p['attributes']['POSITION'])
            indices=read(p['indices'])
            for j in range(0,len(indices),3):
                face=tuple(sorted(points[q[0]] for q in indices[j:j+3]))
                a,c,d=face
                x,y,z=c[0]-a[0],c[1]-a[1],c[2]-a[2]
                u,v,w=d[0]-a[0],d[1]-a[1],d[2]-a[2]
                area=.5*math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)
                smallest=min(smallest,area)
                assert area>1e-10,(name,mesh['name'],j,face)
                faces.add(face)
                num+=1
            if mesh['name']=='Ceramic' and name.startswith('umbracle'):
                for x,z,my in points:
                    if z<5 or abs(x)>136:continue
                    rib=round((x+135)/2.5)
                    arch[rib]=max(arch.get(rib,0),z)
    print(name,num,'triangles,',num-len(faces),'duplicates, credit',meta['asset']['copyright'])
    print('Minimum area',smallest)
    assert len(faces)==num
    return num,arch
if __name__=='__main__':
    a,h=check('umbracle')
    b,k=check('umbracle-distant')
    assert len(h)==len(k)==109 and max(abs(h[i]-k[i]) for i in h)<.001
    assert b<a/4 and abs(max(k.values())-18)<.01
    # Maximum midpoint envelope loss of a quadratic between two 20-step samples.
    sag=max(15.78*(2*span/20)**2/4 for span in (1,.866))
    print('Reduction %.1f%%, 109 crest heights retained. Arch interpolation error ≤ %.4f m, %.3f pixels at 600 m, 1080p and a 60-degree vertical FOV.'%(100*(1-b/a),sag,sag*540/600/math.tan(math.pi/6)))
    near,_=check('museu')
    far,_=check('museu-distant')
    assert far<near*.25
    print('Museu distant reduction %.1f%%' % (100*(1-far/near)))
