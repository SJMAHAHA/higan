from pathlib import Path
import os,sys,time
import bpy,_cycles
from mathutils import Vector
R=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
if not args:args=['Higan-Soft.blend','full','640','4','test']
if (len(args)-1)%4 or len(args)<5:raise ValueError('Expected <blend> <camera> <width> <samples> <name> ...')
bpy.ops.wm.open_mainfile(filepath=str(R/args[0]),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sys.path.insert(0,str(R/'src'))
import look
look.apply(sc)
target=R/os.getenv('OUT','render')
target.mkdir(exist_ok=True,parents=True)

t0=time.time()
sc.render.threads_mode='FIXED';sc.render.threads=int(os.getenv('THREADS',4))
sc.cycles.use_denoising=bool(_cycles.with_openimagedenoise) and os.getenv('DENOISE','1')=='1'
if sc.cycles.use_denoising:
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    sc.cycles.denoising_prefilter='ACCURATE'
for i in range(1,len(args),4):
    cam,width,samples,out=args[i:i+4]
    sc.camera=next(o for o in sc.objects if o.get('key')==cam)
    ratio=sc.camera['aspect']
    sc.camera.data.ortho_scale=sc.camera['width']*.00125*max(1,ratio)
    if os.getenv('FRAME'):
        import math
        x,y,z,w,ratio,yaw,pitch=map(float,os.environ['FRAME'].split(','))
        tar=Vector((x-512,-z,1525-y))*.00125
        a=math.radians(yaw);b=math.radians(pitch)
        ca=sc.camera;ca.location=tar+Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*5.125
        ca.rotation_euler=(tar-ca.location).to_track_quat('-Z','Y').to_euler()
        ca.data.ortho_scale=w*.00125*max(1,ratio)
    if os.getenv('FAST'):
        sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
    sc.render.resolution_percentage=100
    sc.render.resolution_x=int(width);sc.render.resolution_y=2*int(.5+int(width)*ratio/2)
    sc.cycles.samples=int(samples)
    if int(samples)<=12:sc.cycles.use_adaptive_sampling=False
    else:
        sc.cycles.use_adaptive_sampling=True
        sc.cycles.adaptive_threshold=float(os.getenv('THRESHOLD','.018'))
    sc.render.filepath=str(target/(out+'.png'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('Done',out,round(time.time()-t0,2),flush=True)

