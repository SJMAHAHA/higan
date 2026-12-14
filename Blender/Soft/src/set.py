use(STAGE)
# Soft horizon using an infinite ray gradient and a lighting mix
world=bpy.data.worlds.new('黄昏 • Aubergine silk')
sc.world=world;world.use_nodes=True
nodes=world.node_tree.nodes;links=world.node_tree.links
bg=nodes.get('Background');bg.inputs[0].default_value=(*col('ffe7e8'),1);bg.inputs[1].default_value=.245
def area(name,pos,aim,power,color,w,h=None,spread=180):
    d=bpy.data.lights.new(name,'AREA')
    d.energy=power;d.color=col(color)
    d.shape='DISK' if h is None else 'RECTANGLE';d.size=w*M
    if h is not None:d.size_y=h*M
    d.spread=radians(spread)
    ob=obj(name,d,LIGHT);ob.location=W(pos)
    ob.rotation_euler=(Vector(W(aim))-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
area('一 • Apricot softbox',(-325,-350,1290),(486,490,70),48,'ffe2d7',810)
area('二 • Cool fill',(1400,350,980),(522,530,50),26,'f2e9ff',815,1100)
area('三 • Pearl crown',(665,-570,15),(495,530,-40),23.6,'fff3fb',810)
area('四 • Lycoris edge',(1230,160,-650),(565,560,-30),58,'ffaca2',390,1120)
area('五 • Moon rim',(-210,270,-720),(457,590,-80),69,'e9d1ff',410,1070)
area('六 • Lantern bounce',(670,1330,1130),(517,835,34),21,'ffcbb8',640,450)
area('瞳 • Catchlight',(340,142,735),(492,241,117),2.47,'fff4de',195,91)
area('七 • Silk reflection',(168,637,996),(512,725,0),2.85,'fff1e7',136,744)
def cam(name,at,width=1000,ratio=1.5,yaw=0,pitch=3.1,roll=0):
    d=bpy.data.cameras.new(name);ob=obj(name,d,CAMS)
    d.type='ORTHO';d.ortho_scale=width*M*max(1,ratio);d.lens=62
    d.clip_start=.01;d.clip_end=60;d.passepartout_alpha=1
    a=radians(yaw);b=radians(pitch)
    loc=V(at)+V(sin(a)*cos(b),-sin(b),cos(a)*cos(b))*4100
    ob.location=W(loc)
    ob.rotation_euler=(Vector(W(at))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.rotation_euler.rotate_axis('Z',radians(roll))
    ob['target']=list(float(i) for i in at);ob['width']=float(width);ob['aspect']=float(ratio)
    return ob
cameras={}
def shot(key,*args,**kw):cameras[key]=cam(*args,**kw);return cameras[key]
hero=shot('full','01   花影   |   Portrait',(505,779,0),1118,1.5,pitch=4.95)
shot('head','02   目配せ   |   Face',(496,205,70),382,1.155,pitch=2.0)
shot('bust','03   彼岸   |   Bust',(500,305,44),600,1.20,yaw=9,pitch=4.2)
shot('side','04   紫雲   |   Right',(501,776,-76),1138,1.49,yaw=48,pitch=5.5)
shot('back','05   扇   |   Back',(500,776,-79),1140,1.49,yaw=176,pitch=4)
shot('waist','06   結   |   Obi',(500,561,70),512,1.04,pitch=4)
shot('left','07   琴   |   Left',(502,775,-75),1138,1.49,yaw=-43,pitch=5.5)
sc.camera=hero
sc.render.engine='CYCLES';sc.cycles.device='CPU'
sc.cycles.samples=128;sc.cycles.preview_samples=8;sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.transparent_max_bounces=7
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.016
sc.cycles.sample_clamp_indirect=3
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.218
sc.render.resolution_percentage=100;sc.render.resolution_x=1600;sc.render.resolution_y=2400
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.image_settings.color_depth='8';sc.render.film_transparent=False
sc.render.filepath='//Higan_'
# camera-space studio vignette
def background():
    mat=bpy.data.materials.new('暈 • Yuzen paper');mats['bg']=mat;mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    def N(t,x,y):
        nd=nt.nodes.new(t);nd.location=(x,y);return nd
    co=N('ShaderNodeTexCoord',-950,140);sep=N('ShaderNodeSeparateXYZ',-790,140);nt.links.new(co.outputs['Window'],sep.inputs[0])
    def mathnode(op,a,b=0,loc=(-600,100)):
        n=N("ShaderNodeMath",*loc);n.operation=op
        for j,i in enumerate([a,b]):
            if hasattr(i,'node'):nt.links.new(i,n.inputs[j])
            else:n.inputs[j].default_value=i
        return n.outputs[0]
    dx=mathnode('SUBTRACT',sep.outputs[0],.486,(-600,220));dy=mathnode('SUBTRACT',sep.outputs[1],.61,(-600,-70))
    dx2=mathnode('MULTIPLY',dx,dx,(-420,210));dy2=mathnode('MULTIPLY',dy,dy,(-420,-60))
    dy2=mathnode('MULTIPLY',dy2,1.35,(-245,-65))
    r=mathnode('ADD',dx2,dy2,(-60,190))
    no=N('ShaderNodeTexNoise',-414,-420);nt.links.new(co.outputs['Window'],no.inputs['Vector'])
    no.inputs['Scale'].default_value=5.175;no.inputs['Detail'].default_value=3.;no.inputs['Roughness'].default_value=.6
    w=mathnode('MULTIPLY',no.outputs[0],.065,(-60,-80));r=mathnode('ADD',r,w,(110,133))
    ramp=N('ShaderNodeValToRGB',301,170)
    rn=ramp.color_ramp;rn.elements.remove(rn.elements[-1]);rn.interpolation='B_SPLINE'
    for j,(pos,c) in enumerate([(0.,'ffdfc9'),(.112,'dfb2b4'),(.19,'a97b86'),(.255,'6d495b'),(.355,'392235'),(.45,'1f1421'),(.61,'51202e'),(1.,'69313c')]):
        e=rn.elements.new(pos) if j else rn.elements[0];e.position=pos;e.color=(*col(c),1)
    nt.links.new(r,ramp.inputs['Fac'])
    e=N('ShaderNodeEmission',610,190);nt.links.new(ramp.outputs[0],e.inputs[0]);e.inputs[1].default_value=.87
    out=N('ShaderNodeOutputMaterial',836,180);nt.links.new(e.outputs[0],out.inputs[0])
    # sphere around the studio seen only by the camera
    ob=ell('霞 • Paper cyclorama',(512,732,0),6900,'bg',n=32)
    ob.visible_shadow=ob.visible_diffuse=ob.visible_glossy=ob.visible_transmission=ob.visible_volume_scatter=False
    ob.display_type='WIRE'
background()


# Optional orbit camera around the sculpture. The default camera remains still.
ORBIT_FRAMES=288
orbit_origin=V(496,777,-89)
orbit=shot('orbit','08   回廊   |   Orbit 360',orbit_origin,1148,1.5,pitch=5.4)
orbit_ring=obj('回廊 • Camera rail',None,CAMS)
orbit_ring.location=W(orbit_origin);orbit_ring.empty_display_size=.065
orbit.location-=orbit_ring.location
orbit.parent=orbit_ring
for fr,a in [(1,0),(1+ORBIT_FRAMES,tau)]:
    orbit_ring.rotation_euler.z=a
    orbit_ring.keyframe_insert(data_path='rotation_euler',index=2,frame=fr)
if hasattr(orbit_ring.animation_data.action,'fcurves'):
    for fc in orbit_ring.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
sc.frame_start=1;sc.frame_end=ORBIT_FRAMES
sc.render.fps=24;sc.render.fps_base=1.0
sc.frame_set(1)
shot('portrait','09   梅香   |   Expression',(497,217,76),297,1.07,yaw=4.0,pitch=3.43)
shot('three','10   夕霞   |   Three-quarter',(500,779,-84),1128,1.50,yaw=24,pitch=5.28)
shot('shoulder','11   秋水   |   Profile',(493,232,37),404,1.20,yaw=-25,pitch=4.22)
shot('detail','12   金糸   |   Embroidery',(722,895,118),260,1.54,yaw=18,pitch=6.8)
for ob in cameras.values():
    # Preserve the horizontal framing on switching between cameras in Blender.
    ob.data.ortho_scale=ob['width']*M*1.50

