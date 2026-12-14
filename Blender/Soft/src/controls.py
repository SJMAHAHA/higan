# The wardrobe consists of normal editable meshes and curves. Drivers read only
# switch properties. They need no handler, add-on, script permission or local file.
CONTROLS=group('00   换装控制  |  Controls',tag=3)
bpy.context.view_layer.update()
allgeom=[o for o in sc.objects if o.type in ('MESH','CURVE')]
def ctrlobj(label,center,parent,coll,scale=.039):
    ob=obj(label,None,coll)
    ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=scale
    ob.location=Vector(W(center))-(parent.matrix_world.translation if parent else Vector((0,0,0)))
    if parent is not None:ob.parent=parent
    return ob
control=ctrlobj('00   换装控制   |   WARDROBE',(492,1517.73,-50),None,CONTROLS,.14)
control.color=(.89,.17,.27,1.)
bpy.context.view_layer.update()
pivots={}
labels={}
def prop(key,label,desc):
    labels[key]=label
    control[label]=False
    control.id_properties_ui(label).update(description=desc,default=False)
def pivot(group,label,center):
    pivots[group]=ctrlobj(label,center,control,group,.028)
    pivots[group].hide_select=False
    return pivots[group]
prop('outer','00  收起整套外衣','同时收起振袖、曳裾、腰封及前垂。单件设置保持不变。 • Hide all four outer layers')
parts=[
 ('coat','01  隐藏振袖',(515,421,19),'Long sleeves, arm knots and hanging cuffs'),
 ('train','02  隐藏曳裾',(489,563,7),'Split kimono train and lining'),
 ('obi','03  隐藏腰封和铃铛',(497,530,13),'Woven obi, bow, bells and tassels'),
 ('tab','04  隐藏前垂和长缎带',(492,568,89),'Front apron, silk sash and pendant'),
 ('top','05  隐藏上衣',(514,436,46),'Ruby silk bodice'),
 ('bottom','06  隐藏下装',(489,584,13),'Brocade foundation and waist trim'),
 ('garter','07  隐藏吊带',(497,627,65),'Suspender ribbons and clasps'),
 ('hosiery','08  隐藏长袜',(489,806,39),'Stockings and toe welts'),
 ('shoes','09  隐藏木屐',(463,1517,26),'Platform sandals and ankle clasps'),
 ('collar','10  隐藏颈铃',(510,299,31),'Brocade neckpiece and bell'),
 ('hairpin','11  隐藏彼岸花发簪',(569,124,92),'Spider lily, comb, ear bell and pendants')]
for key,label,center,en in parts:
    prop(key,label,'勾选后在视图和成图中一起隐藏。 • Hide '+en)
    pivot(piece[key],'◇  '+piece[key].name.split('   |')[0]+'   |   Pivot',center)
prop('tails','12  隐藏九尾','收起全部狐尾，方便查看背面。 • Hide nine tails')
prop('base','13  隐藏台座','收起漆面台座及落花。 • Hide plinth')
prop('bg','14  透明背景','在 Cycles 输出透明底图，保留灯光。 • Transparent background')
for gr,center in [(FACE,headC),(SKIN,(490,627,4)),(HAIR,headC),(STAGE,(492,1517.73,-50))]:
    pivot(gr,'◇  '+gr.name.split('   |')[0]+'   |   Pivot',center)
for j,c in enumerate(sorted(TAIL.children,key=lambda o:o.name)):
    pivot(c,'◇  第 %02d 尾   |   Pivot'%(j+1),plumes[j][0])
bpy.context.view_layer.update()
roots={gr:pv.matrix_world.translation.copy() for gr,pv in pivots.items()}
def drive_hide(ob,keys):
    for attr in ('hide_viewport','hide_render'):
        f=ob.driver_add(attr);drv=f.driver;drv.type='MAX'
        for j,k in enumerate(keys):
            v=drv.variables.new();v.name='hide%d'%j;v.type='SINGLE_PROP'
            t=v.targets[0];t.id=control;t.data_path='["'+labels[k]+'"]'
def rebase(ob,parent,origin):
    if ob.data.users>1:ob.data=ob.data.copy()
    ob.data.transform(Matrix.Translation(-origin))
    ob.location=origin-roots[parent];ob.parent=pivots[parent]
def viewport_look(ob):
    # Average the actual dye, so that material colour mode remains light to edit.
    if not ob.data.materials:return
    tint=ob.data.materials[0].diffuse_color[:]
    if ob.type=='MESH':
        inks=ob.data.color_attributes.get('Ink')
        if inks is not None and len(inks.data):
            n=len(inks.data);cs=np.empty(n*4,dtype='f')
            inks.data.foreach_get('color',cs)
            shade=np.mean(cs.reshape(n,4)[::1+n//800],axis=0)
            tint=tuple(shade[:3])+(1.,)
            if 'Painted iris' in ob.name:tint=(*col('d98028'),1)
    ob.color=tint
map_piece={v:k for k,v in piece.items()}
for ob in allgeom:
    gr=ob.users_collection[0]
    if gr==EARS:gr=HAIR
    keys=[]
    if gr in map_piece:
        k=map_piece[gr]
        keys=[k]+(['outer'] if k in ('coat','train','obi','tab') else [])
    if gr in TAIL.children.values():keys=['tails']
    if gr==STAGE:
        if 'cyclorama' in ob.name:
            drive_hide(ob,['bg']);ob.hide_select=True
            ob.hide_set(True)
            continue
        keys=['base']
    if gr not in pivots:continue
    viewport_look(ob)
    bb=ob.bound_box
    loc=(Vector(bb[0])+Vector(bb[6]))*.5
    if ob.type=='CURVE' and ob.data.bevel_depth==0.0:loc=roots[gr]
    rebase(ob,gr,loc)
    if keys:drive_hide(ob,keys)
# All visibility switches can be driven by keyframes in the normal Blender UI.
sc.render.film_transparent=True
for c in (LIGHT,):
    for obj_ in c.objects:obj_.hide_set(True)
for camera in cameras.values():
    camera.data.display_size=.13
    camera.data.show_passepartout=True
for ob in bpy.context.selected_objects:ob.select_set(False)
bpy.context.view_layer.objects.active=control
control.select_set(True)
sc.cursor.location=(0.,0.,0.)
bpy.context.view_layer.update()
