"""Check surface integrity with all three corrective shapes and the fitted base."""
import numpy as np,bpy,time
ob=next(o for o in bpy.context.scene.objects if 'Seamless porcelain' in o.name)
me=ob.data
def read(arr,k,n,dt):
    a=np.empty(len(arr)*n,dt)
    arr.foreach_get(k,a)
    return a.reshape(-1,n)
old=read(me.vertices,'co',3,'f')
top=read(me.shape_keys.key_blocks[1].data,'co',3,'f')-old
bottom=read(me.shape_keys.key_blocks[2].data,'co',3,'f')-old
leg=read(me.shape_keys.key_blocks[3].data,'co',3,'f')-old
hand=read(me.shape_keys.key_blocks[4].data,'co',3,'f')-old
final=old+top+bottom+leg+hand
def pos(q):
    return np.round((q+ob.matrix_world.translation[:])[[0,2,1]]*np.array([800,-800,-800])+[512,1525,0],2)
q=read(me.loops,'edge_index',1,'i')[:,0]
count=np.bincount(q,minlength=len(me.edges))
print('Edges',len(count),'not closed',np.sum(count!=2))
assert np.all(count==2)
a,b=read(me.edges,'vertices',2,'i').T
def measure(q):return np.linalg.norm(q[a]-q[b],axis=-1)
r=measure(final)/(measure(old)+1e-12)
print('edge scaling',np.percentile(r,[0,.01,1,50,99,99.99,100]))
for idx in [np.argmin(r),np.argmax(r)]:
    print('edge',r[idx],pos(old[a[idx]]),pos(old[b[idx]]))
a,b,c=read(me.loop_triangles,'vertices',3,'i').T
def normal(q):
    return np.cross((q[b]-q[a])*800.,(q[c]-q[a])*800.)
an=normal(old);bn=normal(final)
cos=np.sum(an*bn,axis=-1)/(np.linalg.norm(an,axis=1)*np.linalg.norm(bn,axis=1)+1.e-16)
for dist in [.5,0,-.15]:
    print('face alignment below',dist, np.count_nonzero(cos<dist))
bad=np.where(cos<.05)[0]
if len(bad):
    for ix in bad[::len(bad)//12+1]:
        print('angle',round(cos[ix],2),pos(old[a[ix]]),pos(final[a[ix]]))
assert np.all(cos>0) and min(r)>.25 and max(r)<3.
print('minimum triangle area',np.linalg.norm(an,axis=1).min()*.5,np.linalg.norm(bn,axis=1).min()*.5)
print('Points in facial shape keys',sum(o.data.shape_keys is not None for o in bpy.context.scene.objects if o.type=='MESH' and o!=ob))

