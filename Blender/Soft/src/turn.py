"""Cycles CPU turntable. Run from the project root, with Blender or a bpy environment."""
import sys,time,os,math,struct,hashlib,json
from pathlib import Path
import bpy,_cycles
from mathutils import Vector
t0=time.monotonic()
ROOT=Path(__file__).resolve().parent.parent
name=os.getenv("BLEND","Higan-Soft.blend")
bpy.ops.wm.open_mainfile(filepath=str(ROOT/name),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sys.path.insert(0,str(ROOT/'src'))
import look
look.apply(sc)
study=os.getenv('STUDY','0')=='1'
which='portrait' if study else 'orbit'
sc.camera=next(o for o in sc.objects if o.get('key')==which)
length=192 if study else sc.frame_end
def place_closeup(frame):
    # A slow arc around the orbit of the eyes, breathing out to a wider view
    # of both ears before returning to the exact starting position.
    t=math.tau*(frame-1)/length
    opening=.5-.5*math.cos(t)
    yaw=math.radians(4.+27.*math.sin(t))
    pitch=math.radians(3.70+1.85*math.sin(2*t-.30))
    target=Vector((494.-512.,-(93.-32.*opening),1525.-(214.-12.*opening)))*.00125
    direction=Vector((math.sin(yaw)*math.cos(pitch),-math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    cam=sc.camera
    cam.location=target+direction*5.125
    cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=(277.+110.*opening)*.00125*1.25
sc.render.use_persistent_data=True
sc.render.threads_mode='FIXED';sc.render.threads=int(os.getenv('THREADS',4))
sc.render.resolution_percentage=100
width=int(os.getenv('TURNTABLE_WIDTH',1080))
sc.render.resolution_x=width
sc.render.resolution_y=round(width*(1.25 if study else 1.5))
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.image_settings.compression=15
sc.cycles.device='CPU';sc.cycles.samples=int(os.getenv('TURNTABLE_SAMPLES',32 if study else 24))
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=bool(_cycles.with_openimagedenoise)
sc.cycles.use_adaptive_sampling=False;sc.cycles.use_animated_seed=False;sc.cycles.seed=917
if sc.cycles.use_denoising:
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    sc.cycles.denoising_prefilter='ACCURATE'
out=ROOT/os.getenv('TURNTABLE_DIR','work/study' if study else 'work/orbit')
out.mkdir(exist_ok=True,parents=True)
# Per-frame completion records make a stopped render safe to resume. A new
# camera resolution, wardrobe, file revision or sample count invalidates them.
hash_id=hashlib.sha256()
with (ROOT/name).open('rb') as blendfile:
    for chunk in iter(lambda:blendfile.read(2**20),b''):hash_id.update(chunk)
recipe=dict(file=hash_id.hexdigest(),width=width,height=sc.render.resolution_y,
    samples=sc.cycles.samples,oidn=sc.cycles.use_denoising,
    layers=os.getenv('SWITCHES',''),
    framing=os.getenv('PLATE','0'),camera=which,frames=length,
    program=hashlib.sha256(Path(__file__).read_bytes()+Path(look.__file__).read_bytes()).hexdigest(),
    version=bpy.app.version_string)
tag=hashlib.sha256(json.dumps(recipe,sort_keys=True).encode()).hexdigest()
stamp=out/'.frames'
stamp.mkdir(exist_ok=True)
def complete(file):
    sig=stamp/(file.stem+'.sha')
    if not sig.exists() or sig.read_text()!=tag:return False
    if not file.exists() or file.stat().st_size<44:return False
    with file.open('rb') as stream:
        data=stream.read(24)
        if data[:8]!=bytes.fromhex('89504e470d0a1a0a'):return False
        if struct.unpack('>II',data[16:])!=(width,sc.render.resolution_y):return False
        stream.seek(-8,2)
        return stream.read(4)==b'IEND'
frames=list(range(1,length+1))
if os.getenv('FRAMES'):frames=[int(n) for n in os.environ['FRAMES'].split(',')]
if os.getenv('FIRST'):frames=[n for n in frames if n>=int(os.environ['FIRST'])]
if os.getenv('LAST'):frames=[n for n in frames if n<=int(os.environ['LAST'])]
for i in frames:
    file=out/f'{i:04d}.png'
    if not os.getenv('FORCE') and complete(file):continue
    sc.frame_set(i)
    if study:place_closeup(i)
    bpy.context.view_layer.update()
    sc.render.filepath=str(file)
    started=time.monotonic()
    bpy.ops.render.render(write_still=True)
    (stamp/(file.stem+'.sha')).write_text(tag)
    print('FRAME',i,'camera',tuple(round(float(c),3) for c in sc.camera.matrix_world.translation),'seconds',round(time.monotonic()-started,2),'total',round(time.monotonic()-t0,2),flush=True)

