"""Rebuild the local, self-contained campus viewer. No external dependencies."""
from pathlib import Path
import base64,gzip
src=Path(__file__).resolve().parent
root=src.parent
template=(src/'page.html').read_text()
for name in ['ciutat','ciutat-distant']:
    data=(root/(name+'.glb')).read_bytes()
    template=template.replace('@@'+name+'@@',base64.b64encode(gzip.compress(data,compresslevel=3,mtime=0)).decode())
out=root/'Valencia.html'
out.write_text(template.replace('@@renderer@@',(src/'renderer.js').read_text()).replace('@@locale@@',(src/'locale.js').read_text()).replace('@@app@@',(src/'app.js').read_text()))
print(out,out.stat().st_size)
