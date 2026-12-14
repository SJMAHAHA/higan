"""Optional native controls for the Higan sculpture. No handlers or file access."""
bl_info = {
    "name": "彼岸 · Higan",
    "author": "Codex",
    "version": (1, 2, 0),
    "blender": (4, 3, 0),
    "location": "3D View > Sidebar > 彼岸",
    "description": "彼岸 · 分层换装、切换镜头与布景",
    "category": "3D View",
}

import bpy
from bpy.types import Operator, Panel
from bpy.props import EnumProperty

WARDROBE = '00   换装控制   |   WARDROBE'
VIEWS = {
    'portrait': '眼神', 'head': '肖像', 'shoulder': '侧脸', 'bust': '半身',
    'full': '全身', 'three': '斜侧', 'side': '右侧', 'left': '左侧',
    'back': '背面', 'waist': '腰结', 'detail': '刺绣', 'orbit': '环绕',
}


def numbered(obj):
    return {int(k[:2]): k for k in obj.keys() if k[:2].isdigit()}


def valid(scene):
    if scene is None:
        return False
    sw = scene.objects.get(WARDROBE)
    return bool(sw and set(range(15)) <= numbered(sw).keys() and '柔和眼型' in scene.get('Higan',''))


def refresh(context, *controls):
    for control in controls:
        control.update_tag(refresh={'OBJECT'})
    context.view_layer.update()
    if context.screen:
        for area in context.screen.areas:
            if area.type in {'VIEW_3D', 'PROPERTIES'}:
                area.tag_redraw()


class HIGAN_OT_restore(Operator):
    bl_idname = 'higan.restore'
    bl_label = '恢复全部衣饰'
    bl_description = '恢复服装、鞋袜和配饰。保留尾巴、台座及背景设置'
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return valid(context.scene)

    def execute(self, context):
        sw = context.scene.objects[WARDROBE]
        for n, key in numbered(sw).items():
            if 0 <= n <= 11 or n==15:
                sw[key] = False
        refresh(context, sw)
        return {'FINISHED'}


class HIGAN_OT_view(Operator):
    bl_idname = 'higan.view'
    bl_label = '切换相机'
    bl_description = '同时切换当前视图和 F12 出图机位。原有分辨率保持不变'
    bl_options = {'REGISTER', 'UNDO'}
    view: EnumProperty(items=[(k, name, '') for k, name in VIEWS.items()])

    @classmethod
    def poll(cls, context):
        return valid(context.scene)

    def execute(self, context):
        sc = context.scene
        cam = next((o for o in sc.objects if o.type == 'CAMERA' and o.get('key') == self.view), None)
        if not cam:
            self.report({'ERROR'}, '场景中找不到对应的相机')
            return {'CANCELLED'}
        sc.camera = cam
        space = context.space_data
        if space and space.type == 'VIEW_3D':
            space.camera = cam
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = 1.
            space.region_3d.view_camera_offset = (0., 0.)
        return {'FINISHED'}


class _HiganBase:
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '彼岸'

    @classmethod
    def poll(cls, context):
        return valid(context.scene)


def display_switch(layout, obj, key):
    layout.prop(obj, '["' + key + '"]', text=key[2:].strip())


class HIGAN_PT_layers(_HiganBase, Panel):
    bl_label = '衣饰'

    def draw(self, context):
        layout = self.layout
        obj = context.scene.objects[WARDROBE]
        keys = numbered(obj)
        row = layout.row(align=True)
        for key in ('portrait','head','full'):
            row.operator('higan.view', text=VIEWS[key]).view = key
        layout.separator()
        layout.operator('higan.restore', icon='LOOP_BACK')
        if 15 in keys:
            display_switch(layout, obj, keys[15])
        display_switch(layout, obj, keys[0])
        col = layout.column(align=True)
        col.enabled = not obj[keys[0]]
        for i in range(1, 5):
            display_switch(col, obj, keys[i])
        col = layout.column(align=True)
        for i in range(5, 12):
            display_switch(col, obj, keys[i])


class HIGAN_PT_views(_HiganBase, Panel):
    bl_label = '镜头与布景'
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        sc = context.scene
        sw = sc.objects[WARDROBE]
        cam = sc.camera.get('key') if sc.camera else ''
        grid = layout.grid_flow(columns=3, align=True, even_columns=True)
        for key, label in VIEWS.items():
            grid.operator('higan.view', text=label, depress=cam == key).view = key
        if cam == 'orbit':
            layout.prop(sc, 'frame_current', text='环绕帧')
        layout.separator()
        for i in (12, 13, 14):
            display_switch(layout, sw, numbered(sw)[i])


CLASSES = (HIGAN_OT_restore, HIGAN_OT_view, HIGAN_PT_layers, HIGAN_PT_views)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == '__main__':
    register()
