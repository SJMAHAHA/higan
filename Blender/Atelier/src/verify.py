"""Run with blender -b file.blend --disable-autoexec --python-exit-code 1 -P src/verify.py"""
import bpy,os
sc=bpy.context.scene
v=bpy.context.view_layer
sw=next(o for o in sc.objects if 'WARDROBE' in o.name)
p={int(k[:2]):k for k in sw.keys() if k[:2].isdigit()}
def val(i,b):
    sw[p[i]]=bool(b)
    sw.update_tag(refresh={'OBJECT'})
    sc.frame_set(sc.frame_current)
    v.update()
def counts(key):
    found=[]
    for o in sc.objects:
        if 'Barefoot support' not in o.name and o.animation_data and o.animation_data.drivers:
            curve=o.animation_data.drivers[0]
            if curve.data_path not in ("hide_viewport","hide_render"):continue
            if any(t.targets[0].data_path=='["'+p[key]+'"]' for t in curve.driver.variables):
                found.append(o)
    return found
def test(key):
    obs=counts(key)
    assert obs,('No switch',key)
    for state in (True,False):
        val(key,state)
        bad=[o.name for o in obs if o.hide_render!=state or o.hide_viewport!=state]
        if bad:print('Errors',len(bad),bad[:2])
        assert not bad,(key,state)
    print(' OK',p[key],len(obs))
assert all(not sw[k] for k in p.values())
for i in range(16):test(i)
val(2,True);val(0,True);val(0,False)
assert all(o.hide_render for o in counts(2))
assert not any(o.hide_render for o in counts(1))
val(2,False)
base=next(c for c in bpy.data.collections if 'Soft Portrait' in c.name)
head=next(o for o in base.objects if 'Portrait sculpt' in o.name)
face_objects=[o for o in base.objects if o.type in ('MESH','CURVE')]
assert len(face_objects)==155
assert all(not o.hide_viewport and not o.hide_render for o in face_objects)
assert len(bpy.data.shape_keys)==1
assert all(not o.data.shape_keys for o in face_objects)
body=next(o for o in sc.objects if 'Seamless porcelain' in o.name)
ks=body.data.shape_keys
assert len(ks.key_blocks)==5 and all(fc.driver.is_valid for fc in ks.animation_data.drivers)
assert len([o for o in sc.objects if 'Portrait sculpt' in o.name])==1
assert len([o for o in sc.objects if 'Painted iris' in o.name])==2
assert not any(o.type=='EMPTY' and 'DIALS' in o.name for o in sc.objects)
assert set(p.keys())==set(range(16))
print('PASS • Single soft eye sculpt, two irises, no facial shape keys or expression selector')
print('Visible object',v.objects.active, 'Scripts permitted',bpy.context.preferences.filepaths.use_scripts_auto_execute)
print('Verts',sum(len(o.data.vertices) for o in sc.objects if o.type=='MESH'))
bad=[o.name for o in sc.objects if o.animation_data and any(not fc.driver.is_valid for fc in o.animation_data.drivers)]
print('Invalid drivers',bad[:10])
assert not bad
print('Missing libraries',len(bpy.data.libraries))
print('External assets',bpy.utils.blend_paths(absolute=True,packed=False))
print('PASS • Native wardrobe in viewport and renderer')

assert len(bpy.data.libraries)==0
assert not bpy.utils.blend_paths(absolute=True,packed=False)
assert v.objects.active==sw
assert all(not sw[k] for k in p.values())
assert len(p)==16
assert len([o for o in sc.objects if '• Silk plume' in o.name])==9
cameras={o.get('key'):o for o in sc.objects if o.type=='CAMERA'}
assert len(cameras)==12 and sc.camera==cameras['full']
ring=cameras['orbit']
locs=[]
for frame in [1,73,145,217,289]:
    sc.frame_set(frame)
    locs.append(ring.matrix_world.translation.copy())
assert (locs[-1]-locs[0]).length<1.e-5
assert min((a-b).length for a,b in zip(locs[1:],locs))>6.8
sc.frame_set(1)
assert sc.frame_start==1 and sc.frame_end==288 and sc.render.fps==24
assert sc.cycles.device=='CPU'
assert sc.render.film_transparent
for name,controller in [('01 换装 · Look',sw),('02 五官 · Face',head)]:
    sh=bpy.data.workspaces[name].screens[0]
    sp=next(a.spaces.active for a in sh.areas if a.type=='PROPERTIES')
    print('Workspace',name,'pin',sp.pin_id,'context',sp.context)
    assert sp.use_pin_id and sp.pin_id==controller
    view=next(a.spaces.active for a in sh.areas if a.type=='VIEW_3D')
    assert view.shading.color_type=='VERTEX'
    print('Scene view',view.region_3d.view_perspective,view.region_3d.view_distance)
print('Object count',len(sc.objects),'mesh count',sum(o.type=='MESH' for o in sc.objects),'curve count',sum(o.type=='CURVE' for o in sc.objects))
print('Material count',len(bpy.data.materials))
print('PASS • Single face, 9 tails, pinned workspaces, 12 cameras, closed loop and local assets')


manual=next(b for b in bpy.data.texts if '开始使用' in b.name)
assert not manual.filepath and '柔和眼型' in manual.as_string() and not manual.use_module
assert bpy.data.workspaces.get('使用说明 · Guide')
assert bpy.data.workspaces.get('环绕 · Orbit')
assert sc.render.image_settings.color_mode=='RGBA'
assert '15 素体预览' in manual.as_string()
assert bpy.data.filepath
print('PASS • Embedded guide, guide and orbit tabs, alpha output')
stand=next(o for o in sc.objects if 'Barefoot support' in o.name)
def pose(*raised):
    for i,key in p.items():sw[key]=i in raised
    sw.update_tag(refresh={'OBJECT'})
    sc.frame_set(1);v.update()
    vals=tuple(int(round(k.value)) for k in list(ks.key_blocks)[1:])
    print('LOOK',raised,'SHAPES',vals,'support',not stand.hide_render,flush=True)
    assert not body.hide_render and body.visible_get()
    assert stand.hide_render==stand.hide_viewport==(not(9 in raised or 15 in raised) or 13 in raised)
    assert all(fc.driver.is_valid for fc in ks.animation_data.drivers)
    assert all(fc.driver.is_valid for fc in stand.animation_data.drivers)
    assert len([o for o in sc.objects if not o.hide_render and 'Painted iris' in o.name])==2
    return vals
assert pose()==(0,0,0,0)
assert pose(0)==(0,0,0,0)
assert pose(0,5)==(1,0,0,0)
assert pose(0,6,7)==(0,1,0,1)
assert pose(0,5,6,7,8,9,10)==(1,1,1,1)
assert pose(15,12)==(1,1,1,1)
assert pose(15,12,13)==(1,1,1,1)
assert pose(9,13)==(0,0,0,0)
assert pose(9)==(0,0,0,0)
assert pose(1,5,7,12,15)==(1,1,1,1)
assert pose(1,5,7,12)==(1,0,0,0)
for j in range(1,13):
    assert all(t.hide_render==(j in (1,5,7,12)) for t in counts(j))
assert pose()==(0,0,0,0)
print('PASS • individual outfits, one-click preview, native fit shapes and barefoot support')
