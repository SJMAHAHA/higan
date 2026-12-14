"""Create a standalone comparison viewer with lossless source images."""
import base64,json,struct,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
template=(root/'src/compare.html').read_text(encoding='utf8')
assets={}
for tag in ('Previous','Front','Oblique','Figure'):
    data=(root/'Renders'/(tag+'.png')).read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[-8:-4]==b'IEND'
    w,h=struct.unpack('>II',data[16:24])
    assets[tag]=dict(w=w,h=h,src='data:image/png;base64,'+base64.b64encode(data).decode('ascii'))
assert [(assets[k]['w'],assets[k]['h']) for k in assets]==[(1024,912),(1024,912),(896,1030),(1060,1590)]
out=root/'Higan-Relief.html'
out.write_text(template.replace('/*IMAGES*/{}',json.dumps(assets,separators=(',',':'))),encoding='utf8')
print('Viewer',out,out.stat().st_size)
