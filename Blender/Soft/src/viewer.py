"""Package the single-look gallery. No external files are needed by the viewer."""
from pathlib import Path
import subprocess, base64, json, sys, os
ROOT=Path(__file__).resolve().parent.parent
gallery=ROOT/os.getenv("GALLERY","Gallery")
images_only='--stills' in sys.argv
html=ROOT/os.getenv("VIEWER","Higan-Photos.html" if images_only else "Higan-Viewer.html")
source=ROOT/'src'/'viewer.template.html'
keys='Soft Portrait Profile Bust Higan Angle Rear Cutout Layered Knot Embroidery'.split()
assets={}
def encode(data,mime):
    return 'data:'+mime+';base64,'+base64.b64encode(data).decode('ascii')
for key in keys:
    path=gallery/(key+'.png')
    data=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-frames:v','1',
        '-c:v','libwebp','-quality','92','-compression_level','5','-threads','2','-f','webp','pipe:1'])
    assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
    assets[key]=encode(data,'image/webp')
    print(key,len(data),flush=True)
if not images_only:
    for key,file in [('Orbit','Higan-360.mp4'),('Study','Higan-Gaze.mp4')]:
        assets[key]=encode((gallery/file).read_bytes(),'video/mp4')
content=source.read_text(encoding='utf-8')
token='/*INJECT_ASSETS*/{}'
assert content.count(token)==1
html.write_text(content.replace(token,json.dumps(assets,separators=(',',':'))),encoding='utf-8')
print(html.name,html.stat().st_size)
