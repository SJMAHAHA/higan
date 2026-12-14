from pathlib import Path
import bpy,sys,os,numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from surface import relief
sc=bpy.context.scene
ob=next(o for o in sc.objects if 'Seamless porcelain' in o.name)
me=ob.data
assert Path(bpy.data.filepath).name=='Surface.blend'
def read(arr,k,n,dt='f'):
    buf=np.empty(len(arr)*n,dt)
    arr.foreach_get(k,buf)
    return buf.reshape(-1,n)
def pos(co):return (co+ob.matrix_world.translation[:])[:,[0,2,1]]*[800.,-800.,-800.]+[512,1525,0]
base=pos(read(me.vertices,'co',3))
x,y,z=base.T
zone=(y>643)&(y<783)&(z>31)&(z<129)&(abs(x-495)<74)
ink=read(me.color_attributes['Ink'].data,'color',4)
pelvis=me.shape_keys.key_blocks[2]
assert 'Pelvis' in pelvis.name and not pelvis.value
lo=read(pelvis.data,'co',3)
diff,paint=relief(base[zone],ink[zone,:3].astype(float))
lo[zone]+=diff[:,[0,2,1]]*[.00125,-.00125,-.00125]
ink[zone,:3]=paint
assert np.all(np.isfinite(diff)) and ink.min()>=0 and ink.max()<=1.001
pelvis.data.foreach_set('co',lo.ravel())
me.color_attributes['Ink'].data.foreach_set('color',ink.ravel())
me.update()
ob['style']='Stylized adult artist doll • porcelain Édition III'
sc['Higan']='彼岸 • Higan | 柔和眼型 | 成年手办 · 局部精修 | Cycles CPU • Blender 4.3'
sc.render.filepath='//Higan-Relief_'
g=next(t for t in bpy.data.texts if '开始使用' in t.name)
g.clear();g.write((R/'使用说明.md').read_text(encoding='utf8'));g.cursor_set(0)
sc.frame_set(1)
bpy.context.view_layer.update()
print('Detail',len(me.vertices),'vertices;',np.sum(np.linalg.norm(diff,axis=1)>.001),'in relief')
bpy.context.preferences.filepaths.save_version=0
file=R/os.environ.get('DEST','Higan-Relief.blend')
assert file.parent in [R,R/'work'] and file.name!='Surface.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=(file.parent==R))
