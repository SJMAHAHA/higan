"""Check the evaluated geometry against all full-body camera frames, in pixels.
blender -b Higan-Soft.blend --disable-autoexec -t 2 --python-exit-code 1 -P src/framing.py
Uses Blender's evaluated mesh, including the cross-section of curve bevels.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import bpy
import numpy as np
from scipy.spatial import ConvexHull, QhullError

scene=bpy.context.scene
scene.frame_set(1)
if os.getenv('PLATE')=='1':
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import look
    look.apply(scene)
dg=bpy.context.evaluated_depsgraph_get()
cameras={o.get('key'):o for o in scene.objects if o.type=='CAMERA'}

def hull(points):
    if len(points)<64:
        return points
    try:
        return points[ConvexHull(points).vertices]
    except QhullError:
        return points

blocks=[]
count=0
def geom(ob):
    global count
    obj=ob.evaluated_get(dg)
    mesh=obj.to_mesh()
    try:
        raw=np.empty(len(mesh.vertices)*3,dtype='f')
        if not raw.size: return
        mesh.vertices.foreach_get('co',raw)
        loc=raw.reshape(-1,3)
        assert np.all(np.isfinite(loc)),ob.name
        count+=len(loc)
        mat=np.array(obj.matrix_world)
        for k in range(0,len(loc),200000):
            blocks.append(loc[k:k+200000]@mat[:3,:3].T+mat[:3,3])
            if sum(len(block) for block in blocks)>300000:
                blocks[:]=[hull(np.vstack(blocks))]
    finally:
        obj.to_mesh_clear()

for ob in scene.objects:
    if ob.type in {'CURVE','MESH'} and not ob.hide_render and 'cyclorama' not in ob.name:
        geom(ob)

limits=hull(np.vstack(blocks))
print('Evaluated vertices',count,'outer hull',len(limits), flush=True)

def frame(key,width,aspect):
    cam=cameras[key]
    height=round(width*aspect)
    view=np.array(cam.matrix_world.inverted())
    xy=limits@view[:2,:3].T+view[:2,3]
    xy=xy*(width/(cam['width']*.00125))
    return np.r_[xy.min(axis=0),-xy.max(axis=0)]+np.array([width,height,width,height])/2

print('Camera      Margins in pixels · left, bottom, right, top')
for key,width,aspect in [('full',2560,1.5),('three',1664,1.5),('back',1440,1.49)]:
    result=frame(key,width,aspect)
    print(key,result.round(2),flush=True)
    assert min(result)>0
shots=[]
for n in range(1,scene.frame_end+1):
    scene.frame_set(n)
    shots.append(frame('orbit',1080,1.5))
shots=np.array(shots)
print('orbit',shots.min(axis=0).round(2),'closest on frames',np.argmin(shots,axis=0)+1)
assert shots.min()>1
print('PASS • Full figure and all 288 orbit frames within the frame')
