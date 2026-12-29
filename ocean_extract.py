"""Refresh from the OSM map response in ocean_raw.osm. The source URL is in ocean_data.json."""
from pathlib import Path
import math,json,xml.etree.ElementTree as ET
base=Path(__file__).parent
root=ET.parse(base/'ocean_raw.osm').getroot()
def tags(n):
 return {t.get('k'):t.get('v') for t in n.findall('tag') if t.get('k') in {'name','building','building:levels','building:part','height','roof:shape','min_height','barrier','tourism','natural','surface','bridge','man_made','highway','layer','leisure','amenity','water','landuse','species','genus','leaf_type','zoo','type','access','parking','tunnel','area','attraction','aerialway','width','oneway','lanes','intermittent','level','garden:type','place','fountain','landcover'}}
def xy(lon,lat):
 a=math.radians(40.56)
 u,v=(float(lon)+.3538811)*86072,(float(lat)-39.4566823)*111024
 return [round(u*math.cos(a)-v*math.sin(a),3),round(u*math.sin(a)+v*math.cos(a),3)]
nodes={n.get('id'):xy(n.get('lon'),n.get('lat')) for n in root.findall('node')}
def keep(x,y):return 480<x<1100 and -235<y<355
data=dict(attribution='© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright',source='https://api.openstreetmap.org/api/0.6/map?bbox=-0.3500,39.4480,-0.3420,39.4570',origin_lon_lat=[-.3538811,39.4566823],metres_per_degree=[86072,111024],bearing_x_deg=130.56,ways={},tags={},points={},point_tags={},relations={})
for w in root.findall('way'):
 id=w.get('id');arr=[nodes[n.get('ref')] for n in w.findall('nd')]
 if any(keep(x,y) for x,y in arr):data['ways'][id]=arr;data['tags'][id]=tags(w)
for n in root.findall('node'):
 id=n.get('id')
 if keep(*nodes[id]) and tags(n):
    data['points'][id]=nodes[id];data['point_tags'][id]=tags(n)
for r in root.findall('relation'):
 id=r.get('id')
 if tags(r).get('type')!='multipolygon':continue
 members=[[n.get('type'),n.get('ref'),n.get('role')] for n in r.findall('member') if n.get('ref') in data['ways']]
 if members:data['relations'][id]=dict(tags=tags(r),members=members)
(base/'ocean_data.json').write_text(json.dumps(data,ensure_ascii=False))
