# Coordinates in the face frame are symmetric around the bridge of the nose.
use(FACE)
# Single soft portrait. Values are in the local head coordinate system.
yawHead,pitchHead,jaw,span,corner,irisX,opening,tilt,smile=(.132,-.068,.846,36.85,15.74,33.83,1.128,.791,.676)
headC=V(480.4,209.3,43)
headR=rot(Z,-.319)@rot(Y,yawHead)@rot(X,pitchHead)
def H(p):return headC+np.asarray(p)@headR.T
def EH(name,p,r,mat,rotm=None,**kw):return ell(name,H(p),r,mat,headR if rotm is None else headR@rotm,**kw)
def HL(name,p,r,mat,**kw):
    p=V(p);p[:,:3]=H(p[:,:3])
    return line(name,p,r,mat,**kw)
# cranium: y, half width, rear, front, roundness
brain=keyed([(-107,.12,-13,-12,1),(-104,20,-35,10,.98),(-97,39,-58,32,.95),(-82,56,-76,53,.94),(-59,68,-88,66,.93),(-32,73,-91,72,.84),(-15,73.6,-88,72.8,.80),(0,73,-85,71,.73),(12,71.5,-81,70.1,.68),(23,69.3,-76,70,.665),(32,65.3,-69,69.3,.65),(43,56.2,-52,67.4,.66),(54,43.5,-29,64.8,.72),(63,30.46,1.0,61.65,.79),(69.7,18.9,23.8,58.57,.86),(73.7,11.2,34.9,55.5,.92),(75.8,6.8,40.3,52.7,.94),(76.72,3.76,43.5,49.88,.98),(77.15,.12,46.11,46.31,1)],True)
baseBrain=brain
def brain(y):
    b=baseBrain(y)
    r=b[...,0]
    # Taper from the zygoma through the corner of the mandible into a rounded V.
    b[...,0]=r*(1-jaw*(.014*bell((y-24)/18.)+.062*bell((y-47)/17.)+.073*bell((y-62)/16.2)+.232*smooth((y-55)/22)))
    b[...,2]=b[...,2]+.75*jaw*bell((y-36)/15.)
    return b
def lumps(x,y):
    ax=np.abs(x)
    # Plane changes across the orbital rim, cheeks, philtrum and chin.
    return (3.41*bell((ax-36)/22)*bell((y-23)/14)
         -3.0*bell((ax-33)/20)*bell((y-3)/10)
         +1.7*bell((ax-35)/28)*bell((y+10)/10)
         +4.41*bell(x/6.4)*bell((y-10)/18)
         +.92*bell((ax-35)/21)*bell((y-13+.17*(ax-35))/2.5)
         +1.09*bell((ax-36)/19)*bell((y+6.6+.31*(ax-35))/2.3)
         +8.32*bell(x/5.79)*bell((y-22.29)/5.63)
         +1.14*bell((ax-4.12)/2.71)*bell((y-24.32)/2.94)
         -.7*bell(x/2.75)*bell((y-32)/5.7)
         +1.65*bell(x/13.5)*bell((y-41)/7)
         -.77*bell((ax-14.2)/2.7)*bell((y-40.85)/2.3)
         -.86*bell(x/8.3)*bell((y-50.5)/2.92)
         +2.04*bell(x/12.65)*bell((y-61)/9.67))
def fz(x,y):
    x=np.asarray(x);y=np.asarray(y)
    r,b,f,k=np.moveaxis(brain(y),-1,0)
    return (f+b)/2+(f-b)/2*np.maximum(0.,1-(x/r)**2)**(k/2)+lumps(x,y)
def F(x,y,off=0):
    return vec3(x,y,fz(x,y)+off)
def FP(x,y,off=0):return H(F(x,y,off))
a=phi(388)[None,:];y=np.r_[np.linspace(-107,-26,42,endpoint=False),np.linspace(-26,75,160,endpoint=False),[75,75.57,76.,76.5,76.82,77.00,77.1,77.15]][:,None]
r,b,f,k=np.moveaxis(brain(y),-1,0);x=r*np.sin(a);co=np.cos(a)
z=(f+b)*.5+(f-b)*.5*np.sign(co)*np.abs(co)**k+lumps(x,y)*smooth(co*3)
ax=np.abs(x)
C=Cmix(SK,'fffaeb',.14*bell(x/39)*bell((y-18)/57))
C=Cmix(C,'cd7271',.31*smooth((y-36)/34)+.19*bell((y+40)/29))
C=Cmix(C,'c16a72',.16*bell((y+9)/18)*bell((ax-29.)/35))
C=Cmix(C,'ff6b77',sat(.735*bell((ax-43)/20)*bell((y-19.5)/10)+.29*bell((ax-29)/32)*bell((y-17)/12)))
C=Cmix(C,'f38f88',.235*bell((ax-27)/21)*bell((y-20)/12))
C=Cmix(C,'a33b51',.37*bell((ax-49)/11)*bell((y-.3)/8))
C=Cmix(C,'ffe2c9',.51*bell((ax-33)/14)*bell((y-15+.05*(ax-35))/1.77))
C=Cmix(C,'c04f60',.648*bell((ax-38)/24)*bell((y+2)/8.8))
C=Cmix(C,'9e3441',.32*bell((ax-45)/19)*bell((y+3)/6))
C=Cmix(C,'f36c70',.57*bell(x/8)*bell((y-25)/5)+.28*bell(x/15)*bell((y-41)/7))
C=Cmix(C,'b45554',.315*bell(x/9.8)*bell((y-49.7)/2.94))
C=Cmix(C,'c44456',.28*bell((ax-13)/6.)*bell((y-40.8)/2.43))
C=Cmix(C,'fff2db',.34*bell((x+1.8)/2.81)*bell((y-14)/7.))
C=Cmix(C,'eaa195',.33*bell((x+4.0)/5.2)*bell((y-30)/6.))
C=Cmix(C,'b8444a',.29*bell(x/5.1)*bell((y-26)/2.2))
C=Cmix(SK,C,smooth(co*3))
C=Cmix(C,'bd6867',.27*bell((ax-61)/20)*bell((y-11)/38))
head=surf('柔和眼型 • Portrait sculpt',H(vec3(x,y-3.13*jaw*smooth((y-50.)/27.),z)),'makeup',colors=C,sd=1)
def Fline(name,pts,mat,s=32,off=.45,res=2):
    pp=spline([(x,y,0,w) for x,y,w in pts],s)
    return line(name,FP(pp[:,0],pp[:,1],off),pp[:,3],mat,res=res)
def appli(name,x,y,rx,ry,mat,zfun=fz,off=1,angle=0,dome=.15,n=36):
    a=phi(n)[None,:];rr=lin(7)[:,None];rr[0]=.0001;u=rr*np.sin(a)*rx;v=rr*np.cos(a)*ry
    xx=x+cos(angle)*u-sin(angle)*v;yy=y+sin(angle)*u+cos(angle)*v
    return surf(name,H(vec3(xx,yy,zfun(xx,yy)+off+(1-rr**2)*dome)),mat)
# Thin brush passes; the width varies across each eyelid.
def brush(name,pts,mat,side=1,layer=.4,s=46,zfun=fz):
    pp=spline([(x,y,0,r) for x,y,r in pts],s)
    u=np.sin(np.linspace(-pi/2,pi/2,7))[:,None]
    xx=pp[None,:,0]*side+np.zeros_like(u)
    yy=pp[None,:,1]+u*pp[None,:,3]
    zz=zfun(xx,yy)+layer+.20*np.sqrt(1-u**2)
    return surf(name,H(vec3(xx,yy,zz)),mat,False,flip=side<0)
def eyeX(t):return corner+t*span
def eyeT(x):return sat((np.abs(x)-corner)/span)
arc=CubicSpline(V(0.,.047,.147,.298,.54,.746,.858,.953,1.),V([
  (7.08,7.08),(5.69,7.77),(3.12,8.89),(.87,10.07),(-.36,10.92),(-.41,9.45),(.04,7.47),(.54,3.91),(.94,.94)]),bc_type='natural')
def lid(x):
    t=eyeT(x)
    u,d=np.moveaxis(arc(t),-1,0)
    # The inside corner turns gently into the lower lid instead of a sharp wedge.
    u+=1.37*bell((t-.096)/.141)-.89*bell((t-.54)/.25)
    d-=.465*bell((t-.35)/.19)
    d+=.54*bell((t-.785)/.147)
    w=smooth(t/.09)
    d=mix(7.85+t*1.5,d,w)
    u=mix(7.84+t*.1,u,w)
    u-=1.18*np.sin(pi*t)**1.04
    d+=.63*np.sin(t*pi)**2
    dh=(tilt-1)*(3.1-6.4*t)
    chord=7.08-6.14*t
    return mix(chord,u,opening)+dh,mix(chord,d,opening)+dh
def ez(x,y):
    t=eyeT(x)
    u,d=lid(x)
    return fz(x,y)+.56+2.36*np.sin(pi*t)**.924*sat(1-((y-(u+d)*.5)/((d-u)*.5+.001))**2)
for side in [-1,1]:
    sideN='左' if side<0 else '右'
    xx=side*eyeX(lin(107))[None,:];u,d=lid(xx);v=lin(32)[:,None];yy=mix(u,d,v)
    p=vec3(xx,yy,ez(xx,yy))
    ec=Cmix('fff4ed','ba6e7a',sat(.71*bell(v/.33)+.34*bell((np.abs(xx)-58)/8)+.27*bell((np.abs(xx)-11)/7)))
    ec=Cmix(ec,'e9bfd6',.36*bell((v-.25)/.22)*bell((np.abs(xx)-21)/17))
    surf('目白 • '+sideN,H(p),'sclera',False,ec,side<0)
    # elliptical iris clipped precisely to lids
    cx=irisX-1.685*side;cy=3.66
    dots=Lines('金彩 • iris radiance '+sideN,'amber',1,shadow=False)
    ix=np.linspace(-1.,1.,133)[None,:]*9.813
    xx=side*(cx+ix);rad=10.31*np.sqrt(np.maximum(0,1-(ix/9.82)**2))
    u,d=lid(xx)
    yy=mix(np.maximum(cy-rad,u-.06),np.minimum(cy+rad,d),lin(86)[:,None])
    iR=np.sqrt((ix/9.813)**2+((yy-cy)/10.32)**2)
    b=np.arctan2(yy-cy,ix)
    # A honey iris ring, a deep upper shadow, and individual radial fibres
    # with enough contrast to read at the full-figure scale.
    I=pal((yy-cy+10)/20,['1d0f21','472035','822726','bd571c','f5a026','ffde76'],[0,.31,.448,.586,.75,.91])
    st=.5*np.sin(b*37+iR*6)+.27*np.cos(b*63-iR*3.9)+.13*np.sin(77*b+6*iR)
    I=I*(1+.46*st*bell((iR-.662)/.28))[...,None]
    I=Cmix(I,'ffe784',(.21+.15*st)*bell((iR-.698)/.19)*smooth((yy-.36)/6))
    I=Cmix(I,'70241f',.74*smooth((iR-.785)/.142))
    I=Cmix(I,'371426',smooth((iR-.842)/.128))
    I=Cmix(I,'220e21',smooth((iR-.944)/.06))
    pr=np.sqrt((ix/3.27)**2+((yy-cy+.55)/6.19)**2)
    I=Cmix(I,'e07a25',.58*bell((pr-1.079)/.236)*smooth((yy-cy+3)/7))
    I=Cmix(I,'4c1b2a',1-smooth((pr-.89)/.23))
    I=Cmix(I,'1a0c20',1-smooth((pr-.685)/.23))
    I=Cmix(I,'75373b',.27*bell((yy-cy+1.6)/1.27)*bell(ix/2.4))
    I=Cmix(I,'2e111f',.695*bell((yy-u)/2.76))
    I=Cmix(I,'a65368',.325*bell((yy-cy+2.45)/1.86)*bell((ix-4.68*side)/3.3))
    I=Cmix(I,'ffef94',.309*bell((yy-cy-6.16)/1.22)*bell((ix+1.9*side)/4.6))
    surf('琥珀 • Painted iris '+sideN,H(vec3(xx,yy,ez(xx,yy)+.24)), 'iris',False,I,side<0)
    localrng=random.Random(166+side)
    star=Lines('金屑 • Iris light rays '+sideN,'honey',1,shadow=False)
    for j in range(52):
        ang=(j/51)*3.59-.22;rr=localrng.uniform(4.6,7.27)
        px=cx+np.cos(ang)*V(rr,rr+localrng.uniform(.36,1.79))
        py=cy+np.sin(ang)*V(rr,rr+localrng.uniform(.36,1.41))
        if np.all((lid(px)[1]-.3>py)&(lid(px)[0]+.25<py)):
            (dots if j%3 else star).add(H(vec3(side*px,py,ez(px,py)+.33)),localrng.uniform(.047,.142))
    # top-left window, secondary glints and a sliver of reflected light
    for xo,yo,rx,ry,ma in [(-4.31,-.96,1.014,.916,'glint'),(-2.14,-.37,.56,.49,'glint'),(4.81,2.68,.746,.70,'glint'),(-5.03,4.14,.49,.6,'glint'),(3.25,-.6,1.21,.37,'glaze'),(-6.05,1.1,.43,.37,'glint'),(5.48,1.26,.36,.39,'glint')]:
        appli('霊 • Light in eyes',side*cx+xo,cy+yo,rx,ry,ma,ez,.61,-.35,.083)
    axx=side*cx+np.linspace(-6.6,-.9,27)
    ayy=cy+2.96+(5.75+axx-side*cx)*.528
    ok=ayy<lid(axx)[1]-.83
    if np.sum(ok)>2:
        star.add(H(vec3(axx[ok],ayy[ok],ez(axx[ok],ayy[ok])+.38)),np.sin(lin(np.sum(ok))*pi)**.69*.205)
    # Upper and lower lid edges are fitted to the moving surface of the eye.
    # The liner tapers close to the inner canthus and splits at the outer tip.
    t=lin(123)[None,:];a=lin(9)[:,None]
    x=eyeX(t);u,d=lid(x)
    width=(.245+3.021*t**.843+1.645*bell((t-.762)/.269))*(.15+.85*smooth(t/.189))
    for j in [0,1,2]:
        if j==0:
            yy=u+.29*(t+.17)-width*a*1.35
            z=fz(x,yy)+.61+.49*np.sin(a*pi)
            color='line'
        elif j==1:
            yy=u+(.37+.411*t)*smooth(t/.115)-width*a
            z=fz(x,yy)+1.22+.86*np.sin(a*pi)
            color='soot'
        else:
            yy=d+(.135+.152*t+1.249*t**4)*(a-.45)
            z=fz(x,yy)+.67+.32*np.sin(a*pi)
            color='line'
        surf('瞼 • Wrapped kohl '+sideN,H(vec3(x*side,yy,z)),color,False,flip=(j<2)==(side>0))
    # narrow rim of reflected ivory along the lower eyelid
    xx=eyeX(np.linspace(.063,.947,70))
    d=lid(xx)[1]
    line('涙袋 • Soft iris reflection',FP(side*xx,d+1.05,.55),.29*np.sin(pi*lin(70))**.69,'water',res=2,shadow=False)
    line('涙袋 • Undereye crease',FP(side*xx,d+2.9,.27),.126*np.sin(pi*lin(70))**.91,'flush',res=1,shadow=False)
    x0=eyeX(1.0);yc=lid(x0)[0]
    def flick(l):
        return [(x0+x,yc+y,r) for x,y,r in l]
    brush('目尻 • Fanned wing',flick([(-12.46,-3.91,.03),(-7.67,-3.19,.97),(-4.31,-2.86,1.87),(-1.44,-1.75,2.32),
                       (1.36,-1.19,2.06),(4.59,-1.97,1.43),(8.93,-5.04,.016)]),'black',side,1.83)
    brush('朱目 • Wash',flick([(-10.8,-5.22,.025),(-6.6,-5.80,.46),(-1.04,-4.61,.74),
                  (2.9,-4.29,.37),(7.44,-5.34,.05)]),'line',side,1.34)
    ll=[.65,.774,.859,.925,.992,1.059]
    brush('下弦 • Tapered edge',[(eyeX(t),lid(eyeX(t))[1]+dy,r) for t,dy,r in zip(ll,[0.,-.07,-.09,.0,-.31,-.07],[.029,.21,.395,.707,.716,.02])],'line',side,1.11)
    # Sable eyelashes curve away from the face and upwards in space.
    lash=Batch()
    for j in range(24):
        sx=eyeX(.237+(j/23)**.912*.759)
        root=lid(sx)[0]-.32-j*.062
        k=j/23
        dx=.19+(3.14+1.19*(j%3==1)+2.33*(j%4==2))*k
        dy=4.28+1.66*k+2.49*(j%4==2)+1.13*(j%5==4)
        dy*=.572+.526*k
        length=(.41+.60*k)
        wid=(.115+.64*k**2+.47*(j%4==2))*(.62+.38*k)
        z0=fz(sx,root)+1.41
        q=V([(side*sx,root,z0,wid,wid*.58),(side*(sx+dx*.57),root-dy*.27,z0+2.77*length,wid*.82,wid*.47),
          (side*(sx+dx),root-dy*.59,z0+4.12*length,wid*.47,wid*.31),
          (side*(sx+dx*1.33),root-dy,z0+5.44*length,.014,.012)])
        lash.add(H(tubepts(spline(q,14),10,ref=X)))
    lash.finish('睫 • Lifted lashes '+sideN,'black',sd=1)
    for sp in [
        [(-6.31,-3.1,.72),(-3.83,-5.65,.81),(-2.3,-8.23,.03)],
        [(-3.4,-2.72,1.15),(.2,-5.08,1.03),(2.32,-8.32,.03)],
        [(-2.26,-2.1,1.06),(1.9,-4.2,.93),(5.8,-7.09,.03)],
        [(.451,-.49,.59),(3.8,-1.2,.63),(6.2,-1.82,.04)]]:
        brush('朱睫 • Wing tip',flick(sp),'black',side,2.01,24)
    for j in range(4):
        q=eyeX(.718+j*.069);h=lid(q)[1]
        w=.112+.256*bell((q-x0+4.93)/4.5)
        brush('下睫 • Accent',[(q,h-.06,w*.33),(q+1.05,h+.74,w),(q+1.83+.49*(j%3),h+1.78-.42*(j%2),.015)],'line',side,1.11,12)
    creasePts=[]
    for z,k,n in [(.023,2.54,.04),(.227,4.43,.31),(.451,5.486,.46),(.637,6.5,.38),(.853,6.31,.26),(1.002,5.97,.032)]:
        xx=eyeX(z)
        creasePts.append((xx,lid(xx)[0]-k,n))
    brush('双瞼 • Soft fold',creasePts,'crease',side,.44)
    brush('金翳 • Lid sheen',[(x,y+.99,r*.652) for x,y,r in creasePts],'water',side,.54)
    browpath=[(13.81,-11.92,.04),(22.1,-14.73,.68),(35.46,-17.5,1.01),(44,-17.07,.72),(53.7,-14.62,.032)]
    brush('銀眉 • Soft arch',browpath,'brow',side,.54)
    # Individual hairs overlap within a soft, tapered eyebrow.
    for j in range(18):
        x=15.76+1.82*j
        e=.24+.76*np.sin(j*pi/18)
        sx=2.95+4.65*e
        diff=localrng.uniform(.19,1.1)
        def browheight(u):
            return -12.71-4.81*(np.maximum(.0,np.sin(pi*(u-11.)/53.))**.85)-1.34*(u-31)*.026
        y0=browheight(x)+1.39*e
        x1=x+sx;y1=browheight(x1)-1.95*e*diff
        strokes=[(x,y0,.04),(.73*x+.27*x1,y0*.52+y1*.48,.181*e),(.43*x+.57*x1,y0*.23+y1*.77,.23*e),(x1,y1,.024)]
        brush('銀眉 • Hair tip',strokes,'brow' if j%4 else 'browfine',side,.66+.009*j,s=17)
    for j in range(12):
        q=27.51+j*2.26;h=18.56+localrng.uniform(-1.05,1.5)
        dd=localrng.uniform(.57,1.14)
        brush('頬紅 • Cheek blush',[(q-.88,h+2.79*dd,.022),(q,h,.269),(q+1.08,h-2.23*dd,.025)],'flush',side,.40,10)
    for j in range(6):
        x=localrng.uniform(32,53);y=localrng.uniform(15.5,24.6)
        appli('雪 • Cheek pearl',side*x,y,localrng.uniform(.11,.31),.191,'water',off=.34,dome=.03,n=12)
    appli('光 • Dew',side*36.2,14.65,1.14,.31,'water',off=.43,dome=.17,angle=side*-.16,n=21)
    if side>0:Fline('鼻 • Nostril',[(side*5.26,24.74,.05),(side*4.21,25.12,.163),(side*3.78,25.44,.022)],'flush',off=.26)
    # shaped pinna peeking from beneath hair
    EH('耳朶 • pinna',(side*69.5,12,4.5),(10.1,18.7,8.1),'skin',rot(Z,.28*side))
    EH('耳朶 • concha',(side*71.3,10.75,8.),(4.41,10.6,3.31),'flush',rot(Z,.28*side))
appli('光 • Nose',-1.33,21.67,.881,1.04,'tip',off=.425,angle=-.32)
Fline('鼻梁 • Soft glint',[(-1.21,14.23,.04),(-1.8,17.4,.44),(-1.3,19.45,.09)],'tip',off=.31)
Fline('鼻 • Shadow',[(.48,24.35,.078),(.63,25.7,.312),(1.16,26.93,.245),(2.06,27.29,.023)],'nose',off=.36)
appli('涙 • beauty mark',49.6,14.36,.72,.66,'line',off=.38)
# A small, softly coloured smile, with a crescent of light in the opening.
v=lin(20)[:,None];t=np.linspace(-1.,1.,98)[None,:]
lipwidth=12.71
xx=t*lipwidth
def smileLine(t):
    return 40.93-1.78*smile*t**2-.47*t+.16*np.cos(t*pi)-.21*bell((np.abs(t)-.29)/.23)
sl=smileLine(t)
a=1-t*t
top=sl-.25*a;bt=sl+(1.42+.95*smile)*a**1.36
yup=top-(1.72+.53*bell((np.abs(t)-.32)/.243))*a
ydn=bt+2.32*a
for i,(start,end,clr) in enumerate([(yup,top,['ffb6a2','d36260','9c413c']),(bt,ydn,['cd554e','ff9083','ffc2aa'])]):
    yy=mix(start,end,v)
    L=Cmix('fbb1a1',pal(v,clr),smooth((1-np.abs(t))/.56))
    surf('唇 • Soft smile',FP(xx,yy,.22+a*(.78+np.sin(pi*v)*.89)),'lips',False,L)
yy=mix(top-.10,bt+.10,v)
surf('微笑 • Parted lips',FP(xx,yy,.51+a*.47),'mouth',False)
tt=np.linspace(-.676,.707,63)[None,:]
x2=lipwidth*tt;yy=smileLine(tt)+(v-.105)*(1.01+.19*smile-.087*(np.sin(8*tt)**4))*(1-(tt/.748)**2)**.68
surf('牙 • Pearl smile',FP(x2,yy,1.123),'white',False)
Fline('薄光 • Satin glint',[(-5.12,44.09,.06),(-2.98,44.64,.407),(-.25,44.73,.025)],'tip',off=2.09)
for s in [-1,1]:
    y=smileLine(float(s))
    Fline('笑み • Corner',[(s*8.77,y+.73,.061),(s*11.64,y+.31,.341),(s*13.14,y,.289),(s*14.28,y-.42,.024)],'mouth',off=.716)
Fline('影 • Lip crease',[(-6.57,46.37,.02),(-.36,47.11,.147),(5.8,46.45,.042)],'flush',off=.32)
appli('星 • Lip glint',1.6,44.67,.48,.276,'tip',off=2.08)
