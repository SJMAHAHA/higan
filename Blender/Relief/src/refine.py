"""Densify a patch in the existing quad surface only. Propagate every native
relative shape and the point colour layer, leaving other vertices untouched."""
import bpy, bmesh, os
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def read(arr,k,n,dt='f'):
    buf=np.empty(len(arr)*n,dt)
    arr.foreach_get(k,buf)
    return buf.reshape(-1,n)
sc=bpy.context.scene
ob=next(o for o in sc.objects if 'Seamless porcelain' in o.name)
me=ob.data
assert ob.get('style','').endswith('II') and Path(bpy.data.filepath).name=='Higan-Atelier.blend'
def getq(co):
    return (co+ob.matrix_world.translation[:])[:,[0,2,1]]*[800.,-800.,-800.]+[512,1525,0]
def coords():
    return [read(k.data,'co',3) for k in me.shape_keys.key_blocks]+[read(me.vertices,'co',3),read(me.color_attributes['Ink'].data,'color',4)]
import sys
sys.path.insert(0,str(R/'src'))
from foundation import clean
raw=coords()
x,y,z=getq(raw[0]).T
keep=(abs(x-495)<52)&(y>662)&(y<791)&(z>26)
before=getq(raw[2])[keep]
q,ink=clean(getq(raw[0])[keep],before.copy(),raw[-1][keep,:3].astype(float))
raw[2][keep]+=(q-before)[:,[0,2,1]]*[.00125,-.00125,-.00125]
raw[-1][keep,:3]=ink
me.shape_keys.key_blocks[2].data.foreach_set('co',raw[2].ravel())
me.color_attributes['Ink'].data.foreach_set('color',raw[-1].ravel())
del raw
old=coords()
assert len(old)==7 and np.array_equal(old[0],old[5])
n=len(old[0])
x,y,z=getq(old[0]).T
u=x-(494.+.129*(y-725.)+.034*(88.-z))
v=.847*(y-723.)-.532*(z-90.)+.081*u
mask=(u/16.)**2+((v-17.)/37.)**2<1
mask&=(z>47)&(y<761)
eid=read(me.edges,'vertices',2,'i')
chosen=np.flatnonzero(mask[eid].all(axis=1))
print('Local patch',mask.sum(),len(chosen),flush=True)
bm=bmesh.new(use_operators=True)
bm.from_mesh(me,use_shape_key=False)
bm.edges.ensure_lookup_table()
print('Key layers',list(bm.verts.layers.shape.keys()),flush=True)
assert len(bm.verts.layers.shape.keys())==5
bmesh.ops.subdivide_edges(bm,edges=[bm.edges[i] for i in chosen],cuts=1,use_grid_fill=True)
# Pin down tessellation at the transition to the coarse grid, where
# collinear half-edges can otherwise generate sliver triangles on evaluation.
bm.verts.index_update()
boundary={f for v in list(bm.verts)[n:] for f in v.link_faces if len(f.verts)>4}
print('Remeshing perimeter',len(boundary),flush=True)
bm.faces.index_update()
bmesh.ops.triangulate(bm,faces=sorted(boundary,key=lambda f:f.index),ngon_method='BEAUTY')
bm.normal_update()
bm.to_mesh(me); bm.free(); me.update()
new=coords()
print('Rest and relative shape integrity',[np.max(abs(a-b[:n])) for a,b in zip(old,new)])
assert all(np.array_equal(a,b[:n]) for a,b in zip(old,new))
assert np.array_equal(new[0],new[5])
a,b=read(me.edges,'vertices',2,'i').T
subset=(a>=n)|(b>=n)
for j,k in enumerate(new):
    print('Layer',j,'range',np.round(k[n:].min(0),4),np.round(k[n:].max(0),4),'max edge', np.max(np.linalg.norm(k[a[subset]]-k[b[subset]],axis=1)))
    if j<6:assert np.max(np.linalg.norm(k[a[subset]]-k[b[subset]],axis=1))<.0025
    else:assert k[n:,3].min()>.9999
print('Topology',n,len(me.vertices),len(me.edges),len(me.polygons),flush=True)
assert np.all(np.bincount(read(me.loops,'edge_index',1,'i').ravel(),minlength=len(me.edges))==2)
assert len(me.shape_keys.animation_data.drivers)==4
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'work'/'Surface.blend'),compress=False)
