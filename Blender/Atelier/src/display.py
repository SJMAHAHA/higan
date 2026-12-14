# Barefoot presentation. A shallow black and burgundy lacquer riser follows
# the two different contact heights, with a gentle 3 degree slope on top.
# It is a display accessory only, independent of body, hair and garments.
plinth=next(c for c in bpy.data.collections if 'Lacquer plinth' in c.name)
pp=next(o for o in plinth.objects if o.type=='EMPTY' and 'Pivot' in o.name)
nring=224
theta=np.arange(nring)*math.tau/nring
ca=np.cos(theta);sa=np.sin(theta)
points=[];faces=[];indices=[]
# radius offset, level below slope, material of band, slope influence
contours=[
    (-92,0.,0,1.),(-32,0.,0,1.),(-23.,0.,1,1.),(-21.7,0.,0,1.),
    (-18,0.,2,1.),(-16,0.,0,1.),(-11,0.,0,1.),
    (-7.8,.22,0,1.),(-5.,.94,1,1.),(-3.7,1.6,1,1.),
    (-1.6,3.7,0,1.),(-.4,5.4,0,1.),(0,7.1,3,1.),(0,8.4,0,1.),
    (-.7,9.45,0,1.),(-2.8,11.1,2,1.),(-3.4,12.8,0,1.),
    (-3.8,14.1,0,1.),(-3.8,15.6,3,1.),(-3.8,16.1,0,1.),
    (-3.9,20.1,0,.86),(-3.9,41.5,0,.29),(-3.9,50.7,0,0.),
    (-3.5,51.8,1,0.),(-3.5,52.8,0,0.),(-3.5,55,0,0.),
    (-2.6,56.9,2,0.),(-.6,58.,2,0.),(1.3,60.3,0,0.),
    (1.6,62.9,3,0.),(1.6,63.9,0,0.),(1.3,65.1,0,0.),
    (-.5,68.4,0,0.),(-2,70.2,0,0.),(-99,70.2,0,0.)]
for j,(radius,delta,mat,tilt) in enumerate(contours):
    xx0=454.+(158.+radius)*sa
    zz0=-24.+(230.+radius)*ca
    yy0=1447.86+delta+.053*tilt*zz0
    points.extend(np.column_stack([xx0,yy0,zz0]).tolist())
    if j+1<len(contours):
        for i in range(nring):
            a=j*nring+i;b=j*nring+(i+1)%nring
            faces.append((a,a+nring,b+nring,b));indices.append(mat)
faces.append(tuple(reversed(range(nring))))
faces.append(tuple(range(len(points)-nring,len(points))))
indices.extend([0,0])
data=bpy.data.meshes.new('根来塗 • Inlaid support')
data.from_pydata(model_to_world(np.asarray(points))-pp.matrix_world.translation[:],[],faces)
data.update()
for suffix in ('Obsidian','Gold leaf','Imperial red','Aged gold'):
    data.materials.append(next(m for m in bpy.data.materials if m.name.endswith('• '+suffix)))
data.polygons.foreach_set('material_index',np.asarray(indices,'i'))
data.polygons.foreach_set('use_smooth',np.r_[np.ones(len(indices)-2,bool),False,False])
stand=bpy.data.objects.new('足台 • Barefoot support',data)
plinth.objects.link(stand)
stand.parent=pp
stand.color=data.materials[0].diffuse_color
stand['display']='Appears with bare feet when the plinth is enabled.'
for prop in ('hide_render','hide_viewport'):
    fc=stand.driver_add(prop)
    driver=fc.driver
    driver.type='SCRIPTED'
    for name,key in [('barefoot',9),('hide_base',13)]:
        v=driver.variables.new();v.type='SINGLE_PROP';v.name=name
        v.targets[0].id=ctrl;v.targets[0].data_path='["'+keys[key]+'"]'
    master_var(driver)
    driver.expression='max(1.0 - max(barefoot, figure), hide_base)'
    assert driver.is_simple_expression
# The ankle artwork remains independent. The base is hidden with 13.
bpy.context.view_layer.update()
log('Support',stand.name,'position',pp.matrix_world.translation[:])

