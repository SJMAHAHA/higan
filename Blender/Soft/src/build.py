# Higan • a sculpted nine-tailed fox / source builder for Blender 4.3
from pathlib import Path
import os,sys,time,math,random,functools
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="4"
import bpy, bmesh, numpy as np
from math import sin,cos,sqrt,pi,tau,atan2,exp,acos,radians
from mathutils import Vector, Matrix, Euler
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'work'; WORK.mkdir(exist_ok=True)
OUT=ROOT/'render'; OUT.mkdir(exist_ok=True)
START=time.time()
def log(*a):print('•• %6.2f'%(time.time()-START),*a,flush=True)
def runmod(file):
    p=ROOT/'src'/(file+'.py')
    log(file)
    exec(compile(p.read_text(),str(p),'exec'),globals())
random.seed(1225); rng=np.random.default_rng(1225)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='彼岸 • HIGAN'
sc.unit_settings.system='METRIC'
M=0.00125
V=lambda *a:np.asarray(a[0] if len(a)==1 else a,dtype=float)
X,Y,Z=np.eye(3); O=np.zeros(3)
def unit(a):return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-13)
def cross(a,b):return np.cross(a,b)
def norm(a):return np.linalg.norm(a,axis=-1)
def mix(a,b,t):return a+(b-a)*t
def sat(t):return np.clip(t,0.,1.)
def smooth(t): t=sat(t);return t*t*(3-2*t)
def bell(x):return np.exp(-x*x)
def vec3(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def lin(n,loop=False):return np.linspace(0,1,n,endpoint=not loop)
def phi(n):return tau*lin(n,True)
def rot(axis,ang):return Rotation.from_rotvec(unit(V(axis))*ang).as_matrix()
def W(p):
    q=V(p);return vec3(q[...,0]-512,-q[...,2],1525-q[...,1])*M
def B(p):
    q=V(p)/M;return vec3(q[...,0]+512,1525-q[...,2],-q[...,1])
@functools.lru_cache(None)
def hexlin(c):
    c=c.lstrip('#')
    a=V([int(c[i:i+2],16) for i in (0,2,4)])/255
    return np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
def col(c):return hexlin(c) if isinstance(c,str) else V(c)
def Cmix(a,b,t):return mix(col(a),col(b),np.asarray(t)[...,None])
def pal(ts,colors,keys=None):
    cs=[col(i) for i in colors]
    if keys is None:keys=lin(len(cs))
    return np.stack([np.interp(ts,keys,vs) for vs in zip(*cs)],axis=-1)
def spline(P,n=20,cyc=False,evalat=None,uniform=False):
    P=V(P)
    if cyc:P=np.vstack([P,P[:1]])
    t=np.arange(len(P)) if uniform else np.r_[0,np.cumsum((norm(np.diff(P[:,:3],axis=0))+.00001)**.75)]
    t=t/t[-1]
    x=lin(n,cyc) if evalat is None else evalat
    end='periodic' if cyc else 'natural'
    out=CubicSpline(t,P[:,:3],bc_type=end)(x)
    if P.shape[-1]>3:
        out=np.concatenate((out,PchipInterpolator(t,P[:,3:])(x)),axis=-1)
    return out
def keyed(pts,soft=False):
    p=V(pts)
    return CubicSpline(p[:,0],p[:,1:],bc_type='natural') if soft else PchipInterpolator(p[:,0],p[:,1:])
def profile(P,ts,soft=False):
    return keyed(P,soft)(ts)
colls={}
def group(name,parent=None,tag=None):
    if name in colls:return colls[name]
    c=bpy.data.collections.new(name);colls[name]=c
    if parent is None:sc.collection.children.link(c)
    else:
        if isinstance(parent,str): parent=colls[parent]
        parent.children.link(c)
    if tag is not None:c.color_tag='COLOR_%02d'%tag
    return c
FIG=group('01   素体   |   Figure',tag=4)
FACE=group('01.1   柔和眼型   |   Soft Portrait',FIG,4)
SKIN=group('01.2   体态   |   Anatomy',FIG,4)
HAIR=group('02   霜发   |   Silver hair',tag=5)
EARS=group('02.1   狐耳   |   Fox ears',HAIR,5)
TAIL=group('03   九尾   |   Nine plumes',tag=6)
WARD=group('04   衣装   |   Wardrobe',tag=1)
piece={}
def garment(key,name,tag=1):
    piece[key]=group('%02d   %s'%(len(piece)+1,name),WARD,tag)
garment('coat','振袖   |   Long sleeves')
garment('train','曳裾   |   Kimono train')
garment('obi','结带   |   Obi & bells',2)
garment('tab','前垂   |   Apron')
garment('top','上衣   |   Silk bodice',3)
garment('bottom','下装   |   Briefs',3)
garment('garter','吊带   |   Garters',8)
garment('hosiery','长袜   |   Stockings',8)
garment('shoes','木屐   |   Geta',8)
garment('collar','颈铃   |   Choker',2)
garment('hairpin','彼岸花   |   Kanzashi',2)
STUDIO=group('05   光影   |   Studio',tag=7)
STAGE=group('05.1   台座   |   Lacquer plinth',STUDIO,7)
LIGHT=group('05.2   灯光   |   Lights',STUDIO,7)
CAMS=group('05.3   镜头   |   Cameras',STUDIO,7)
CURRENT=FACE
def use(gr):
    global CURRENT
    CURRENT=piece.get(gr,gr)
@contextmanager
def using(gr):
    old=CURRENT;use(gr)
    try:yield
    finally:use(old)
mats={}
def matref(mat):return mats[mat] if isinstance(mat,str) else mat
def obj(name,data,gr=None):
    ob=bpy.data.objects.new(name,data);(gr or CURRENT).objects.link(ob);return ob
def sub(ob,n=1,view=None):
    if not n:return ob
    md=ob.modifiers.new('柔化 • Limit surface','SUBSURF')
    md.levels=n if view is None else view;md.render_levels=n;md.show_only_control_edges=True
    return ob
def solid(ob,w=2,offset=-1,mat=None,rim=None):
    if not w:return ob
    md=ob.modifiers.new('里衬 • Lining','SOLIDIFY')
    md.thickness=w*M;md.offset=offset
    if mat:
        ob.data.materials.append(matref(mat));md.material_offset=len(ob.data.materials)-1
    if rim:
        ob.data.materials.append(matref(rim));md.material_offset_rim=len(ob.data.materials)-1
    return ob
def bevel(ob,w=1,n=3):
    if not w:return ob
    md=ob.modifiers.new('圆角 • Rounded edges','BEVEL')
    md.width=w*M;md.segments=n;md.limit_method='ANGLE';md.angle_limit=.55
    md.harden_normals=True
    return ob
def vpaint(me,c,name='Ink'):
    at=me.color_attributes.get(name) or me.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
    c=np.asarray(c).reshape(-1,3)
    cs=np.empty((len(me.vertices),4),dtype='f');cs[:,:3]=c;cs[:,3]=1.
    at.data.foreach_set('color',cs.ravel())
    return at
def mesh(name,p,f,mat,colors=None,flip=False,sm=True,sd=0,uv=None,gr=None):
    me=bpy.data.meshes.new(name)
    p=W(p).reshape(-1,3)
    if isinstance(f,np.ndarray) and len(f) and f.ndim==2:
        f=np.ascontiguousarray(f[:,::-1] if flip else f,dtype=np.int32)
        me.vertices.add(len(p));me.vertices.foreach_set('co',p.astype('f').ravel())
        me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
        me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i'))
    else:me.from_pydata(p.tolist(),[],[tuple(reversed(i)) for i in f] if flip else f)
    me.update()
    if sm:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    if mat:me.materials.append(matref(mat))
    if colors is not None:vpaint(me,colors)
    if uv is not None:
        uvs=me.uv_layers.new(name='Loom')
        vs=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('vertex_index',vs)
        uvs.data.foreach_set('uv',np.asarray(uv,dtype='f').reshape(-1,2)[vs].ravel())
    return sub(obj(name,me,gr),sd)
@functools.lru_cache(maxsize=240)
def quads(n,m,wrap=True,loop=False):
    a=np.arange(n*m).reshape(n,m)
    b=np.roll(a,-1,axis=0)
    f=np.stack((a,b,np.roll(b,-1,axis=1),np.roll(a,-1,axis=1)),axis=-1)
    return f[:(n if loop else n-1),:(m if wrap else m-1)].reshape(-1,4)
def surf(name,P,mat,wrap=True,colors=None,flip=False,sd=0,loop=False,uv=None,gr=None):
    P=np.asarray(P)
    if colors is not None:colors=np.broadcast_to(colors,P.shape)
    return mesh(name,P,quads(*P.shape[:2],wrap,loop),mat,colors,flip,sd=sd,uv=uv,gr=gr)
def ell(name,p,r,mat,rotm=None,n=24,m=None,sd=0,colors=None):
    if np.isscalar(r):r=(r,r,r)
    if m is None:m=max(10,n//2)
    a=phi(n)[None,:];t=np.linspace(-pi*.5+.0004,pi*.5-.0004,m+1)[:,None]
    l=vec3(np.sin(a)*np.cos(t),np.sin(t),np.cos(a)*np.cos(t))*V(r)
    if rotm is not None:l=l@rotm.T
    return surf(name,l+V(p),mat,colors=colors,sd=sd)
def frame(T,ref=Z,lock=False):
    T=unit(T)
    w=unit(cross(T,ref))
    if not lock:
        if norm(w[0])<.1:w[0]=unit(cross(T[0],Y))
        for i in range(1,len(T)):
            u=w[i-1]-T[i]*np.dot(T[i],w[i-1]);w[i]=u/(np.linalg.norm(u)+1e-12)
    return w,unit(cross(w,T))
def tubepts(P,n=16,ref=Z,lock=False,cyc=False):
    T=np.roll(P[:,:3],-1,axis=0)-np.roll(P[:,:3],1,axis=0) if cyc else np.gradient(P[:,:3],axis=0)
    w,d=frame(T,ref,lock)
    if P.shape[1]>5:
        c,s=np.cos(P[:,5,None]),np.sin(P[:,5,None])
        w,d=c*w+s*d,-s*w+c*d
    a=phi(n)[None,:,None]
    return P[:,None,:3]+np.sin(a)*P[:,None,3:4]*w[:,None,:]+np.cos(a)*P[:,None,4:5 if P.shape[1]>4 else 4]*d[:,None,:] if P.shape[1]>4 else P[:,None,:3]+P[:,None,3:4]*(np.sin(a)*w[:,None,:]+np.cos(a)*d[:,None,:])
def tube(name,P,mat,n=16,m=None,ref=Z,lock=False,sd=1,colors=None,cyc=False):
    P=V(P)
    if m is not None:P=spline(P,m,cyc)
    return surf(name,tubepts(P,n,ref,lock,cyc),mat,colors=colors,sd=sd,loop=cyc)
class Lines:
    def __init__(self,name,mat,res=2,gr=None,shadow=True):
        cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D'
        cu.resolution_u=1;cu.bevel_resolution=res;cu.bevel_depth=M;cu.use_fill_caps=True
        cu.materials.append(matref(mat));self.ob=obj(name,cu,gr);self.ob.visible_shadow=shadow
        self.cu=cu
    def add(self,p,r=1,cyc=False,s=0):
        p=V(p)
        if p.shape[-1]==3:
            p=np.c_[p,np.broadcast_to(r,len(p))]
        if s:p=spline(p,s,cyc)
        co=W(p[:,:3]);sp=self.cu.splines.new('POLY');sp.points.add(len(p)-1)
        sp.points.foreach_set('co',np.c_[co,np.ones(len(p))].astype('f').ravel())
        sp.points.foreach_set('radius',np.maximum(.002,p[:,3]).astype('f'))
        sp.use_cyclic_u=cyc
        return self
def line(name,p,r,mat,cyc=False,s=0,res=2,shadow=True):
    return Lines(name,mat,res,shadow=shadow).add(p,r,cyc,s).ob
def tor(name,c,a,b,r,mat,n=48):
    t=phi(n)[:,None];return line(name,V(c)+np.cos(t)*V(a)+np.sin(t)*V(b),r,mat,True)
def flatfield(P):return unit(cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
class Batch:
    def __init__(self):self.parts=[];self.faces=[];self.count=0;self.colors=[]
    def add(self,P,C=None,wrap=True,flip=False,loop=False):
        f=quads(*P.shape[:2],wrap,loop)+self.count
        self.faces.append(f[:,::-1] if flip else f)
        self.parts.append(P.reshape(-1,3));self.count+=P.size//3
        if C is not None:self.colors.append(np.broadcast_to(C,P.shape).reshape(-1,3))
    def finish(self,name,mat,sd=0,gr=None):
        if not self.parts:return
        return mesh(name,np.vstack(self.parts),np.vstack(self.faces),mat,np.vstack(self.colors) if self.colors else None,sd=sd,gr=gr)
def cball(batch,c,r,C=None,n=12,basis=None):
    a=phi(n)[None,:];t=np.linspace(-1.57055,1.57055,n//2+1)[:,None]
    l=vec3(np.sin(a)*np.cos(t),np.sin(t),np.cos(a)*np.cos(t))*V(r)
    batch.add(l+V(c) if basis is None else l@basis.T+V(c),C)
settings=os.getenv('PARTS','face hair body garb trim embroidery ears tails plinth set controls').split()
runmod('materials')
for name in ('face','body','hair','ears','tails','ornaments','garb','trim','embroidery','plinth','set','controls'):
    if name in settings or name=='ornaments':
        runmod(name)
if 'controls' in settings:
    runmod('workspaces')
runmod('save')
