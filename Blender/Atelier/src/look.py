"""Apply numbered options in memory for command-line renders. No scene handlers."""
import os
import bpy

def apply(sc):
    # Slightly wider framing for prints and for motion on small screens.
    # The original camera transforms in the blend file are never written to disk.
    if os.getenv('PLATE')=='1':
        from mathutils import Vector
        for cam in sc.objects:
            if cam.type!='CAMERA' or cam.get('key') not in ('three','orbit'):
                continue
            if cam.get('key')=='three':
                cam.location+=cam.rotation_euler.to_quaternion()@Vector((14.7*.00125,0,0))
                cam['width']=1152.
            else:
                cam['width']=1186.
            cam.data.ortho_scale=cam['width']*.00125*cam['aspect']
    if os.getenv('SWITCHES'):
        ctrl=next(o for o in sc.objects if 'WARDROBE' in o.name)
        keys={int(k[:2]):k for k in ctrl.keys() if k[:2].isdigit()}
        for part in os.environ['SWITCHES'].split(','):
            if part.strip():
                i=int(part)
                ctrl[keys[i]]=True
        ctrl.update_tag()
    sc.frame_set(sc.frame_current)
    bpy.context.view_layer.update()
