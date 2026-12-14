for key,ob in cameras.items():ob['key']=key
sc['Higan']='九尾 • Higan | 柔和眼型 | Sculpted for Cycles • Blender 4.3'
bpy.context.view_layer.update()
log('objects',len(sc.objects),'vertices',sum(len(o.data.vertices) for o in sc.objects if o.type=='MESH'))
target=ROOT/os.getenv('BLEND','work/W.blend')
target.parent.mkdir(exist_ok=True,parents=True)
bpy.context.preferences.filepaths.save_version=0
sc.render.threads_mode='AUTO'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=os.getenv('PACK')=='1')
log('saved',target)

