"""Publishable assets for the hosted viewer, separate from the offline build."""
from pathlib import Path
import gzip,hashlib,json,re
src=Path(__file__).resolve().parent
root=src.parent
site=root/'dist'
site.mkdir(exist_ok=True)
assets={}
for detail,name in [('full','ciutat'),('light','ciutat-distant')]:
    content=gzip.compress((root/(name+'.glb')).read_bytes(),compresslevel=7,mtime=0)
    key=detail+'-'+hashlib.sha256(content).hexdigest()[:14]+'.bin'
    (site/key).write_bytes(content)
    assets[detail]=key
html=re.sub(r'^<script id="(?:full|light)Data".*?</script>\n','',(src/'page.html').read_text(),flags=re.M)
js=(src/'renderer.js').read_text()
a=js.index(" const packed=$(")
b=js.index(" const n=new DataView(file)",a)
js=js[:a]+""" const files="""+json.dumps(assets)+""";
 const response=await fetch(files[detail]);
 if(!response.ok)throw Error(tr('Model unavailable. Reload to try again.'));
 const file=await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
"""+js[b:]
html=html.replace('@@renderer@@',js).replace('@@locale@@',(src/'locale.js').read_text()).replace('@@app@@',(src/'app.js').read_text())
assert '@@' not in html and 'file:///' not in html
(site/'index.html').write_text(html)
(site/'hemisferic.jpg').write_bytes((src/'hemisferic.jpg').read_bytes())
for p in site.iterdir():
    if re.fullmatch(r'(?:light|full)-[a-f0-9]{14}\.bin',p.name) and p.name not in assets.values():
        p.unlink()
assert set(p.name for p in site.iterdir())=={'index.html','hemisferic.jpg',*assets.values()}, 'Build in a clean dist directory'
