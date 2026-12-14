"""Check the optional wardrobe and camera panel in Blender."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import Higan_Panel as panel
ctx=bpy.context
sc=ctx.scene
assert panel.valid(sc)
panel.register()
try:
    sw=sc.objects[panel.WARDROBE]
    opts=panel.numbered(sw)
    assert set(opts)==set(range(16))
    for n in (0,3,10,12,15):sw[opts[n]]=True
    panel.refresh(ctx,sw)
    assert bpy.ops.higan.restore()=={'FINISHED'}
    assert all(not sw[opts[n]] for n in range(12)) and sw[opts[12]] and not sw[opts[15]]
    sw[opts[12]]=False
    panel.refresh(ctx,sw)
    area=next(a for a in ctx.screen.areas if a.type=='VIEW_3D')
    region=next(r for r in area.regions if r.type=='WINDOW')
    with ctx.temp_override(area=area,region=region):
        for key in panel.VIEWS:
            assert bpy.ops.higan.view(view=key)=={'FINISHED'}
            assert sc.camera.get('key')==key
            assert ctx.space_data.camera==sc.camera
        bpy.ops.higan.view(view='full')
    assert len(bpy.data.shape_keys)==1
finally:panel.unregister()
print('PASS • Wardrobe, 12 cameras and clean unregistration')
