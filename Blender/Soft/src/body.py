# The full undersculpt is independent of the garments. The silhouette profiles also
# drive the couture surfaces. Small forms on the abdomen, shoulder and knees belong
# to the actual shape, and do not disappear when a wardrobe layer is toggled.
use(SKIN)
# Vertical cross-sections: y, centre x, lateral radius, rear, front, axial twist, section exponent
torsoK=keyed([
(210,481,8,-4,17,0,1),(238,488,28,-10,50,0,1),(267,498,28,-13,49,1,1),
(282,505,27.6,-14,50,3,.98),(300,510,32,-22,53,5,.94),(310,514,56,-35,62,7,.91),
(321,517,91,-43,73,8,.95),(335,517,113,-49,83,8,.92),(350,519,110,-53,95,7,.89),
(377,519,102,-53,111,6,.91),(405,519,100,-52,116,6,.92),(433,518,102,-50,112,5,.93),
(465,514,99,-51,102,4,.97),(488,511,93,-50,96,2,1),(513,505,87,-47,92,0,1),
(545,496,81.5,-48,88.5,-3,1),(560,493,82,-55,89,-5,1),(579,490,90,-63,90,-7,.96),
(612,486,111,-81,96,-11,.91),(645,484,132,-100,97,-15,.94),(670,485,141,-105,98,-19,.94),
(699,487,145,-113,95,-22,.945),(720,485,128,-110,88,-22,.98),
(744,486,95,-95,79,-21,1.05),(756,487,60,-64,65,-13,1.08),(766,488,.2,4.1,4.5,0,1)])
def trunk(y,a,pad=0,detail=True):
    x0,r,b,f,k,q=np.moveaxis(torsoK(y),-1,0)
    u=np.sin(a);co=np.cos(a);x=x0+(r+pad)*u
    z=(f+b)*.5+(pad+.5*(f-b))*np.sign(co)*np.abs(co)**q+k*u
    if detail:
        dx=np.abs(x-x0)
        fc=smooth(co*3)
        z+=fc*(2.8*bell((y-(336.-.19*dx))/4.5)*bell((dx-53)/34) # clavicle
               -3.2*bell((y-323)/6)*bell(dx/15)
               +1.85*bell((dx-17)/6)*bell((y-295)/29)
               -1.95*bell((y-520)/48)*bell(dx/7)
               +1.8*bell((y-562)/86)*bell((dx-24)/18)
               +2.5*bell((y-548)/63)*bell((dx-69)/17)
               -5.35*bell(dx/4.1)*bell((y-592)/6.1)
               +1.4*bell(dx/24)*bell((y-661)/24)
               +1.85*bell((y-(686.-.8*dx))/6.5)*bell((dx-64)/29))
        z+=smooth(-co*3)*(5.7*bell((y-490)/168)*bell(dx/8)+6*bell((y-618)/25)*bell((dx-31)/7)
                       -5.8*bell((y-402)/56)*bell((dx-59)/20)-2*bell((y-507)/66)*bell((dx-33)/19))
    return vec3(x,y,z)
def trunkF(x,y,pad=0):
    x0,r,b,f,k,q=np.moveaxis(torsoK(y),-1,0)
    return trunk(y,np.arcsin(np.clip((x-x0)/(r+pad),-.999,.999)),pad)[...,2]
# Soft slope to a rounded underside, raised on the near side.
def bust(s,h,a,extra=0):
    # Height of the contour measured on the local sloped bust line
    f=keyed([(-107,2,2,29,-16),(-91,36,29,50,-13),(-71,47,48,77,-9),
         (-54,59.5,69,91,-8),(-36,65.3,80,99,-4),(-17,68.5,85,106,-1.4),
         (0,69.8,87,110,0),(15,68,83.5,111,.2),(27,64,79,111,.15),(38,58,72,110,-.45),
         (49,50,61,108,-1),(58,40,48,105,-1),(66,26,32,103,-1.8),
         (71,13.1,16,102,-2.4),(72.6,.2,.2,102,-2.5)],True)
    rx,rz,z0,shift=np.moveaxis(f(h),-1,0)
    return vec3(522+s*(67.1+shift+np.sin(a)*(rx+extra)),411+s*9.7+h+(23.65 if s<0 else 7.3)*smooth((-h-40.)/67.),z0+np.cos(a)*(rz+extra)+1*s)
def bFront(s,x,y,pad=0):
    h=y-411-s*9.7
    l=bust(s,h,0,pad)
    r=bust(s,h,pi/2,pad)
    u=np.clip((x-l[...,0])/(r[...,0]-l[...,0]),-.999,.999)
    return bust(s,h,np.arcsin(u),pad)[...,2]
# leg volumes, left knee forward, right heel bearing weight
legK={
 -1:keyed([(613,423,0,4,4),(637,423,6,38,47),(682,419,18,70,84),(724,414,30,77,98),
 (754,414,42,77.6,99),(778,417,56,75.3,96),(804,424,75,70.2,88),(851,443,105,60.5,72),
 (907,467,132,49.2,56),(934,475,137,44.8,49),(958,475,138,42.8,45.8),(977,470,133,40.2,43),
 (997,460,121,39,41.2),(1032,444,91,41,46.5),(1079,429,44,42.1,51.5),(1113,423,4,39.2,47.5),
 (1166,418,-53,31.7,37.4),(1234,412,-113,24.3,28),(1282,410,-146,20.5,22),
 (1306,409,-156,20.1,21.2),(1332,408,-163,21.8,22.8),(1358,407,-164,22.8,26),
 (1386,405,-151,15,20),(1400,404,-139,3,3)],True),
 1:keyed([(612,549,-27,5,5),(640,549,-26,49,42),(680,554,-21,74,81),(710,561,-20,78,93),
 (746,567,-20,81,99),(778,564,-20,77,94),(817,556,-21,70.6,86),(860,544,-24,61.2,77.1),
 (908,530,-23,49.6,61),(953,521,-16,44.6,50),(976,517,-13,41.5,45),(1001,514,-13,39.3,44),
 (1030,511,-14,40.4,46.8),(1074,509,-18,43.5,51.4),(1110,509,-20,41.2,47),(1167,505,-23,34.2,36),
 (1234,502,-24,27.1,29),(1294,502,-23,21.4,22.9),(1335,501,-18,20.5,22.2),
 (1360,501,-15,22,23.7),(1380,501,-7,23.5,29),(1404,501,7,14,15),(1413,501,11,2,2)],True)}
def leg(s,y,a,pad=0):
    x,z,r,d=np.moveaxis(legK[s](y),-1,0)
    v=np.cos(a);u=np.sin(a)
    kneecap=959 if s<0 else 977
    kn=y-kneecap
    bump=bell(kn/23)*4.2*bell((u-.09)/.43)*smooth(v*2)
    cx=(.15*s)
    ankle=1334 if s<0 else 1356
    add=(2.9*bell((y-(kneecap-50))/37)*bell((u+s*.63)/.39)*smooth(v*2)
        +2.35*bell((y-784)/72)*bell((u-s*.59)/.39)*smooth(v*3)
        +2.3*bell((y-1051)/39)*bell((u+s*.75)/.43)*smooth(-v*2)
        +3.33*bell((y-ankle+5*s*u)/11)*bell((np.abs(u)-1)/.13)
        +1.8*bell((y-kneecap-101)/88)*bell((u+.18*s)/.25)*smooth(v*3))
    return vec3(x+(r+add+pad)*u,y,z+(d+add+pad)*v+bump)
# Arm profiles split at the crook for sleeve tailoring
upperarm={
-1:V([(438,341,20,6,9),(419,345,22,29,31),(402,356,24,35,37),(384,380,26,33,33),(364,409,31,30,32),(344,438,40,27,29),(330,459,53,24.5,25),(326,465,62,21,22),(326,472,68,12,15),(326,478,71,2,1)]),
 1:V([(575,342,21,4,8),(594,343,23,27,29),(606,344,22,36,37),(627,362,19,35,35),(647,396,10,32,32),(674,439,-9,30,31),(704,478,-22,28,29),(732,519,-31,23.8,25),(742,536,-31,23,23),(748,552,-30,9,12),(751,556,-27,1,1)])}
forearm={
-1:V([(321,474,59,4,5),(325,463,67,20.3,21),(330,446,81,25,26),(338,424,97,24.3,26),(351,393,119,21,21),(366,355,138,16.8,15.5),(380,320,148,14.1,11.6),(384,312,148,13.4,12.6),(389,310,149,8,8)]),
 1:V([(744,545,-46,5,4),(742,540,-31,21,21),(725,549,-8,25,26.6),(704,560,25,24.7,25.4),(680,579,56,20.5,20.4),(657,598,87,16.3,16.7),(634,617,116,13,15),(626,620,121,10,11)])}
palm={
 -1:V([(373,317,146,7,9),(384,312,149,13,12),(397,309,150,14.6,13),(412,304,151,15.5,13.3),(426,300,151,15.9,12.9),(435,299,151,15.3,11.5),(441,297,150,9,9),(444,296,150,2,3)]),
 1:V([(646,605,100,5,5),(635,618,115,13.1,14),(625,619,123,15.6,11.4),(611,613,128,18.8,11.8),(600,610,132,18.5,10.3),(594,610,131,16.4,8.7),(588,610,132,6.4,6)])}
# finger splines contain knuckles, pads and slender tapered distal phalanges
fingers={
-1:[
[(397,310,141,7.4),(414,315,138,8.6),(430,313,131,6.8),(443,310,127,5.8),(452,305,126,4.4),(455,303,126,.8)],
[(422,293,146,7.4),(436,287,146,6.3),(449,282,145,5.6),(461,279,139,5.2),(472,282,133,4.35),(480,284,130,3.1),(483,285,128,.4)],
[(426,295,154,7.2),(439,293,155,6.5),(453,292,153,5.55),(465,297,147,5.2),(471,304,142,4.0),(477,309,138,3.15),(480,310,136,.45)],
[(425,303,156,6.35),(437,303,160,5.85),(448,306,159,5.2),(458,312,154,4.94),(462,321,147,4.02),(463,328,142,2.8),(463,330,140,.35)],
[(425,311,152,5.38),(435,312,156,5.2),(444,316,154,4.45),(450,322,150,4.24),(453,329,144,3.25),(453,333,140,2.48),(452,335,138,.4)]],
1:[
[(622,611,115,7),(615,599,114,8.25),(605,592,115,6.8),(597,584,111,6.1),(591,580,105,4.9),(586,578,101,3.79),(584,578,99,.6)],
[(604,601,132,6.95),(592,591,131,6.6),(583,583,126,5.95),(574,584,121,5.3),(563,588,112,4.45),(553,589,108,3.65),(550,588,106,.55)],
[(597,601,137,7.1),(587,598,138,6.26),(576,598,133,5.58),(563,603,127,5.25),(557,609,119,4.24),(550,615,113,3.3),(547,616,111,.4)],
[(598,611,139,6.2),(589,609,142,6.16),(578,612,138,5.28),(567,620,132,4.8),(560,628,124,4.12),(553,632,118,3.2),(550,633,116,.45)],
[(601,619,138,5.5),(593,620,139,5.15),(585,622,134,4.6),(576,630,126,4.18),(570,638,118,3.51),(564,642,113,2.95),(562,644,111,.4)]]}
# Wrist and fingers follow the hip arc. Bend the far elbow backwards in depth.
upperarm[1][:,2]-=48*smooth((upperarm[1][:,1]-359)/166)
forearm[1][:,2]-=np.array([48,48,48,51,53,54,55,55])
palm[1][:,2]-=np.array([55,54,53,50,48,45,40])
for j in range(5):
    for i in range(len(fingers[1][j])):
        x,y,z,r=fingers[1][j][i]
        z-=min(52,max(14, .61*(x-548)+16+6.8*bell((x-577)/17)))
        if j==0:
            z-=14+5.5*smooth((615-x)/20.)
            x+=2.2*smooth((612-x)/26.)
            y-=4.7*smooth((615-x)/20.)
        # The far fingertips curl over the obi and over the rising bias sash.
        t=smooth((610-x)/38.)
        z+=t*(28.,5.2,6.4,11.9,24.5)[j]
        y+=t*(.34,.05,1.65,.72,2.13)[j]
        fingers[1][j][i]=(x,y,z,r)
    for i in range(len(fingers[-1][j])):
        x,y,z,r=fingers[-1][j][i]
        z+=(6.0+(j>=3)*9.6)*smooth((x-425)/26)
        y-=2.8*smooth((x-420)/34)
        fingers[-1][j][i]=(x,y,z,r)
# Feet expressed in their own rotated frame along the instep
def footT(s):
    yaw=.064 if s<0 else -.046
    return V(406 if s<0 else 501,1344 if s<0 else 1352,-162 if s<0 else -19),rot(Y,yaw)
footK=keyed([(-29,33,2,4),(-25,34,13,17),(-14,32.5,20,24),(2,28,23.6,29),(16,27,24,30),(28,29,23,32),(42,36,22.4,30),(61,51,23,26),(78,67,26,22),(94,78.3,30,18.2),(104,84,32,17),(113,86.5,31.5,15.87),(120,88.5,26,11.1),(124,89.6,3,3)],True)
def instep(s,t,a,pad=0):
    # t runs from heel to ball; cos(a)=top
    y,w,d=np.moveaxis(footK(t),-1,0)
    org,rf=footT(s)
    return org+vec3(np.sin(a)*(w+pad),y-np.cos(a)*(d+pad),t)@rf.T
def toe(s,j):
    org,rf=footT(s)
    xx=s*[-21.3,-6.85,5.50,16.36,26.38][j]
    size=[8.13,6.24,5.66,5.18,4.64][j];length=[20.5,20.4,18.49,15.86,13.82][j]
    return org+rf@V(xx,[93.55,95.36,95.57,95.51,95.15][j],[130.6,130.5,128.5,125.5,122.5][j]),V(size,size*1.08+1.41,length),rf@rot(Y,s*(.026-j*.003))@rot(X,-.085)
def joinbake(objs,name,mat=None,gr=None):
    # Destructive only on generated temporary primitives
    ob=objs[0]
    override=dict(active_object=ob,object=ob,selected_objects=objs,selected_editable_objects=objs)
    with bpy.context.temp_override(**override):bpy.ops.object.join()
    ob.name=name;ob.data.name=name
    if mat:
        ob.data.materials.clear();ob.data.materials.append(matref(mat))
    if gr:
        for c in list(ob.users_collection):c.objects.unlink(ob)
        gr.objects.link(ob)
    return ob
def maketorso():
    parts=[]
    parts.append(surf('Torso',trunk(np.linspace(210,766,224)[:,None],phi(160)[None,:]),'skin'))
    for s in [-1,1]:
        parts.append(surf('Chest',bust(s,np.linspace(-107,72.6,102)[:,None],phi(92)[None,:]),'skin',True,flip=s<0))
        parts.append(surf('Legs',leg(s,np.linspace(legK[s].x[0],legK[s].x[-1],177)[:,None],phi(76)[None,:]),'skin'))
        parts.append(ell('Haunch',(487+s*62,694+s*4,-37-s*21),(76,89,87),'skin',rot(Z,s*.1),n=58))
        for ctrl in [upperarm[s],forearm[s],palm[s]]:
            parts.append(tube('Arm',ctrl,'skin',n=48,m=56,sd=0))
        parts.append(ell('Cubitus',(327,460,61) if s<0 else (741,537,-78),(23.2,23.2,22.7),'skin',n=32))
        for jj,pts in enumerate(fingers[s]):
            parts.append(tube('Finger',pts,'skin',n=22,m=36,sd=0))
        parts.append(surf('Foot',instep(s,np.linspace(-29,128,54)[:,None],phi(42)[None,:]),'skin'))
        for j in range(5):parts.append(ell('Digit',*toe(s,j)[:2],'skin',toe(s,j)[2],n=28))
    # close the primitives before generating a single smooth skin
    for ob in parts:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data);bm.free()
    body=joinbake(parts,'玉 • Seamless porcelain','skin')
    bpy.context.view_layer.objects.active=body;body.select_set(True)
    body.data.remesh_voxel_size=1.045*M;body.data.remesh_voxel_adaptivity=.0
    body.data.use_remesh_preserve_volume=True
    log('sculpt fuse')
    bpy.ops.object.voxel_remesh()
    log('fused',len(body.data.vertices))
    # regional Laplacian blending, with much less relaxation on fingertips
    me=body.data
    verts=np.empty(len(me.vertices)*3,dtype='f')
    me.vertices.foreach_get('co',verts)
    x,y,z=B(verts.reshape(-1,3)).T
    short=np.maximum(bell((x-422)/67)*bell((y-306)/38)*smooth((z-102)/20),bell((x-589)/72)*bell((y-611)/50)*smooth((z-53)/13))
    blend=.19+.78*bell((y-352)/57)+.63*bell((y-670)/97)+.44*bell((y-1348)/40)
    blend+=.60*bell((y-471)/53)*bell((x-329)/66)+.63*bell((x-734)/72)*bell((y-530)/48)
    blend*=1-.86*smooth(short*2.7)
    blend*=1-.92*smooth((y-1400)/29.)
    g=body.vertex_groups.new(name='Shoulder transitions')
    for k in range(1,13):
        ids=np.nonzero(np.maximum(1,np.rint(sat(blend)*12))==k)[0].tolist()
        if ids:g.add(ids,k/12,'REPLACE')
    for amount,repeat,vg in [(.85,3,None),(.90,44,g.name)]:
        md=body.modifiers.new('Relax','SMOOTH');md.factor=amount;md.iterations=repeat
        if vg:md.vertex_group=vg
        bpy.ops.object.modifier_apply(modifier=md.name)
    g2=body.vertex_groups.new(name='Deltoid & iliac smoothing')
    sm=bell((y-690)/61)*.94+bell((y-332)/25)*bell((x-408)/37)*.84+bell((y-338)/30)*bell((x-615)/43)*.82
    sm=np.maximum(sm,.91*bell((y-316)/38)*bell((x-488)/74)*bell((z-55)/47))
    sm*=(1.-smooth(short*2.65))
    for k in range(1,8):
        ids=np.nonzero(np.rint(sat(sm)*7)==k)[0].tolist()
        if ids:g2.add(ids,k/7,'REPLACE')
    md=body.modifiers.new('Contour relief','SMOOTH');md.factor=.93;md.iterations=152;md.vertex_group=g2.name
    bpy.ops.object.modifier_apply(modifier=md.name)
    me=body.data
    # Cache geometry in model space for deterministic iteration on fabric.
    vs=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',vs)
    faces=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('vertex_index',faces)
    assert len(faces)==4*len(me.polygons)
    np.savez(WORK/'undersculpt.npz',vs=B(vs.reshape(-1,3)).astype('f'),faces=faces.reshape(-1,4))
    bpy.data.objects.remove(body,do_unlink=True)
    log('sculpt cache saved')
if not (WORK/'undersculpt.npz').exists() or os.getenv('REBODY'):maketorso()
with np.load(WORK/'undersculpt.npz') as data:
    vs=data['vs'];fs=data['faces']
body=mesh('玉 • Seamless porcelain',vs,fs,'makeup')
def bodyskin(vs):
    x,y,z=vs.T
    def fall(pos,r):return np.exp(-np.sum(((vs-V(pos))/V(r))**2,axis=1))
    blush=.34*fall((326,458,70),(32,48,63))+.28*fall((742,540,-40),(39,51,75))
    blush+=.36*fall((474,959,166),(43,43,56))+.3*fall((515,976,12),(46,47,50))
    blush+=.28*fall((450,307,150),(63,28,50))+.31*fall((571,606,137),(51,47,37))
    blush+=.24*fall((511,319,60),(117,29,30))+.22*fall((491,242,43),(42,92,39))
    blush+=.24*fall((397,337,38),(37,37,39))+.25*fall((607,337,37),(37,36,34))
    blush+=.31*fall((600,617,87),(61,34,28))+.22*fall((579,610,93),(38,34,17))
    blush+=.15*bell((y-435)/53)*bell((z-182)/68)+.19*bell((y-1428)/50)
    blush+=.11*fall((427,776,148),(84,96,64))+.1*fall((581,791,74),(83,89,75))
    c=Cmix(SK,'ed7677',sat(blush))
    c=Cmix(c,'b65356',.19*bell((y-480)/21)*bell((z-110)/65)+.55*fall((489,592,86),(4,7,9)))
    return c
vpaint(body.data,bodyskin(vs))
del vs,fs
body['style']='Stylized adult artist doll • complete smooth base'
# Lacquered nails are small lenticular surfaces, each aligned with the last phalanx.
for s in [-1,1]:
    for j,pts in enumerate(fingers[s]):
        p=spline(pts,42)
        u=unit(p[-1,:3]-p[-6,:3])
        ref=unit(V(-.1,-.47,1)) if s<0 else V(0,-.35,1)
        if j==0:ref=V(.2,.85,.55) if s<0 else V(0,-.92,.34)
        side=unit(cross(u,ref));out=unit(cross(side,u))
        origin=p[-1,:3]
        t=lin(24)[:,None];a=np.linspace(-1.4,1.4,17)[None,:]
        f=1.1 if j==0 else 1 if j<4 else .79
        w0=(2.3+2.01*np.sin(t*pi)**.79)*(1.-.875*t*t)
        Q=origin+(t[...,None]*10.3-7.4)*f*u+f*(np.sin(a)*w0*.762)[...,None]*side+f*(.94+(3.04-.46*t-2.19*t**2)*np.cos(a))[...,None]*out
        C=pal(t,['edb2aa','e97573','c63651','851334'],[0,.20,.51,1])
        C=Cmix(C,'fff2db',.34*bell((t-.25)/.15)*bell((a+.53)/.26))
        ob=surf('丹 • Ombre nail',Q,'shell',False,C,sd=1)
        solid(ob,.51)
        line('金 • Cuticle accent',Q[4,1:-1]+out*.13,.146,'gline',res=1)
        ell('金 • Nail fleck',Q[5,8]+out*.1,.35*f,'gline',n=12)
        c,r,rf=toe(s,j)
        # Gently curved nail beds, flush with the toe surface.
        th=phi(28)[None,:];rr=lin(9)[:,None];rr[0]=.0001
        dx=np.sin(th)*rr*.585
        dz=.506+np.cos(th)*rr*.322
        dy=-np.sqrt(np.maximum(.0,1.-dx**2-dz**2))-.022
        Q=c+(vec3(dx,dy,dz)*r)@rf.T
        C=Cmix('fdad9f','ad2e46',smooth((dz-.14)/.72))
        ob=surf('紅 • Camellia lacquer',Q,'shell',True,C,sd=1)
        solid(ob,.37)

