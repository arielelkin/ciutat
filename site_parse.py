import xml.etree.ElementTree as ET,math
root=ET.parse('site.osm').getroot()
nodes={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in root.findall('node')}
tags=lambda w:{t.get('k'):t.get('v') for t in w.findall('tag')}
ways={w.get('id'):([nodes[n.get('ref')] for n in w.findall('nd') if n.get('ref') in nodes],tags(w)) for w in root.findall('way')}
def xy(p,angle=-40.56):
    lon,lat=p
    u=(lon+.3538811)*86072
    v=(lat-39.4566823)*111024
    t=math.radians(angle)
    return u*math.cos(t)+v*math.sin(t),v*math.cos(t)-u*math.sin(t)
def box(id,t=-40.56):
    x,y=zip(*(xy(p,t) for p in ways[str(id)][0]))
    return [(min(x)+max(x))/2,(min(y)+max(y))/2,max(x)-min(x),max(y)-min(y)]
import json
groups={
 'buildings':[23433773,23433774,23433775,1103649055,37523471,23433784],
 'pools':[635457983,635457984,635457985,635457986,23433772,1103935193,1103935194,143071960,143071951,143071954,143071959,143071955,143071956,1293589420,1293589421,186360895,186360898,1103649044],
 'paths':[143095175,347311167,178932087,398677916,522287711,522287713,1103649048,1103649049,143066560,1364970647,160783100,160783107,408150264,408150267,724811266,1103927480,1104028964,143076752,1364970642],
 'island':[1103649045], 'west_ring':[12164347, 98711559, 98711567, 100775034, 1552624706, 100780355, 191192197, 98711544], 'east_ring':[100780353, 314111511, 314111512, 10807827, 705811219, 1274989075, 437056166, 1157013227, 191192201, 191192192], 'east_roads':[23446725, 253851526, 469051368, 143066563, 437056169],
 'street':[12206860,12206869,12206870,12206878,12465184,14309842,39734773,98711540,98711544,100775034], 'bridge':[738981357,14309848,14362238,738981369,738981373,738978512,738978514,12164350]}
if __name__=="__main__":
 data={'attribution':'© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright','source':'https://api.openstreetmap.org/api/0.6/map?bbox=-0.3585,39.4503,-0.3450,39.4600','origin_lon_lat':[-0.3538811,39.4566823],'metres_per_degree':[86072,111024],'bearing_x_deg':130.56,'groups':groups,'ways':{}}
 for ids in groups.values():
    for w in ids:
        pts,t=ways[str(w)]
        data['ways'][w]=[[round(i,3) for i in xy(p)] for p in pts]
 data['trees']={n.get('id'):[round(u,3) for u in xy(nodes[n.get('id')])] for n in root.findall('node') if tags(n).get('natural')=='tree'}
 json.dump(data,open('site.json','w'),ensure_ascii=False,indent=1)
