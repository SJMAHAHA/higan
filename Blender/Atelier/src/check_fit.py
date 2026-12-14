"""Check local contacts from mesh triangles, not silhouette pixels."""
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
sc=bpy.context.scene
body=next(o for o in sc.objects if 'Seamless porcelain' in o.name)
ctrl=next(o for o in sc.objects if 'WARDROBE' in o.name)
k=next(p for p in ctrl.keys() if p.startswith('15'))
ctrl[k]=True;ctrl.update_tag();sc.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
ob=body.evaluated_get(dg)
me=ob.data
def read(arr,key,n,dt):
    pts=np.empty(len(arr)*n,dt)
    arr.foreach_get(key,pts)
    return pts.reshape(-1,n)
world=read(me.vertices,'co',3,'f')+ob.matrix_world.translation[:]
points=world[:,[0,2,1]]*[800,-800,-800]+[512,1525,0]
tri=read(me.loop_triangles,'vertices',3,'i')
x,y,z=points.T
roi=(y>550)&(y<662)&(x>510)
ids=np.flatnonzero(roi)
edges=read(me.edges,'vertices',2,'i')
e=edges[roi[edges].all(axis=1)]
a,b=np.searchsorted(ids,e).T
n,lab=connected_components(csr_matrix((np.ones(len(a)),(a,b)),(len(ids),)*2),directed=False)
assert n==2
arm=lab[np.argmax(x[ids])]
hand=ids[lab==arm];waist=ids[lab!=arm]
def retrieve(verts):
    mask=np.zeros(len(points),dtype=bool)
    mask[verts]=True
    chosen=tri[mask[tri].all(axis=1)]
    return BVHTree.FromPolygons(points[verts].tolist(),np.searchsorted(verts,chosen).tolist(),all_triangles=True),chosen
treeW,wfaces=retrieve(waist)
treeH,hfaces=retrieve(hand)
over=treeW.overlap(treeH)
print('Hand vs waist triangle intersections',len(over))
if over:
    print('Range of contact',points[hfaces[[j for i,j in over],0]].min(0),points[hfaces[[j for i,j in over],0]].max(0))
assert not over
for point in [(572,577,44),(545,591,74),(540,617,81),(544,634,81),(554,644,76)]:
    pts=points[hand]
    pts=pts[np.linalg.norm(pts-point,axis=1)<10.]
    result=[treeW.find_nearest(p) for p in pts]
    clearance=np.asarray([-np.dot(np.array(p)-np.array(el[0]),np.array(el[1])) for el,p in zip(result,pts)])
    assert -.1<min(clearance)*1.25<2.
    print('Tip clearance (mm)',point,round(min(clearance)*1.25,3))
for side in (-1,1):
    footprint=(y>1430)&((x-453)*side>0)
    d=(y[footprint]-1447.86-.053*z[footprint])*1.25
    print('Foot support contact mm',side,round(d.max(),3),'vertices',np.sum(d>0))
    assert 0<d.max()<4
for zone in [((y>302)&(y<502)&(z>30)&(x>360)&(x<678)), ((y>656)&(y<798)&(x>409)&(x<552))]:
    tr,mat=retrieve(np.flatnonzero(zone))
    over=tr.overlap(tr)
    bad=[(i,j) for i,j in over if i<j and set(mat[i]).isdisjoint(mat[j])]
    print('Nonadjacent self-intersections',len(bad))
    assert not bad
ctrl[k]=False;ctrl.update_tag();sc.frame_set(1)

