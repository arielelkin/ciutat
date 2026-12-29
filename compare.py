"""Cross-check roof surfaces against the supplied, uncompressed IGN WCS raster."""
import bpy as b, math, statistics as stats, struct as s, json
from pathlib import Path
base=Path(__file__).parent
import runpy
podium=runpy.run_path(str(base/'levels.py'))['PODIUM']
result={}
db=json.loads((base/'site.json').read_text())
ways=dict(agora=37523471,palau=23433773,hemisferic=23433774,museu=23433775,umbracle=23433784,assut=738978512)
boxes={}
for key,w in ways.items():
    ring=db['ways'][str(w)]
    x,y=zip(*ring)
    boxes[key]=(min(x),max(x),min(y),max(y),ring)
def inside(x,y,p):
    return sum(1 for (u,v),(r,t) in zip(p,p[1:]+p[:1]) if (v>y)!=(t>y) and x<(r-u)*(y-v)/(t-v)+u)%2

for filename in ('campus','surface'):
    data=(base/'research'/(filename+'.tif')).read_bytes()
    d=s.unpack_from('<I',data,4)[0]
    tags={}
    for i in range(s.unpack_from('<H',data,d)[0]):
        t,k,n,v=s.unpack_from('<HHII',data,d+2+i*12)
        f={3:'H',4:'I',12:'d'}.get(k)
        if f: tags[t]=s.unpack_from('<'+str(n)+f,data,v if n*s.calcsize(f)>4 else d+10+i*12)
    assert tags[259]==(1,) and tags[258]==(16,) and tags[339]==(2,)
    nx,ny=tags[256][0],tags[257][0]
    h=s.unpack('<'+str(nx*ny)+'h',b''.join(data[x:x+y] for x,y in zip(tags[273],tags[279])))
    a=math.radians(40.56)
    b.ops.wm.open_mainfile(filepath=str(base/'ciutat.blend'))
    sc=b.context.scene
    deps=b.context.evaluated_depsgraph_get()
    records={n:[] for n in ways}
    if filename=='campus':
        records['umbracle_pool_reference']=[]
    patches={}
    for i,height in enumerate(h):
        ix,iy=i%nx,i//nx
        east=((ix+.5)*tags[33550][0]+tags[33922][3]+.3538811)*86072
        north=(-(iy+.5)*tags[33550][1]+tags[33922][4]-39.4566823)*111024
        x=east*math.cos(a)-north*math.sin(a)
        y=east*math.sin(a)+north*math.cos(a)
        if not (-374<x<556 and -155<y<251):continue
        hit,p,_,_,o,_=sc.ray_cast(deps,(x,y,180),(0,0,-1),distance=185)
        name=o.name.split('__')[0] if hit else ''
        real=height-(3 if filename=='surface' else 0)
        if filename=='surface' and hit:
            # Patch selection in survey coordinates, excluding trees.
            region=None
            if -62<x<68 and 66<y<73:region='north promenade'
            if 0<x<247 and -142<y<-134:region='southern road'
            if 288<x<323 and -110<y<-87:region='east podium'
            if -260<x<-165 and -97<y<-83:region='west esplanade'
            if -65<x<-44 and -117<y<-92:region='west Umbracle deck'
            if -65<y<64 and -135<x<-77 and 'Road deck' in o.name:region='Montolivet road'
            if 'assut__Asphalt' in o.name:region='Assut road'
            if region and 'Canopy' not in o.name and 'trunks' not in o.name:
                patches.setdefault(region,[]).append((height,p.z,p.z-real))
        # Count a missing return inside its own mapped footprint, even if a
        # lower landscape mesh or a different building is visible there.
        owners=[n for n,(x0,x1,y0,y1,ring) in boxes.items() if x0<=x<=x1 and y0<=y<=y1 and inside(x,y,ring)]
        if name in ways and name not in owners:owners.append(name)
        for obj in owners:
            model=p.z if obj==name else None
            if obj=='umbracle' and filename=='campus':
                records['umbracle_pool_reference'].append((real,model))
                if model is not None:model-=podium
            records[obj].append((real,model))
    out={}
    for name,rows in records.items():
        pairs=[(r,m) for r,m in rows if r>=5 and m is not None and m>=5]
        item=dict(total=len(rows),matched=len(pairs),
                  grid_only=sum(r>=5 and (m is None or m<5) for r,m in rows),
                  model_only=sum(r<5 and m is not None and m>=5 for r,m in rows))
        item['neither']=len(rows)-item['matched']-item['grid_only']-item['model_only']
        if pairs:
            diff=[m-r for r,m in pairs]
            q=stats.quantiles(diff,n=10,method='inclusive') if len(diff)>1 else diff*9
            item.update(max_grid_m=max(r for r,m in pairs),max_model_at_sample_m=round(max(m for r,m in pairs),1),
                        signed_p10_p50_p90_m=[round(q[k],2) for k in (0,4,8)],
                        median_absolute_m=round(stats.median(map(abs,diff)),2))
        out[name]=item
    result[filename]=out
    if patches:
        result['level_checks']={n:dict(samples=len(v),median_grid_elevation=stats.median(r for r,m,e in v),median_model_z=round(stats.median(m for r,m,e in v),2),median_signed_m=round(stats.median(e for r,m,e in v),2)) for n,v in patches.items()}
(base/'comparison.json').write_text(json.dumps(result,indent=2))
