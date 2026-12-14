"""Compare the newest doll to the source project in unmodified world coordinates."""
import os,bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(arr,key,n):
    buf=np.empty(len(arr)*n,'f')
    arr.foreach_get(key,buf)
    return buf.reshape(-1,n)
def layers(filepath):
    bpy.ops.wm.open_mainfile(filepath=str(filepath),load_ui=False,use_scripts=False)
    ob=next(o for o in bpy.context.scene.objects if 'Seamless porcelain' in o.name)
    me=ob.data
    return np.array(ob.matrix_world),[read(k.data,'co',3) for k in me.shape_keys.key_blocks]+[read(me.color_attributes['Ink'].data,'color',4)]
matrix,src=layers(root/os.getenv('ORIGINAL','../Atelier/Higan-Atelier.blend'))
m2,dst=layers(root/'Higan-Relief.blend')
assert np.array_equal(matrix,m2)
n=len(src[0])
assert len(dst[0])>n
for idx in [0,1,3,4]:
    assert np.array_equal(src[idx],dst[idx][:n])
def coords(v):
    return (v+matrix[:3,3])[:,[0,2,1]]*[800,-800,-800]+[512,1525,0]
def area(v):
    x,y,z=coords(v).T
    return (abs(x-495)<74)&(y>643)&(y<791)&(z>25)&(z<129)
assert area(dst[0][n:]).all()
affected=np.any(src[2]!=dst[2][:n],axis=1)
paint=np.any(src[5]!=dst[5][:n],axis=1)
assert not np.any((affected|paint)&~area(src[0]))
distance=1000*np.linalg.norm(src[2]-dst[2][:n],axis=1)
print('Vertex count',n,'to',len(dst[0]),'original moved with pelvis key',affected.sum(),'painted',paint.sum(),'peak change (mm)',distance.max())
assert affected.sum()>1000 and paint.sum()>1000 and 1<distance.max()<10
print('PASS • Existing rest, upper, leg and hand coordinates identical. All edits within the local field.')
