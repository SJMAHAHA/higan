from scipy.ndimage import gaussian_filter,maximum_filter,map_coordinates,distance_transform_edt
def hem(name,Q,mat,r,closed=False):
    return line(name,Q,r,mat,closed,res=3 if r>1 else 1)
def ringmesh(name,sample,mat,sd=1,thick=0,lining=None,flip=False,C=None,wrap=True):
    ob=surf(name,sample,mat,wrap,C,flip,sd=sd)
    if thick:solid(ob,thick,-.65,lining)
    return ob
def normalOffset(P,width,flip=False):
    return P+flatfield(P)*(-width if flip else width)
use('top')
# Silk cups have rolled pearl collars, scarlet binding and a fine second gold welt
def cup(s,a,v,bias=0):
    k=np.sin(a)
    h0=16.6*np.cos(a)-28.6*k+5.9
    inner=smooth((-a-.53)/.65)
    h0=h0+inner*(9-6*s)
    h=mix(h0,71.6,v)
    h=np.minimum(h,71.6)
    x,y,z=np.moveaxis(bust(s,h,a,0),-1,0)
    un=np.arcsin(sat((h-1)/75))
    close=4.9+bias+1*np.sin(4.8*a+11*v)*np.sin(v*pi)**2
    # Rounded pressure folds on the underside and at the outer seam
    crease=smooth((a-.35)/1.13)*(2.25*bell((v-.24-.12*np.sin(a*3))/.066)-1*bell((v-.33-.12*np.sin(a*3))/.108)+1.55*bell((v-.57-.09*np.sin(a*2))/.089))
    close=close+crease+1.13*bell((v-.11)/.05)
    x=x+s*k*close*np.cos(un)
    z=z+np.cos(a)*close*np.cos(un)+1.2
    y=y+np.sin(un)*(4.6+bias)
    join=smooth((-a-.52)/.71)
    x=mix(x,517+s*1.0,join)
    z=mix(z,148-34*v+1*s+bias,join)
    y=mix(y,468+18*v,join)
    return vec3(x,y,z)
for s in [-1,1]:
    a=np.linspace(-1.23,2.74,92)[None,:];v=lin(27)[:,None]
    Q=cup(s,a,v)
    k=np.cos(2.9*a+3*v)
    C=pal(v,['6d0d24','ba1b31','a31325','770c23','400d20'],[0,.09,.28,.61,1])*(.96+.09*k)[...,None]
    ringmesh('緋襟 • Crossover bust',Q,'silk',1,2.8,'liner',s<0,C,False)
    # Darts roll back towards the foundation at the underside of each cup.
    arc=Q[-1]
    clasp=V(521+s*59,488.4+9.7*s,86.1+s*2)
    bridge=mix(arc[None,:,:],clasp,.998*lin(11)[:,None,None])
    bridge[:,:,1]+=1.86*np.sin(lin(11)[:,None]*pi)
    ringmesh('緋襟 • Underbust facing',bridge,'maroon',1,1.7,'liner',s<0,wrap=False)
    # measured border wraps the curved edge
    for lo,hi,mt,m in [(-.052,.112,'pearl',1.0),(.119,.172,'maroon',1.26),(.174,.213,'gline',1.1)]:
        Q=cup(s,a,mix(lo,hi,lin(8)[:,None]),m)
        ringmesh('襟 • Satin binding',Q,mt,1,1,None,s<0,wrap=False)
    q=cup(s,a,-.048,1.4)[0]
    hem('縁 • Collar rim',q,'thread2',.69)
    hem('縁 • Collar shadow',cup(s,a,.114,1.6)[0],'silkblack',.77)
    hem('縁 • Glint',cup(s,a,.21,1.51)[0],'gline',.77)
    hem('縁 • Underwire',cup(s,a,.920,1.0)[0],'maroon',1.47)
# Embroidered band around torso anchors both halves
def midring(y,a,px,pz=None):
    if pz is None:pz=px
    q=trunk(y,a,0,False)
    return q+vec3(np.sin(a)*px,0,np.cos(a)*pz)
ang=phi(132)[None,:];v=lin(32)[:,None]
f=smooth((np.cos(ang)+.04)/.9)
yy=mix(409+67*f,511+6*np.sin(ang),v)
P=midring(yy,ang,6.,7.5)
P[...,0]+=3.5*np.sin(ang)*bell((v-.81)/.19)
C=pal(v,['4c1325','7b0d21','560e1b','200e19'],[0,.08,.49,1])
ringmesh('背帯 • Foundation band',P,'silk',1,2.2,'liner',False,C)
hem('朱線 • Corded back',P[0,18:-18],'gline',1.43)
hem('袷 • Corset seam',P[-1],'maroon',1.8,True)
# polar cloth fit for the waist, avoiding the crossed arms and raised fingers
def hipcache():
    with np.load(WORK/'undersculpt.npz') as data:
        vs=data['vs']
        x,y,z=vs.T
        ok=(y>540)&(y<778)&(x<661)&(x>305)&~((x>541)&(y<657)&(z>0))
        x,y,z=vs[ok].T
    dx=x-486;dz=z+6+.134*dx
    a=np.arctan2(dx,dz);r=np.hypot(dx,dz)
    ia=np.rint(a*320/tau).astype('i')%320
    iy=np.rint(y-539).astype('i')
    m=np.zeros((240,320),'f')
    np.maximum.at(m,(iy,ia),r)
    m=maximum_filter(m,(3,3),mode=('nearest','wrap'))
    idx=distance_transform_edt(m<.1,return_indices=True,return_distances=False)
    m=m[tuple(idx)]
    return gaussian_filter(m,(2.45,2.7),mode=('nearest','wrap'))
hipmap=hipcache()
def hip(y,a,pad=0):
    y,a=np.broadcast_arrays(y,a);u=np.sin(a);v=np.cos(a)
    r=map_coordinates(hipmap,[y.ravel()-539,(a.ravel()*320/tau)%320],order=1,mode='nearest').reshape(y.shape)+pad
    xx=r*u
    q=vec3(486+xx,y,-6-.134*xx+r*v)
    tr=trunk(y,a,pad+.6)
    bias=smooth((np.sin(a)-.18)/.54)*smooth((np.cos(a)+.14)/.4)
    amount=mix(smooth((y-587)/29),smooth((y-645)/19),bias)
    q[...,2]-=1.6*bell((y-616)/24)*smooth(-np.cos(a)*2)
    return mix(tr,q,amount[...,None])
use('bottom')
u=lin(104)[None,:];v=lin(54)[:,None]
# sides are joined at a binding above the thigh
def drawers(back,u,v,pad=0):
    f=smooth(v)
    span=(pi*.5)*(1.-f**1.48*(.615 if back else .86))
    a=(2*u-1)*span
    if back:a=pi-a
    depth=(1.-np.abs(2*u-1)**2)**.6
    y=570+5*np.sin(a)+v*(190 if back else 190)
    y-=np.abs(2*u-1)**1.7*(15+20*(1-depth))*(np.sin(v*pi)**1.75)
    flow=hip(y,a,3.9+pad+.61*np.sin(v*31+2*np.sin(a))*smooth((v-.107)/.28)*smooth((.82-v)/.26))
    # Bridging pressure folds across the thigh roots
    adjust=smooth((v-.735)/.211)
    if back:
        flow[...,2]-=4.5*adjust
    else:
        flow[...,2]+=4.4*adjust
    flow[...,2]=mix(flow[...,2],gaussian_filter(flow[...,2],(1.1,4.5),mode='nearest'),.91*adjust)
    flow[...,0]=mix(flow[...,0],gaussian_filter(flow[...,0],(1.35,2.8),mode='nearest'),.52*adjust)
    return flow
frontP=drawers(False,u,v);backP=drawers(True,u,v)
def fit_panel():
    # A continuous bias-cut panel turns smoothly beneath the pelvis. The inner
    # seam curves farther back on the side of the advanced knee.
    samples=V([
      [(449,732,131),(469,737,114),(488,738,90),(502,738,84),(513,735,80)],
      [(463,745,122),(477,746,104),(491,747,85),(501,747,79),(512,746,73)],
      [(477,753,108),(484,754,94),(493,755,77),(501,754,72),(511,753,67)],
      [(486,758,90),(489,759,80),(495,760,70),(501,759,64),(510,758,60)],
      [(490,762,71),(492,763,65),(495,764,59),(501,763,54),(508,762,49)],
      [(492,766,50),(493,767,47),(495,768,44),(499,767,42),(503,766,39)],
      [(493,769,35),(494,770,33),(495,771,31),(497,770,29),(500,769,27)],
      [(492,770,20),(493,771,15),(494,772,10),(495,771,6),(497,770,2)],
      [(487,769,0),(489,770,-7),(491,771,-17),(493,770,-26),(495,769,-33)],
      [(481,767,-12),(484,768,-23),(487,769,-35),(492,768,-49),(498,767,-66)],
      [(472,764,-40),(478,765,-48),(485,766,-61),(494,765,-76),(505,764,-98)],
      [(460,760,-61),(472,761,-71),(484,762,-81),(500,761,-98),(515,760,-117)],
      [(442,754,-79),(464,756,-83),(484,757,-90),(505,756,-113),(533,754,-132)],
      [(423,742,-94),(456,746,-93),(484,748,-104),(519,747,-132),(559,743,-138)]])
    centers=CubicSpline(lin(5),samples,axis=1,bc_type='natural')(u[0])
    fp=frontP[:45];bp=backP[:47][::-1]
    anchors=np.vstack([fp[-3:],centers,bp[:3]])
    dt=np.r_[0,np.cumsum(np.mean(norm(np.diff(anchors,axis=0)),axis=1))]
    inset=CubicSpline(dt,anchors,axis=0)(np.linspace(dt[2],dt[-3],69))
    silk=np.vstack((fp[:-1],inset,bp[1:]))
    silk=gaussian_filter(silk,(.72,.8,0),mode='nearest')
    silk[0]=fp[0];silk[-1]=bp[-1]
    ringmesh('袴 • Bias-cut foundation',silk,'aubergine',1,1.84,'liner',False,wrap=False)
    ns=flatfield(silk)
    for i in (0,-1):
        hem('真紅 • Side binding',silk[:,i],'silkred',2.86)
        hem('金糸 • Gold edge',silk[:,i]+2.675*ns[:,i],'gline',.572)
    for P in (silk[0],silk[-1]):hem('腰 • Waistband',P,'silkblack',3)
fit_panel()
# Velvet waist ribbon, hem cord and satin ruching
a=phi(178)[None,:];v=lin(14)[:,None]
def waistR(v,a,pad):
    yy=569+np.sin(a)*5+17*v+2.6*bell(a/.71)
    return midring(yy,a,pad+5.65,pad+6.4)
Q=waistR(v,a,0)
ringmesh('袴 • Waist ribbon',Q,'silkblack',1,2.2,'maroon')
for t0 in (0.,.16,.85,1.):
    hem('袴 • Gilt waist edge',waistR(t0,a,.9)[0],'maroon' if t0 in (0.,1.) else 'gline',1.53 if t0 in (0.,1.) else .58,True)
for j in range(12):
    ag=.136*j+.189
    for sign in (-1,1):
        ell('袴 • Waist star',waistR(.51,ag*sign,1.8),1.22,'antique' if j%2 else 'gline',n=10)
knotflower((490,581,100),12.6,5,.49,.87)

use('hosiery')
def wale(s,a):
    # bias-cut stocking tops and turned welt
    return (790 if s<0 else 819)+5*s*np.sin(a)-13*np.cos(a)+7.8*np.sin(a)**2
def legcloth(s,a,y,pad=0):
    return leg(s,y,a,1.65+pad)
for s in [-1,1]:
    a=phi(96)[None,:];t=lin(128)[:,None]
    y=mix(wale(s,a),1316.2 if s<0 else 1335.3,t)
    Q=legcloth(s,a,y)
    u=np.cos(a)
    # Interlock effect at grazing angles, soft knee highlight
    C=Cmix('291a29','665057',.76*np.abs(u)**1.38)
    C=Cmix(C,'8c6261',.396*bell((y-(960 if s<0 else 978))/50)*np.abs(u)**1.8)
    C=Cmix(C,'140f19',.35*smooth((y-1170)/183))
    C=Cmix(C,'241628',.43*bell((y-998)/21)*smooth(-u*2))
    Q+=vec3(0,.23*np.sin(a*8+y/5),.4*np.cos(a*7+y/8)*bell((y-994)/31))
    ringmesh('薄絹 • Stocking '+('L' if s<0 else 'R'),Q,'stocking',1,1.0,None,False,C)
    top=legcloth(s,a,wale(s,a)+lin(8)[:,None]*24,1.95)
    ringmesh('履口 • Satin welt',top,'silkblack',1,1.8,'maroon')
    hem('履口 • Edge',top[0],'aubergine',1.34,True)
    hem('履口 • Edge',top[-1],'aubergine',1.14,True)
    for dy in [3.2,20.4]:hem('縫 • Welt stitching',legcloth(s,a,wale(s,a)+dy,2.12)[0],'brow',.34,True)

# ----- Suspended kimono, long sleeves and falling pleats -------------------
def dullsatin(s,t,u,pad=0):
    # pleats open towards the floor, long enough to pool on the lacquer stand
    j=0 if s<0 else 1
    frontX=[427,392,354,329,325,336,330,310,305,294,262,220] if s<0 else [568,611,640,659,655,638,637,641,633,642,674,729]
    outerX=[388,358,327,302,286,281,271,243,214,151,97,43] if s<0 else [601,635,649,669,697,704,710,715,739,791,847,912]
    centerX=[490,488,488,489,491,493,494,494,492,489,487,486]
    frontD=[73,95,105,115,134,147,130,85,54,96,146,200] if s<0 else [59,69,83,99,102,111,101,96,92,117,152,218]
    midD=[7,2,16,19,23,10,-23,-54,-86,-71,-24,10] if s<0 else [-10,-18,-24,-27,-26,-43,-45,-46,-41,-16,4,23]
    rearD=[-82,-119,-156,-181,-193,-195,-215,-226,-246,-279,-320,-368]
    levels=[550,600,670,744,820,933,1056,1181,1319,1431,1490,1513]
    T=np.array([0,.049,.128,.205,.287,.403,.536,.668,.808,.924,.979,1.])
    c=splinekey=np.moveaxis(keyed(np.array([T,levels,frontX,outerX,centerX,frontD,midD,rearD]).T,True)(t),-1,0)
    y,x0,x1,x2,z0,z1,z2=c
    # x0 to x1 is foreground; x2 is the meridian seam at the rear.
    f=sat(u/.355)
    b=sat((u-.355)/.645)
    x=x0+(x1-x0)*np.sin(f*pi/2)+(x2-x1)*(1-np.cos(b*pi/2))
    z=z0+(z1-z0)*(.62*f+.38*f*f)+(z2-z1)*np.sin(b*pi/2)
    q=pi*(.213+.756*u)
    fold=(.68*np.sin(u*35.4+3*t+1.68*s)+.38*np.sin(u*59.2+t*5.6+s)+.16*np.cos(u*78.-19*t+2*s))
    r=smooth((t-.03)/.24)
    dr=fold*(2.+r*12.9+8*t*t)+pad
    swing=np.sin(t*10+u*5)*u*(1-u)*smooth((t-.16)/.60)*44
    x+=s*(np.sin(q)*dr+swing)
    z+=np.cos(q)*dr
    # Recess the waist edge on the user's hip side, and allow for the two differing leg arcs.
    x+=s*(5+13*bell((t-.21)/.16))*np.sin(pi*u)
    x+=s*(s>0)*bell((t-.16)/.097)*15*np.sin(pi*u)
    z-=s*(s>0)*28*bell((t-.14)/.118)*smooth((u-.26)/.43)
    z-=14*bell((u-.92)/.22)*smooth((t-.14)/.2)
    y=y+bell((u-.84)/.14)*t**6*(-18-9*s)+t**6*(3.9*np.sin(23*u+s)-10.4*bell((u-.32)/.1))
    x+=s*t**4*(13*np.cos(u*15+1.9*s)+7*np.sin(t*7+19*u))
    z+=t**5*19*np.sin(19*u+1.15*s)
    y+=linetrain(t,u)
    y+=22*bell((u-.864)/.13)*t**7
    y+=21*smooth((u-.235)/.28)*smooth((t-.7)/.30)
    # Both pattern pieces share a centre back seam all the way to the floor.
    join=smooth((u-.89)/.11)
    x=mix(x,x2-s*1.3,join)
    z=mix(z,z2-13*np.sin(t*6+1.1)-22*bell((t-.145)/.141),join)
    y=mix(y,keyed(np.array([T,levels]).T,True)(t)[...,0]+linetrain(t,1)+21*smooth((t-.7)/.30),join)
    y=1515.7-np.logaddexp(0,(1515.7-y)*.157)/.157+1.19*np.sin(17*u)*t**19-3.22*np.sin(26*u+2.5*s)**2*t**14
    y=mix(y,1514.98+1.31*np.sin(17*u)+.63*np.cos(29*u)*s,smooth((t-.965)/.035))
    if s>0:z-=14.3*bell((y-628.)/22.)*bell((x-631.)/23.)*smooth((z-12.)/29.)*smooth((y-610.)/14.)
    return vec3(x,y,z)
def linetrain(t,u):
    return 11.5*np.sin(pi*t)*np.sin(9*u+3*t)*smooth((t-.5)/.22)
def swatch(name,Q,mat,th=1.7,sd=1,flip=False):
    return ringmesh(name,Q,mat,sd,th,None,flip,wrap=False)
use('train')
for s in [-1,1]:
    t=lin(116)[:,None];u=lin(104)[None,:]
    Q=dullsatin(s,t,u)
    val=.925+.08*np.cos(t*23+u*26)+.037*np.cos(t*58-u*37)
    C=pal(t,['411220','781022','9e1326','7f0c21','9f1227','c12333','8d0b21'],[0,.15,.22,.44,.74,.952,1])
    C=Cmix(C,'300e20',smooth((u-.18)/.69)*.71)
    C=Cmix(C,'210d21',.97*bell((u-.168)/.142)*smooth((t-.15)/.36))
    C=Cmix(C,'301324',.892*bell((u-.705)/.292)*smooth((t-.37)/.23))
    C=Cmix(C,'b92f3f',.70*smooth((t-.87)/.18)*bell((u-.351)/.138))
    C=Cmix(C,'b31726',.64*bell((u-.069)/.037)*smooth((t-.56)/.16))
    ob=ringmesh('唐衣 • Split hem '+('L' if s<0 else 'R'),Q,'silk',1,3.2,'liner',s<0,C*val[...,None],False)
    bevel(ob,.76,2)
    for f,r,mat in [(0.,1.43,'maroon'),(.026,.87,'thread2'),(.043,.94,'gline'),(.225,.74,'thread')]:
        hem('唐衣 • Gilt piping',dullsatin(s,t,f,1.22)[:,0],mat,r)
    swatch('唐衣 • Border',dullsatin(s,t,np.linspace(.009,.036,7)[None,:],1.2),'antique',.74,1,s<0)
    hem('唐衣 • Floor edge',Q[-1],'maroon',1.86)
    # A turned strip of crimson silk inside the long, falling edge.
    t1=lin(115)[:,None]
    v=lin(32)[None,:]
    q=dullsatin(s,t1,.012+.155*v,-4.05)
    q[...,1]-=3.8*t1**9
    swatch('裏 • Turned inset',q,'liner',1.06,1,s<0)
    hem('裏 • Lining stitch',q[:,-1],'thread',.47)
# --- Upper sleeves, draped over the deltoid. Their cross sections turn at the elbow.
sleevekeys={
-1:[
(0,383,377,17, 43,-26,-4,6,2,54),
(.07,377,386,19, 46,-28,-4,6,2,54),
(.20,361,409,24, 45,-30,-6,6,1,51),
(.38,345,439,28, 47,-33,-7,5,-12,51),
(.55,329,464,34, 55,-22,-7,4,-23,54),
(.7,316,474,38, 55,-11,-10,12,-42,28),
(.82,314,477,54, 53,-10,-11,11,-54,4),
(.94,322,472,67, 48,-6,10,9,-55,-21),
(1,331,468,76, 43,-5,18,12,-58,-31)],
 1:[
(0,646,391,7, 48,-32,-5,7,0,53),
(.07,654,403,3, 48,-33,-6,8,1,55),
(.21,673,432,-9, 47,-34,-4,6,3,53),
(.34,696,464,-27, 45,-34,-4,2,10,56),
(.49,727,506,-56, 45,-40,-9,6,13,61),
(.60,742,539,-68, 51,-21,-9,10,-20,66),
(.72,742,561,-53, 57,13,-3,15,-57,42),
(.81,729,575,-26, 49,31,10,16,-66,17),
(.93,714,580,-6, 42,35,22,18,-48,21),
(1,695,595,6, 40,37,34,15,-50,17)]}
sleevefun={s:keyed(k,True) for s,k in sleevekeys.items()}
def armsilk(s,t,a,pad=0):
    vals=sleevefun[s](t)
    q,w,d=vals[...,:3],vals[...,3:6],vals[...,6:]
    w=w*V(s,1,1);d=d*V(s,1,1)
    n=np.sin(a)[...,None]*w+np.cos(a)[...,None]*d
    # stratified tension wrinkles
    flow=.032*np.sin(a*3.0-s)+.023*np.sin(a*5+t*5)+.036*np.cos(a*2.0+t*8)
    phase=t+flow
    rolls=(3.1*np.sin(phase*38+1.0*s)+1.45*np.sin(phase*83)+1.29*np.sin(t*99+np.sin(a*6))+1.6*np.sin(10*a+t*38))
    bulge=pad+.8*np.cos(9*a+6*t)+rolls*(.23+.86*bell((t-.42)/.27))+.9*np.cos(a*6-9*t)
    bulge+=2.2*bell((t-.031)/.019)+2.2*bell((t-.968)/.026)
    if s>0:
        bulge-=10.6*bell((t-.669)/.089)*bell((np.cos(a-.23)-1)/.15)
    return q+n+unit(n)*bulge[...,None]
use('coat')
for s in [-1,1]:
    a=phi(104)[None,:];t=lin(86)[:,None]
    Q=armsilk(s,t,a)
    C=pal(t,['431123','26121c','362231','1c151f','37212e','42182a','7e0f21','b11c30'],[0,.075,.24,.41,.603,.84,.93,1])
    C=C*(.92+.1*np.cos(4.6*a+2*t))[...,None]
    ringmesh('小袖 • Gathered silk',Q,'blackred',1,2.72,'aubergine',s<0,C)
    for h,mat,r in [(0,'thread',1.83),(.06,'antique',.87),(.175,'silkblack',1.12),(.21,'silkred',1.51),(.849,'maroon',1.21),(.96,'thread',.73),(1.,'pearl',2.9)]:
        hem('小袖 • Cords',armsilk(s,h,a,1.5)[0],mat,r,True)
    p=armsilk(s,np.linspace(.855,1,18)[:,None],a,1.26)
    ringmesh('小袖 • Cuff',p,'silkred',1,2.21,'maroon',s<0)
    p=armsilk(s,np.linspace(.164,.23,14)[:,None],a,2.76)
    ringmesh('小袖 • Arm band',p,'silkblack',1,1.73,None,s<0)
    z=armsilk(s,lin(9)[:,None]*.058+.166,a,3.21)
    for k in range(2):
        hem('撚紐 • Woven tie',armsilk(s,.195+.012*np.sin(14*a+k*pi),a,3.87+.88*np.cos(14*a+k*pi))[0],'cord' if k%2==0 else 'maroon',2.85,True)
# Hanging furisode falls; curved horizontally from the dark outer face, into a satin lining.
drapekey={
 -1:[(0,437,326,-1,36,28,-10),(.079,466,321,1,45,38,-5),(.147,515,327,23,53,45,1),(.221,569,330,83,58,52,-10),(.34,639,308,109,70,58,4),(.5,734,275,113,76,59,8),(.656,812,254,102,72,63,14),(.803,892,247,89,69,61,22),(1.,996,249,93,56,62,12)],
  1:[(0,488,721,-58,24,27,-11),(.084,541,741,-73,46,44,-10),(.164,598,733,-54,56,53,-11),(.24,667,716,14,66,67,-2),(.42,793,713,66,74,82,5),(.59,899,729,72,76,81,11),(.78,1023,745,82,76,76,9),(1,1146,756,82,66,59,2)]}
drapef={s:keyed(k,True) for s,k in drapekey.items()}
def fallcloth(s,t,u,pad=0):
    y,x0,z0,w,d,lean=np.moveaxis(drapef[s](t),-1,0)
    y=y+np.zeros_like(u)
    # open kimono flutter with shadowed lining behind an angled opening
    a=-1.09+u*5.46+s*.18*np.sin(t*5)
    a=a+.29*np.sin(t*6.6+.4*u)*t+.149*bell((t-.53)/.28)
    f=smooth((t-.07)/.26);k=smooth((t-.67)/.33)
    crease=.56*np.sin(21*u-4.8*t+.3*s)+.37*np.sin(43*u+7*t+s)+.16*np.cos(57*u-4*t)
    r=3+pad+crease*(4.2+9*f)+3.1*np.sin(a*7+t*9)*f+2.5*np.cos(21*t+11*u)*bell((t-.19)/.13)
    x=x0+s*((w+r)*np.sin(a)+lean*np.cos(a))
    x+=s*(32. if s>0 else 12.5)*bell((t-.333)/.155)
    x+=s*(5.4*np.sin(11*t+2+u*2))*f
    # the inside lower corners fall to two unequal swallow-tail points
    x+=s*f*(4.8*np.sin(11*t+3*a)+k*(-23.1+12.48*np.sin(4.1*a)))
    z=z0+(d+r)*np.cos(a)+11*np.sin(t*6.6)*f
    y+=k*((-113 if s<0 else -139)+139*np.sin(u*pi*1.27)**2+14*np.sin(5*u*pi))+19*np.sin(a-.4)*smooth(t/.35)*.55
    y+=12*np.sin(pi*u)*smooth(t/.17)*bell((t-.23)/.12)
    z+=12*np.cos(t*6+1.41*s)*f
    return vec3(x,y,z)
for s in [-1,1]:
    t=lin(114)[:,None];u=lin(109)[None,:]
    Q=fallcloth(s,t,u)
    C=pal(t,['291824','2e1621','1d111b','32202b','220e1e','53202c','8d2330'],[0,.096,.32,.56,.69,.904,1])
    C=Cmix(C,'9a0b22',.94*bell((u-.017)/.061))
    C=Cmix(C,'81122a',.58*bell((u-.098)/.071)*bell((t-.29)/.36))
    C=Cmix(C,'280f1b',.77*bell((u-.67)/.22))
    C=C*(.95+.098*np.cos(13.66*u+15*t))[...,None]
    ob=ringmesh('振袖 • Furisode falls',Q,'blackred',1,3.39,'liner',s<0,C,False)
    bevel(ob,.72,2)
    hem('振袖 • Scalloped hem',Q[-1],'thread',1.37)
    for i,mt in [(0,'silkred'),(-1,'maroon')]:hem('振袖 • Red roll',Q[:,i],mt,2.21)
    hem('振袖 • Thread line',fallcloth(s,t,.044,1.78)[:,0],'thread',.87)
    Q=fallcloth(s,lin(83)[:,None],lin(38)[None,:]*.62+.364,-10.)
    Q[...,1]+=lin(83)[:,None]**3*48.
    Q[...,0]+=s*lin(83)[:,None]**2*4.75
    swatch('袖裏 • Lining',Q,'liner',2.34,1,s<0)
    hem('袖裏 • Piping',Q[-1],'silkred',1.89)
# obi: raised at one side, intersecting folded layers
use('obi')
def obiP(t,a,pad=0):
    f=np.cos(a);u=np.sin(a)
    y=473+15*f+10*u+(90+5.3*np.cos(2*a))*t
    y+=4.9*np.sin(2*a+.41+t*2)+2.7*np.sin(t*3+u)
    px=14-2.3*np.sin(pi*t)+1.7*np.sin(11*t+a)*smooth((t-.7)/.3)
    return midring(y,a,px+pad,px+12+6*np.cos(t*1.6)+4*bell((t-.15)/.12)+pad)
a=phi(178)[None,:];t=lin(36)[:,None]
oo=obiP(t,a)
C=pal(t,['0e0b11','22111b','342026','231421','35212f','180f18','33202a'],[0,.08,.23,.35,.69,.83,1])
ob=ringmesh('帯 • Pleated satin',oo,'blackred',1,4,'maroon',False,C)
for f in [0,.11,.81,.95,1.]:
    hem('帯 • Edging',obiP(f,a,1.6)[0],'silkblack',2.21,True)
def goldband(t,a,pad=0):
    return obiP(.20+t*.537+.026*np.sin(a*3.+2.8*t),a,3.29+pad)
Q=goldband(t,a)
C=Cmix('9e4523','f5bf6d',.65+.184*np.sin(34*a+18*t)*np.sin(31*a-18*t)+np.cos(15*a+14*t)*.13)
ob=ringmesh('錦 • Obi brocade',Q,'foil',1,2.1,'antique',False,C)
for f in (0.,1.):hem('錦 • Brocade selvedge',goldband(f,a,.35)[0],'gline',1.43,True)
for i in range(3):
    a=phi(416)[None,:];o=2*pi/3*i
    pa=obiP(.52+.033*np.sin(31*a+o-.3)+.014*np.cos(a),a,10+3.52*np.cos(31*a+o))[0]
    hem('帯締 • Braided obi cord',pa,['maroon','cord','silkblack'][i],4.68,True)
# front drape over high-cut foundation
use('tab')
def project_grid():
    with np.load(WORK/'undersculpt.npz') as data:
        vs=data['vs']
        x,y,z=vs.T
        x,y,z=vs[(y>598)&(y<839)&(x>=350)&(x<655)&~((y<657)&(z>0)&(x>542))].T
    r=np.zeros((245,309),'f')-200
    np.maximum.at(r,(np.rint(y-598).astype(int),np.rint(x-350).astype(int)),z)
    return gaussian_filter(maximum_filter(r,(3,3)),1.2)
frontchart=project_grid()
def bodyfront(x,y):
    x,y=np.broadcast_arrays(x,y)
    r=map_coordinates(frontchart,[(y-598).ravel(),(x-350).ravel()],order=1,mode='nearest').reshape(y.shape)
    return mix(trunkF(x,np.minimum(694,y),.55),r,smooth((y-650)/12.))
apronK=keyed([
(0,547,491,75,96,59,-3),
(.11,578,490,91,101,57,-4),
(.22,610,491,105,112,51,-7),
(.32,633,490,107,114,39,-10),
(.45,670,488,93,113,20,-12),
(.57,703,491,74,116,6,-22),
(.65,729,499,55,117,-4,-29),
(.72,751,504,40,126,-5,-22),
(.83,787,516,24,143,-2,-12),
(.93,827,521,14,158,-1,-7),
(1.,849,515,.18,170,0,0)],True)
def apron(t,u,pad=0):
    y,xc,w,cz,delta,tw=np.moveaxis(apronK(t),-1,0)
    crease=bell((t-.23)/.21)
    x=xc+w*u
    y=y+12*u+u*u*(4.8*np.cos(5*t))+2.1*np.sin(3*u+13*t)*crease
    z=cz+tw*u-delta*(.5*u*u+.5*u**4)+1.9*np.sin(13*u-17*t)*crease+1.2*np.cos(41*t+9*u)*crease
    z+=1.4*np.sin(9*u+6*t)+pad-3.1*bell((u-.78)/.37)*bell((t-.32)/.11)
    return vec3(x,y,z)
t=lin(94)[:,None];u=np.linspace(-1,1,78)[None,:]
Q=apron(t,u)
slope=.82-.63*smooth((t-.22)/.65)
C=Cmix('261623','3c2332',.8*bell((t-.21)/.3)+.16*np.cos(6*u))
C=Cmix(C,'971424',smooth((np.abs(u)-slope)/.085))
C=Cmix(C,'570b20',.39*bell((np.abs(u)-.92)/.09))
ob=ringmesh('前垂 • Vermilion tabard',Q,'blackred',1,2.4,'liner',False,C,False)
for s in [-1,1]:
    for f,mat,r in [(.97,'antique',2.17),(.95,'gline',1.21),(.90,'thread',.53),(.99,'maroon',1.05)]:
        hem('前垂 • Glint',apron(t,s*f,1.44)[:,0],mat,r)
    hem('前垂 • Stitching',apron(t,s*(slope+.04),.76)[:,0],'maroon',.72)
    # frontal garter
    use('garter')
    v=lin(40)[:,None]
    a0=.52 if s<0 else -.02
    zz0=776 if s<0 else 796
    u2=np.linspace(-1,1,8)[None,:]
    start=V(421,605,97) if s<0 else V(589,610,60)
    a=a0+.074*u2
    yy=wale(s,a)
    end=legcloth(s,a,yy+7,5.6)
    x0=start[0]+u2*5.34
    x=mix(x0,end[None,0,:,0],v)
    y=mix(start[1],yy+7,v)
    # A slight outward bow follows the curve of the thigh
    z=mix(start[2],end[None,0,:,2],v)+np.sin(pi*v)*(4.9 if s<0 else 6.4)
    if s<0:z+=2.2*bell((y-747)/28)
    else:z+=7.45*bell((y-748)/31)
    # Keep the ends under the clasps, and slide the middle of the strap
    # against the finished thigh instead of piercing it on the bias cut.
    cloth=bodyfront(x,y)
    minz=cloth+4.16+3.*(1.-smooth((y-655)/28))
    tension=np.sin(v*pi)**2
    z=mix(np.maximum(z,minz),minz+.85,tension*.65)
    # Raise the woven strap locally where it crosses the bound seam.
    z+=4.88*bell((y-723)/24) if s<0 else 6.67*bell((y-659)/23)
    z=mix(z,end[0,:,2],smooth((v-.975)/.025))
    p=vec3(x,y,z)
    ringmesh('絹 • Garter ribbon',p,'silkblack',1,1.8,'liner',False,wrap=False)
    for i in (0,-1):hem('織 • Woven seam',p[:,i]+Z*.32,'brow',.23)
    ax=unit(p[0,-1]-p[0,0])
    topc=p[0,3]+Z*2.75
    orient=rot(Y,-.48 if s<0 else .69)
    ell('留 • Garter keeper',topc,(12.4,14.8,4.85),'silkblack',orient,n=26)
    tor('留 • Keeper bezel',topc+Z*4.31,orient@X*7.1,Y*8.3,1.17,'antique')
    for j in (-1,1):hem('留 • Ribbon gilt',p[4:9,0 if j<0 else -1]+Z*.53,'gline',.56)
    ell('留 • Garnet',topc+Z*5.67,3.18,'ruby',n=18)
    use('tab')
# slim crossed train streamer on the near leg
q=spline([(596,601,70,18,5),(578,644,98,22,5),(549,698,110,22,4),(531,765,137,20,4),(521,818,168,14,4),(512,891,196,7,3),(506,958,193,.16,.16)],57)
tube('比翼 • Split streamer',q,'silkred',n=26,sd=1)
tq=tubepts(q,32)
hem('金 • Streamer welt',tq[:,26],'gline',1.2)
hem('金 • Streamer welt',tq[:,6],'thread',1.03)

# Fitted knit over instep, clipped at the toe opening
def stockingfoot(s):
    use('hosiery')
    org,rf=footT(s)
    with np.load(WORK/'undersculpt.npz') as g:
        bv=g['vs'];bf=g['faces']
        mask=(bv[:,1]>1290)&(s*(bv[:,0]-453)>0)
        pieces=bf[mask[bf].all(axis=1)]
        ix,fa=np.unique(pieces.ravel(),return_inverse=True)
        fa=fa.reshape(-1,4);vs=bv[ix]
    op=mesh('足袋 • Open toe silk',vs,fa,'stocking')
    me=op.data
    bm=bmesh.new();bm.from_mesh(me)
    k=-29 if s<0 else -18
    cut=org+rf@V(0,0,107)
    cut2=org+Y*k
    def plane(p,n):
        geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
        bmesh.ops.bisect_plane(bm,geom=geom,dist=.000001,plane_co=W(p),plane_no=unit(W(n)-W(O)),clear_outer=True,clear_inner=False)
    plane(cut,rf@Z)
    plane(cut2,-Y)
    bm.normal_update()
    for vv in bm.verts:vv.co+=vv.normal*(1.62*M)
    bm.to_mesh(me);bm.free();me.update()
    vs=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get("co",vs)
    xyz=(B(vs.reshape(-1,3))-org)@rf
    color=Cmix('27111e','704655',.55*bell(xyz[:,0]/21)+.06*bell((xyz[:,2]-19)/38))
    vpaint(me,color)
    solid(op,1.16)
    at=phi(72)
    hem('足袋 • Toe welt',instep(s,106.5,at,1.95),'silkblack',1.48,True)
    hem('足袋 • Welt stitch',instep(s,103,at,1.87),'liner',.53,True)
# The lacquer platform is sculpted to the arch and stands on the same ground plane.
def geta(s):
    use('shoes')
    o,rf=footT(s)
    a=phi(110)[None,:]
    xr=np.sin(a)*38.75*(1+.093*np.cos(a))
    z=61+102*np.sign(np.cos(a))*np.abs(np.cos(a))**.84
    def arch(r):
        return o[1]+58.83+44.36*smooth((r-25)/84)+.56*np.sin(r*.067)+.36-.81*bell((r-138)/20)
    def shape(a,fac=1):
        x=np.sin(a)*39.0*(1+.099*np.cos(a))
        z=61+102*np.sign(np.cos(a))*np.abs(np.cos(a))**.84
        x*=1-.075*bell((z-50)/32)
        return x*fac,61+fac*(z-61)
    v=lin(25)[:,None];fw=1-.118*v+.032*bell((v-.09)/.066)+.015*bell((v-.96)/.064)
    xx,zz=shape(a,fw)
    y=mix(arch(zz),1518.,v)
    Q=o+vec3(xx,y-o[1],zz)@rf.T
    ob=ringmesh('木屐 • Lacquer platform',Q,'heel',1,0)
    for high in [True,False]:
        v1=lin(14)[:,None];v1[0]=.0002
        xx,zz=shape(a,v1*(fw[0,0] if high else fw[-1,0]))
        y=arch(zz) if high else zz*0+1518.
        P=o+vec3(xx,y-o[1],zz)@rf.T
        ringmesh('木 • Carved footbed',P,'sole' if high else 'silkblack',1,0,flip=not high)
    for i,mat,r in [(0,'heel',2.25),(1,'gline',.86),(2,'maroon',.97),(-2,'antique',.82),(-1,'heel',1.78)]:
        hem('高台 • Inlaid band',Q[i],mat,r,True)
    # V-shaped thongs rest just before the open toes
    for k in (-1,1):
        ctrl=V([(-13.3*s,100,134,2.26,2.3),(-12*s,80,129,5.43,3.1),(-7*s+14*k,71,117,7.5,2.9),(25*k,65,107,7.1,3.4),(34*k,74,89,7.35,3.5),(35*k,88,79,5.95,3.38)])
        ctrl[:,:3]=o+ctrl[:,:3]@rf.T
        P=spline(ctrl,30)
        Q=tubepts(P,24,ref=rf@-Y)
        ringmesh('鼻緒 • Vermilion thong',Q,'silkred',1)
        hem('鼻緒 • Gilt line',Q[:,4],'thread',.73)
        hem('鼻緒 • Gilt line',Q[:,19],'thread',.73)
    c=o+rf@V(-12*s,80.6,130.8)
    ell('鼻緒 • Pearl stud',c,(5.3,5.7,4.8),'gold',rf,n=16)
    ell('鼻緒 • Garnet',c+rf@V(0,-1.5,3.1),3.75,'ruby',n=16)
    cuffY=1297 if s<0 else 1322
    def k0(u):
        return leg(s,cuffY+13.0*u+9*np.cos(a),a,4.2)
    Q=k0(lin(6)[:,None])
    ringmesh('足輪 • Lacquer ankle ties',Q,'cord',1,2)
    for i in (0,-1):hem('足輪 • Gilt',Q[i],'thread',.86,True)
    # thin back stays
    line('留 • Leather stay',[k0(.5)[0,55],o+rf@V(0,-12,-27),o+rf@V(0,25,-33),o+rf@V(0,62,-37)],3.1,'silkred',s=30)
    return Q[3,0]+2*Z
ankleStuds={}
for ss in [-1,1]:
    stockingfoot(ss)
    ankleStuds[ss]=geta(ss)

