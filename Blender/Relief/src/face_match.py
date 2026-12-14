"""Read the previously selected soft face and compare it to the sole new portrait."""
from pathlib import Path
import bpy,os
import numpy as np
root=Path(__file__).resolve().parents[1]
def extract(scene,keyword):
    bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
    collection=next(c for c in bpy.data.collections if keyword in c.name)
    result=[]
    for o in collection.objects:
        if o.type not in ('MESH','CURVE'): continue
        assert not o.hide_render and not o.hide_viewport
        m=np.array(o.matrix_world)
        if o.type=='MESH':
            data=np.empty(len(o.data.vertices)*3,'f')
            o.data.vertices.foreach_get('co',data)
            pos=data.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            c=o.data.color_attributes.get('Ink')
            ext=np.zeros(0) if c is None else np.empty(len(c.data)*4,'f')
            if c is not None: c.data.foreach_get('color',ext)
        else:
            pos=np.array([p.co.xyz[:] for s in o.data.splines for p in s.points])@m[:3,:3].T+m[:3,3]
            ext=np.array([p.radius for s in o.data.splines for p in s.points])
        result.append((o.data.materials[0].name,pos,ext))
    return sorted(result,key=lambda r:(r[0],len(r[1]),tuple(np.round(r[1].mean(axis=0),7))))
ref=extract(root/os.getenv('ORIGINAL','../Atelier/Higan-Atelier.blend'),'Soft Portrait')
new=extract(root/'Higan-Relief.blend','Soft Portrait')
assert len(ref)==len(new)==155
max_delta=max(np.max(abs(a[1]-b[1])) for a,b in zip(ref,new))
print('Face parts',len(new),'vertices & curve points',sum(len(b[1]) for b in new),'max distance',max_delta)
assert max_delta<1e-6
for a,b in zip(ref,new):
    assert a[0]==b[0] and np.allclose(a[2],b[2],atol=1e-7)
print('PASS • all selected portrait vertices, curve points, radii, materials & vertex paint match')
