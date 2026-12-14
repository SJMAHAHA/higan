"""Refine the density of the source quad sculpt in a small set of local patches."""
from pathlib import Path
import os,time
import bpy,bmesh,numpy as np
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1]
T=time.monotonic()
def log(*a):print('PREP %.2fs'%(time.monotonic()-T),*a,flush=True)
body=next(o for o in bpy.context.scene.objects if 'Seamless porcelain' in o.name)
mesh=body.data
assert mesh.shape_keys is None and body.get('style','').startswith('Stylized adult')
assert Path(bpy.data.filepath).name=='Higan-Soft.blend'
log('body',body.matrix_world,body.parent.name,mesh.color_attributes.active_color.name)
assert np.allclose(np.array(body.matrix_world)[:3,:3],np.eye(3))
def position():
    pos=np.empty(len(mesh.vertices)*3,'f')
    mesh.vertices.foreach_get('co',pos)
    v=(pos.reshape(-1,3)+np.array(body.matrix_world.translation))/.00125
    return np.stack([v[:,0]+512,1525-v[:,2],-v[:,1]],axis=1)
def refine():
    # Only refine the inside of each patch. BMesh splits the adjacent faces at
    # the boundary to keep the original closed surface and its color attributes.
    x,y,z=position().T
    s=np.sign(x-522.)
    chest=((abs(x-522)-83.)/32.)**2+((y-411.-s*9.7-26.)/31.)**2
    pelvis=((x-496.)/29.)**2+((y-736.)/50.)**2
    navel=((x-490.)/11.)**2+((y-592.)/17.)**2
    mask=((chest<1)&(z>152)) | ((pelvis<1)&(z>41)) | ((navel<1)&(z>70))
    edges=np.empty(len(mesh.edges)*2,'i')
    mesh.edges.foreach_get('vertices',edges)
    ids=np.flatnonzero(mask[edges.reshape(-1,2)].all(axis=1))
    log('localized edges',len(ids))
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.edges.ensure_lookup_table()
    chosen=[bm.edges[i] for i in ids.tolist()]
    bmesh.ops.subdivide_edges(bm,edges=chosen,cuts=1,use_grid_fill=True)
    bm.normal_update()
    bm.to_mesh(mesh);bm.free();mesh.update()
    log('subdivided',len(mesh.vertices),len(mesh.polygons))
refine()
v=position()
idx=np.empty(len(mesh.loops),dtype='i')
mesh.loops.foreach_get('edge_index',idx)
t=np.bincount(idx,minlength=len(mesh.edges))
log('boundary and nonmanifold',np.count_nonzero(t!=2))
assert (t==2).all()
cols=np.empty(len(mesh.vertices)*4,dtype='f')
mesh.color_attributes['Ink'].data.foreach_get('color',cols)
assert np.min(cols.reshape(-1,4)[:,3])>.99
assert np.min(cols.reshape(-1,4)[:,0])>.1
log('unchanged vertex tint range',cols.min(),cols.max())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'Density.blend'),compress=False)
log('wrote temporary high density surface')
