"""Support the fingers on the hip when the waist sash, briefs and straps are off."""
from scipy.sparse.csgraph import connected_components
# Find the continuous patch of the forearm and the fingers without putting the
# displacement on any abdominal vertices in the same spatial bounds.
xx,yy,zz=base.T
roi=(yy>551)&(yy<659)&(xx>512)
roi_ids=np.flatnonzero(roi)
pairs=edges[roi[i0]&roi[i1]]
a,b=np.searchsorted(roi_ids,pairs).T
n_patch,lab=connected_components(csr_matrix((np.ones(len(a)),(a,b)),(len(roi_ids),)*2),directed=False)
assert n_patch==2
hand_ids=roi_ids[lab==lab[np.argmax(xx[roi_ids])]]
def support(q):
    x,y,z=q.T
    thumb=S((z-55.)/26.)
    dx=-16.32+6.67*thumb
    dy=2.4-1.7*thumb
    c=S((601-x)/36.)
    curl=2.4*S((y-594.)/16.)+c*(8.86*S((y-619)/11.25)+3.39*S((y-636.)/6.))
    dz=-8.31+thumb*(-5.92-curl)
    p=S((745.-x)/125.)*S((y-551.)/17.)
    return np.column_stack([dx,dy,dz])*p[:,None]
def rest(control_curve,gain=1.):
    drv=control_curve.driver
    drv.type='SCRIPTED'
    for nm,idx in [('figure',15),('outfit',0),('waist',3),('sash',4),('briefs',6),('garters',7)]:
        v=drv.variables.new();v.name=nm;v.type='SINGLE_PROP'
        v.targets[0].id=ctrl;v.targets[0].data_path='["'+keys[idx]+'"]'
    drv.expression=f'{gain:.11f}*max(figure,min(briefs,garters,max(outfit,min(waist,sash))))'
    assert drv.is_simple_expression
key=body.shape_key_add(name='指尖随腰 · Hand rest',from_mix=False)
points=base.copy()
points[hand_ids]+=support(base[hand_ids])
write(key.data,'co',tolocal(points))
rest(key.driver_add('value'))
# The five painted fingernails, their gold flakes and the five curved accents
# are rigidly carried by the corresponding tips, in local pivot space.
moved=0
for ob in sc.objects:
    if ob.type not in ('CURVE','MESH') or 'Anatomy' not in ob.users_collection[0].name:continue
    centre=world_to_model(np.asarray([ob.matrix_world.translation[:]]))
    if not(centre[0,0]>520 and 555.<centre[0,1]<655.):continue
    move=support(centre)[0]
    step=M*move[[0,2,1]]*[1.,-1.,-1.]
    for j in range(3):rest(ob.driver_add('delta_location',j),step[j])
    moved+=1
assert moved==15
log('Nail and trim attachments',moved)

