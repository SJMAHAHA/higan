# A pinned wardrobe and face panel and independent modelling views. This stays fully
# native to the file and works with script execution switched off.
def studio_view(sp,at,rot_quat,dist):
    sp.overlay.show_overlays=False
    sp.show_region_ui=False
    sp.shading.type='SOLID'
    sp.shading.light='STUDIO'
    sp.shading.studio_light='paint.sl'
    sp.shading.color_type='VERTEX'
    sp.shading.show_specular_highlight=True
    sp.shading.show_object_outline=False
    sp.shading.background_type='VIEWPORT'
    sp.shading.background_color=(.053,.025,.044)
    sp.shading.show_cavity=True
    sp.shading.cavity_type='WORLD'
    sp.shading.cavity_ridge_factor=.42
    sp.shading.cavity_valley_factor=.74
    sp.lens=50.0;sp.clip_start=.001;sp.clip_end=120
    sp.region_3d.view_perspective='ORTHO'
    sp.region_3d.view_location=Vector(W(at))
    sp.region_3d.view_rotation=rot_quat
    sp.region_3d.view_distance=dist
def pin_to(space,controller):
    space.context='OBJECT'
    space.pin_id=controller
    space.use_pin_id=True
def edit_workspace(origin,label,controller=None):
    ws=bpy.data.workspaces.get(origin)
    if ws is None:return
    ws.name=label;ws.object_mode='OBJECT'
    for screen in ws.screens:
        for ar in screen.areas:
            sp=ar.spaces.active
            if controller and ar.type=='PROPERTIES':pin_to(sp,controller)
            if ar.type=='OUTLINER':
                sp.show_restrict_column_render=True
                sp.show_restrict_column_viewport=True
            if ar.type!='VIEW_3D':continue
            if origin=='Layout':
                studio_view(sp,(495,774,0),hero.rotation_euler.to_quaternion(),2.17)
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=-.5
            elif origin=='Modeling':
                cam_face=cameras['portrait']
                studio_view(sp,(493,212,92),cam_face.rotation_euler.to_quaternion(),.475)
                sp.use_local_camera=True;sp.camera=cam_face
            elif origin=='Animation':
                if ar.x<60:
                    studio_view(sp,(496,777,-89),orbit.rotation_euler.to_quaternion(),2.25)
                    sp.use_local_camera=True;sp.camera=orbit
                    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=17.
                else:
                    studio_view(sp,(496,777,-89),cameras['three'].rotation_euler.to_quaternion(),2.12)
                    sp.use_local_camera=True;sp.camera=cameras['three']
edit_workspace('Layout','01 换装 · Look',control)
edit_workspace('Modeling','02 五官 · Face',head)
edit_workspace('Animation','环绕 · Orbit')
def intro_text():
    guide=ROOT/'使用说明.md'
    if not guide.is_file():return
    note=bpy.data.texts.new("彼岸   ·   开始使用.txt")
    note.write(guide.read_text(encoding='utf-8'))
    note.cursor_set(0,character=0);note.use_fake_user=True
    guide_ws=bpy.data.workspaces.get('Scripting')
    if not guide_ws:return
    guide_ws.name='使用说明 · Guide'
    for screen in guide_ws.screens:
        for ar in screen.areas:
            sp=ar.spaces.active
            if ar.type=='TEXT_EDITOR':
                sp.text=note;sp.show_word_wrap=True;sp.show_line_numbers=False
                sp.show_syntax_highlight=False;sp.font_size=16;sp.top=0
            if ar.type=='VIEW_3D':
                studio_view(sp,(498,222,57),hero.rotation_euler.to_quaternion(),.54)
intro_text()
