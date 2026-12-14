write(mesh.color_attributes['Ink'].data,'color',tints)
body.active_shape_key_index=0
body.show_only_shape_key=False
body['style']='Stylized adult artist doll • porcelain Édition II'
sc['Higan']='九尾 • Higan | 柔和眼型 | 成年手办 · 体态精修版 | Cycles CPU • Blender 4.3'
sc.render.filepath='//Higan-Atelier_'
ctrl.update_tag(refresh={'OBJECT'})
sc.frame_set(1)
bpy.context.view_layer.update()
log('Sculpt drivers',[(k.name,k.value) for k in mesh.shape_keys.key_blocks])
guide=R/'使用说明.md'
if guide.is_file():
    text=next(t for t in bpy.data.texts if '开始使用' in t.name)
    text.clear();text.write(guide.read_text(encoding='utf-8'));text.cursor_set(0)
bpy.context.preferences.filepaths.save_version=0
target=R/os.getenv('DEST','Higan-Atelier.blend')
assert target.parent in [R,R/'work'] and target.name!='Higan-Soft.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=os.getenv('PACK','1')=='1')
log('Saved',target)

