"""Audit baked glTF material links and metric surface coverage, standalone Python 3."""
import json, math, struct, sys
from pathlib import Path
from statistics import median
base=Path(__file__).parent
expected={'agora':1,'hemisferic':1,'palau':1,'umbracle':2}
def measure_dome(xyz,uv,idx):
    # For each triangle construct a local orthonormal 2-D basis along
    # edge AB, then invert its triangular edge matrix to recover dUV/dXY.
    edges={}
    stretches=[]
    for j in range(0,len(idx),3):
        a,b,c=idx[j:j+3]
        ab=math.dist(xyz[a],xyz[b])
        ac=math.dist(xyz[a],xyz[c])
        bc=math.dist(xyz[b],xyz[c])
        x=(ab*ab+ac*ac-bc*bc)/(2*ab)
        h=math.sqrt(ac*ac-x*x)
        u,v=(1.75*(uv[b][i]-uv[a][i])/ab for i in [0,1])
        w,z=((1.75*(uv[c][i]-uv[a][i])-x*t)/h for i,t in enumerate([u,v]))
        # Singular values via the eigenvalues of J transpose J.
        g,q,k=u*u+v*v,w*w+z*z,u*w+v*z
        delta=math.hypot(g-q,2*k)
        hi=math.sqrt((g+q+delta)*.5)
        lo=abs(u*z-v*w)/hi
        assert lo>1e-8
        stretches.append((hi/lo,lo,hi))
        for i,k in ((a,b),(b,c),(c,a)):
            if xyz[i]>xyz[k]:i,k=k,i
            edges.setdefault((xyz[i],xyz[k]),[]).append((*uv[i],*uv[k]))
    assert all(len(e) in (1,2) for e in edges.values())
    seams=[(a,b) for (a,b),e in edges.items() if len(e)==2 and math.dist(*e)>1e-5]
    length=sum(math.dist(a,b) for a,b in seams)
    horizontal=sum(math.dist(a,b) for a,b in seams if abs(a[1]-b[1])<1e-4)
    ar,lo,hi=zip(*stretches)
    print(f'Dome {len(ar)} triangles, {len(seams)} seam edges, {length:.3f} m seams, {horizontal:.3f} m horizontal seams, scale {min(lo):.4f} to {max(hi):.4f}, anisotropy median {median(ar):.4f} max {max(ar):.4f}')
    return seams,length,horizontal,max(ar),min(lo),max(hi)
def test(model):
    raw=(base/(model+'.glb')).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    meta=json.loads(raw[20:20+n])
    def view(ix):
        v=meta['bufferViews'][ix]
        start=28+n+v.get('byteOffset',0)
        return raw[start:start+v['byteLength']]
    def accessor(ix):
        a=meta['accessors'][ix]
        v=meta['bufferViews'][a['bufferView']]
        fmt=struct.Struct('<'+{'SCALAR':'','VEC3':'3','VEC2':'2'}[a['type']]+{5126:'f',5123:'H',5125:'I'}[a['componentType']])
        data=view(a['bufferView'])
        return [fmt.unpack_from(data,a.get('byteOffset',0)+i*v.get('byteStride',fmt.size)) for i in range(a['count'])]
    def image(ref,name):
        assert ref.get('texCoord',0)==0
        img=meta['images'][meta['textures'][ref['index']]['source']]
        assert img['mimeType']=='image/png'
        assert view(img['bufferView'])==(base/('trencadis-'+name+'.png')).read_bytes(),img
    count=0
    for mesh in meta['meshes']:
        for p in mesh['primitives']:
            m=meta['materials'][p['material']]
            if not m['name'].startswith('Trencadis '):continue
            count+=1
            color=m['name'].split()[1]
            pbr=m['pbrMetallicRoughness']
            if model.endswith('distant') and not m['name'].endswith('Agora'):
                assert not pbr.get('baseColorTexture')
                continue
            assert pbr.get('baseColorFactor',[1]*4)==[1]*4
            assert not m.get('doubleSided',False),m['name']
            image(pbr['baseColorTexture'],'porcelain' if m['name'].endswith('Palau') else color)
            image(m['normalTexture'],'normal')
            xyz=accessor(p['attributes']['POSITION'])
            uv=accessor(p['attributes']['TEXCOORD_0'])
            idx=[v[0] for v in accessor(p['indices'])]
            if m['name']=='Trencadis white Hemisferic':
                seams,total,ring,ar,lo,hi=measure_dome(xyz,uv,idx)
                assert ar<1.25 and lo>.90 and hi<1.20
                # Three meridional cuts, no extra chart patches. glTF uses
                # X horizontally, Y vertically, and -Z along Blender +Y.
                assert len(seams)==96 and abs(total-72.48)<.02 and ring<.001
                joins=[math.atan2(-p[2],p[0]) for edge in seams for p in edge if math.hypot(p[0],p[2])>.01]
                assert all(abs(math.remainder(t,2*math.pi/3))<1e-4 for t in joins)
            ratios=[]
            for j in range(0,len(idx),3):
                a,c,d=idx[j:j+3]
                for i,k in ((a,c),(c,d),(d,a)):
                    f=math.dist(xyz[i],xyz[k])
                    if f<.001: continue
                    ratio=math.dist(uv[i],uv[k])*1.75/f
                    ratios.append(ratio)
            ratios.sort()
            print(m['name'],'UV metres per metre, min/5%/median/95%/max:',[round(v,3) for v in (ratios[0],ratios[len(ratios)//20],median(ratios),ratios[-len(ratios)//20],ratios[-1])])
            assert ratios[0]>.25 and ratios[-1]<2 and .85<median(ratios)<1.17
    if model.startswith('ciutat'):
        assert count==(4 if model.endswith('distant') else 5)
    else:assert count==expected[model.split('-')[0]]-(model=='umbracle-distant')
if __name__=='__main__':
    for name in expected:
        test(name)
        if name!='agora':test(name+'-distant')
    if '--assembly' in sys.argv:
        test('ciutat')
        test('ciutat-distant')
