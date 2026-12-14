"""Embed the five Cycles renders in an offline comparison viewer."""
import subprocess, base64, json, os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
template=(root/'src/album.html').read_text(encoding='utf8')
token='/*INJECT_ASSETS*/{}'
assert template.count(token)==1
assets={}
gallery=root/os.getenv('GALLERY','Renders')
output=root/os.getenv('ALBUM','Higan-Atelier.html')
for key in ('Kimono','Silk','Figure','Study','Reverse'):
    b=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(gallery/(key+'.png')),
        '-frames:v','1','-c:v','libwebp','-quality','95','-compression_level','5','-threads','2','-f','webp','pipe:1'])
    assert b.startswith(b'RIFF') and b[8:12]==b'WEBP'
    assets[key]='data:image/webp;base64,'+base64.b64encode(b).decode('ascii')
    print(key,len(b),flush=True)
output.write_text(template.replace(token,json.dumps(assets,separators=(',',':'))),encoding='utf8')
print(output.name,output.stat().st_size,'bytes')

