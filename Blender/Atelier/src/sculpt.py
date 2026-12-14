"""HIGAN, second edition. Sculpt an adult porcelain figure in a separate project.
The local base of the original wardrobe and the painted face are kept intact.
Coordinates in this script are lateral, down and forward, in 1.25 mm units.
"""
import bpy, numpy as np, time, os, sys, math
from pathlib import Path
from mathutils import Vector
from scipy.sparse import csr_matrix
R=Path(__file__).resolve().parents[1]
T=time.monotonic()
def log(*args):print('MODEL %.2fs'%(time.monotonic()-T),*args,flush=True)
sc=bpy.context.scene
assert Path(bpy.data.filepath).name=='Density.blend'
M=.00125
body=next(o for o in sc.objects if 'Seamless porcelain' in o.name)
mesh=body.data
assert not mesh.shape_keys
ctrl=next(o for o in sc.objects if 'WARDROBE' in o.name)
keys={int(k[:2]):k for k in ctrl.keys() if k[:2].isdigit()}
assert set(keys)==set(range(15)) and not any(ctrl[k] for k in keys.values())
# Convenience switch. Preserve all individual wardrobe choices on exit.
keys[15]='15  素体预览（保留发簪）'
ctrl[keys[15]]=False
ctrl.id_properties_ui(keys[15]).update(description='暂时收起外衣、内搭、鞋袜和颈饰。取消后返回之前的搭配。',default=False)
def master_var(driver):
    v=driver.variables.new();v.name='figure';v.type='SINGLE_PROP'
    v.targets[0].id=ctrl;v.targets[0].data_path='["'+keys[15]+'"]'
ward=next(c for c in bpy.data.collections if 'Wardrobe' in c.name)
controlled=0
for group in ward.children:
    if not 1<=int(group.name[:2])<=10:continue
    for ob in group.all_objects:
        if ob.type not in ('MESH','CURVE'):continue
        controlled+=1
        for curve in ob.animation_data.drivers:
            if curve.data_path in ('hide_render','hide_viewport'):
                assert curve.driver.type=='MAX'
                master_var(curve.driver)
log('Native figure toggle',controlled)
def read(data,key,n,dtype='f'):
    a=np.empty(len(data)*n,dtype=dtype)
    data.foreach_get(key,a)
    return a.reshape(-1,n)
def write(data,key,arr):
    data.foreach_set(key,np.ascontiguousarray(arr,dtype='f').reshape(-1))
def model_to_world(q):
    return (q[:,[0,2,1]]*np.array([1.,-1.,-1.])+[-512,0,1525])*M
def world_to_model(q):
    return q[:,[0,2,1]] * (np.array([1.,-1.,-1.])/M)+[512.,1525.,0.]
def tolocal(q):return model_to_world(q)-body.matrix_world.translation[:]
def f(t):return np.clip(t,0.,1.)
def S(t):t=f(t);return t*t*(3.-2.*t)
def G(t):return np.exp(-np.minimum(t*t,84.))
def cmix(a,b,w):
    return a+(b-a)*np.asarray(w).reshape(-1,1)
def col(h):
    a=np.array([int(h[j:j+2],16) for j in (0,2,4)])/255.
    return np.power((a+.055)/1.055,2.4)
def native_drive(owner,prop,key,reverse=False):
    # No handlers. These native drivers work with automated scripts disabled.
    curve=owner.driver_add(prop)
    driver=curve.driver
    driver.type='MAX'
    v=driver.variables.new()
    v.type='SINGLE_PROP'
    v.targets[0].id=ctrl
    v.targets[0].data_path='["'+keys[key]+'"]'
    master_var(driver)
    if reverse:
        curve.modifiers.clear()
        gen=curve.modifiers.new(type='GENERATOR')
        gen.poly_order=1;gen.coefficients=(1.,-1.)
    return curve
start=read(mesh.vertices,'co',3)
base=world_to_model(start+body.matrix_world.translation[:])
tints=read(mesh.color_attributes['Ink'].data,'color',4)
edges=read(mesh.edges,'vertices',2,'i')
i0,i1=edges.T
n=len(base)
log('Working vertices',n,'edges',len(edges))
def relax(param,weights,iterations):
    # Laplace relax on just the selected part, with a stationary surround.
    ids=np.where(weights>1e-5)[0]
    active=weights>1e-5
    pairs=edges[active[i0]|active[i1]]
    if not len(pairs):return param
    pool,inv=np.unique(pairs.reshape(-1),return_inverse=True)
    a,b=inv.reshape(-1,2).T
    wh=weights[pool]
    rows=np.r_[a,b]
    cols=np.r_[b,a]
    amount=wh/np.maximum(1,np.bincount(rows,minlength=len(pool)))
    adj=csr_matrix((np.r_[amount[rows],1-wh],(np.r_[rows,np.arange(len(pool))],np.r_[cols,np.arange(len(pool))])),shape=(len(pool),len(pool)))
    p=param[pool]
    for _ in range(iterations):p=adj@p
    param[pool]=p
    return param
def write_key(name,index,arr):
    k=body.shape_key_add(name=name,from_mix=False)
    write(k.data,'co',tolocal(arr))
    k.slider_min=0.;k.slider_max=1.
    native_drive(k,'value',index)
    diff=np.linalg.norm(arr-base,axis=1)
    log(name,'affected',np.sum(diff>.01),'max displacement',round(diff.max(),3))
    return k
# Neutral polish to the shoulder transition and the high-density zones.
x,y,z=base.T
d=np.abs(x-522.)
s=np.sign(x-522.)
r=G((d-82)/37)*G((y-437-9.7*s)/37)*S((z-145)/20)
r+=G((x-496)/31)*G((y-728)/50)*S((z-44)/25)
r+=G((x-490)/16)*G((y-592)/24)*S((z-65)/20)
r+=G((y-349)/26)*G((d-107)/34)*S((z+10)/79)*S((138-z)/39)
base=relax(base,np.minimum(.58,.83*r),6)
write(mesh.vertices,'co',tolocal(base))
mesh.update()
keybase=body.shape_key_add(name='贴合衣装 · Fitted',from_mix=False)
# Upper body. Redistribute volume downwards with a continuous deformation,
# then soften the root of the upper pole and the axillary transition.
upper=base.copy()
select=(y>265)&(y<573)&(x>350)&(x<679)&(z>-72)
u=base[select]
x,y,z=u.T
d=np.abs(x-522.)
s=np.tanh((x-522.)/12.)
h=y-411.-9.7*s
chest=S((z-62)/75)*S((y-310)/64)*S((521-y)/40)*S((164-d)/33)
# Separate the supporting hand, which crosses in front of the raised arm.
hand=1-S((407-x)/26)*S((z-85)/43)*S((393-y)/49)
hand*=1-S((348-y)/18)*S((z-111)/32)
chest*=hand
dx=chest*s*(4.3*G((d-28)/64)*G((h-15)/60)+1.8*G((d-68)/73)*G((h-28)/35)
             -3.8*G((d-119)/35)*G((h+36)/42))
dy=chest*(12.3*G((h-2)/80)+6.9*G((h+50)/43)+3.6*G((h-56)/40))*(.67+.33*S(d/36))
dz=chest*(-18.7*G((h+43)/40)-5.25*G((h+2)/45)+2.5*G((h-42)/29)
          -9.8*G(d/20)*G((h+5)/53))
# Smooth the original hemispherical volume into a softly rising breast root.
slope=G((h+63)/33)*S((z-42)/56)*S((y-308)/45)*hand
dz-=slope*(7.3*G((d-65)/72)+1.85*G(d/30))
dy+=1.65*slope
# Clavicles have a curved course. They terminate below the acromion.
front=S((z-20)/48)*S((116-z)/24)*S((y-283)/26)*S((389-y)/34)*hand
dx0=x-516.
dist=np.abs(dx0)
clav=y-(337.5-.16*dist-2.7*np.sin(dist/22.)+dx0*.014)
dz+=front*((1.94*G(clav/3.3)-1.3*G((clav+5.3)/5.6))*G((dist-48)/46.)
     -2.0*G(dx0/11.)*G((y-331.)/6.)+1.34*G((dist-19)/5.)*G((y-305.)/18.))
# Soft anterior deltoid / pectoral fold beside the armpit.
ax=G((d-108)/31)*G((y-369.)/32.)*S((z-2.)/52.)*S((126.-z)/38.)*hand
dz+=ax*(3.8*G((d-114+.31*(y-365))/15.)-1.8*G((d-101+.34*(y-365))/6.5))
dx+=ax*s*1.4
# The lower rib cage flows into the waist. The centre of the abdomen follows
# the changing centre line of the model, not the centre of the camera.
mid=x-(505.-.293*(y-513.))
rib=(S((z-21)/52)*S((129-z)/26)*S((y-458)/41)*S((569-y)/36))
arch=(y-504.-.38*np.abs(mid))
dz+=rib*(2.05*G(arch/12.)*G((abs(mid)-43.)/29.)-1.35*G((arch-14.)/8.)*G((abs(mid)-44.)/26.)-1.15*G(mid/7.))
back=G((y-412)/81)*S((-z-5)/31)
dz+=back*(2.2*G((x-517)/8.2)-1.9*G((np.abs(x-517)-52)/18)*G((y-384)/39))
taper=S((y-265.)/26)*S((573.-y)/27)*S((x-350)/29)*S((679.-x)/24)*S((z+72)/22)
upper[select]+=np.stack([dx,dy,dz],axis=1)*taper[:,None]
# Use tangent-space distance on the bent surface to keep the painted areas round.
x,y,z=base.T
r=(G((y-352)/31.)*G((abs(x-522)-69)/63.)*S((z-39)/44)*S((161-z)/39))
r*=S((x-373)/43)*S((667-x)/35)
upper=relax(upper,.68*r,91)
r=G((y-383)/39.)*G((abs(x-519)-107.)/22.)*S((z+10)/40.)*S((108-z)/30.)
upper=relax(upper,.56*r,46)
r=G((y-426)/48.)*G((x-522.)/15.)*S((z-79)/38)
upper=relax(upper,.52*r,20)
# Add relief and hand-painted colour directly to the continuous skin.
# A shallow dome, softened edge and a round bevel at the apex avoid decals.
for side in (-1,1):
    px=522.+side*(67.1+(18.2 if side<0 else 17.1))
    py=411.+side*9.7+(26.0 if side<0 else 25.0)
    select=(abs(x-px)<47.)&(abs(y-py)<46.)&(z>135)
    h=base[select]
    us=upper[select].copy()
    a=(h[:,0]-px)*side
    b=h[:,1]-py
    proj=G(a/29.)*G(b/29.)*S((h[:,2]-140)/31.)*S((46.-abs(a))/17.)*S((45.-abs(b))/15.)
    us[:,1]-=5.2*proj
    us[:,2]+=2.8*proj
    us[:,0]+=side*1.0*proj
    # Normal/tangent frame measured from a weighted local plane at the apex.
    close=(a*a+b*b)<13.5**2
    ca=np.stack((a[close],b[close],np.ones(close.sum())),axis=1)
    mat=np.linalg.lstsq(ca,us[close],rcond=None)[0]
    normal=np.cross(mat[0],mat[1])*side
    normal/=np.linalg.norm(normal)
    ex=mat[0]/np.linalg.norm(mat[0])
    ey=np.cross(normal,ex)*side
    p=(us-mat[2])@ex
    q=(us-mat[2])@ey
    # Hand painted, with a controlled, very slight variation at the outer edge.
    theta=np.arctan2(q,p)
    dist=np.hypot(p,q*1.045)
    small=dist*(1.+.017*np.cos(3*theta+.3)+.008*np.sin(4*theta))
    dista=dist/(1.+.019*np.sin(3*theta+side*.65)+.016*np.cos(5*theta)+.008*np.cos(9*theta-.4))
    edge=15.2 if side<0 else 15.65
    saf=S((h[:,2]-136.)/26.)*S((44.-dist)/15.)
    relief=1.51*G(dist/14.7)+.46*G((dista-edge*.52)/5.8)-.15*G((dista-edge)/2.5)
    relief+=2.56*S((4.88-small)/2.86)+.54*G(small/2.75)-.29*G((small-4.65)/.99)
    relief-=.11*G(small/.87)
    us+=normal[None,:]*(relief*saf)[:,None]
    upper[select]=us
    ink=tints[select,:3]
    ink=cmix(ink,col('e4787b'),.29*G(dist/19.)*saf)
    ink=cmix(ink,col('e58381'),(.615*S((edge+2.4-dista)/5.8)+.113*G(dist/10))*saf)
    ink=cmix(ink,col('c76066'),(.43*G((small-4.1)/1.65)+.555*S((4.28-small)/2.48))*saf)
    ink=cmix(ink,col('ffafa0'),(.17*G((p+1.1)/1.95)*G((q+1.45)/1.16))*saf)
    tints[select,:3]=ink
    log('Local frame',side,np.round(normal,3),'sculpt centre',np.round(us[np.argmin(small)],2))
# A subtle natural falloff in the clavicles and at the underside.
u0=(x>371)&(x<662)&(y>298)&(y<524)&(z>39)
x1,y1,z1=base[u0].T
d1=np.abs(x1-520)
flush=(.085*G((d1-62)/47)*G((y1-484-10.*np.tanh((x1-522)/20))/12.)*G((z1-101)/43.)
      +.07*G((y1-327+.22*d1)/6.8)*G((d1-43)/36.)*G((z1-65)/26.))
tints[u0,:3]=cmix(tints[u0,:3],col('d6736f'),flush)
upperkey=write_key('05 自然轮廓 · Upper',5,upper)
log('Finished upper surface')

