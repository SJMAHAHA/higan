# Low black lacquer stand with an inlaid wave pattern.
# All coordinates are in the same model space as the shoe footbeds.
use(STAGE)
cxp,czp=492.,-50.
rxp,rzp=522.,449.
def ellipse_path(a,y,edge=0):
    return vec3(cxp+np.sin(a)*(rxp+edge),y,czp+np.cos(a)*(rzp+edge))
ap=phi(288)[None,:]
pr=V([(1517.72,-8.1),(1517.93,-5.0),(1518.42,-2.7),(1519.33,-.92),
      (1520.66,-.15),(1522,0.),(1524,0.),(1525,-1.28),(1525.7,-3.88),(1526.61,-4.5),
      (1537.1,-4.5),(1538.,-3.87),(1538.7,-.6),(1541.,-.5),(1542.6,-2.1),(1543.92,-6.2),
      (1544.3,-16.),(1545.1,-18.5),(1546.14,-19.41),(1550.39,-19.39),(1552.,-21.),(1552.5,-24.)])
Q=ellipse_path(ap,pr[:,0,None],pr[:,1,None])
wal=surf('漆黒 • Carved stand',Q,'lacquer',sd=1)
for i,r,mat in [(1,.79,'gline'),(4,.64,'antique'),(7,1.15,'lacquerred'),(9,.39,'thread'),(10,.39,'thread'),(12,1.,'lacquerred'),(15,.41,'antique'),(19,.71,'lacquerred')]:
    hem('輪 • Fine lacquer line',Q[i],mat,r,True)
for top in [True,False]:
    edge=(-8. if top else -23.8)
    height=1517.73 if top else 1552.5
    t=lin(23)[:,None]
    P=vec3(cxp+(rxp+edge)*t*np.sin(ap),height,czp+(rzp+edge)*t*np.cos(ap))
    surf('鏡 • Black lacquer' if top else '影 • Foundation',P,'lacquer' if top else 'silkblack',True,flip=not top)
for k,r,mat in [(15.8,1.1,'antique'),(19.,.64,'thread'),(29.1,.69,'lacquerred'),(68.,.47,'antique')]:
    hem('鏡 • Gold inlay',ellipse_path(ap[0],1517.53,-k),mat,r,True)
waves=Lines('青海波 • Nested waves','antique',1,shadow=False)
rivets=Batch()
for j in range(118):
    a0=j*tau/118
    for k in range(3):
        a=lin(17)*pi
        dx=(.5-.144*k)*np.cos(a)
        yy=1536.98-(8.34-k*2.38)*np.sin(a)
        waves.add(ellipse_path(a0+dx*tau/118,yy,-4.26),.39 if k else .51)
    cball(rivets,ellipse_path(a0+pi/118,1530.63,-4.44),1.11,n=8)
rivets.finish('青海波 • Dots','gline')
# Fallen petals are tiny cupped surfaces rather than textured planes.
def sakurapetal(pos,angle,size,kind=0):
    t=lin(14)[:,None]
    b=np.linspace(-1.,1.,11)[None,:]
    w=(.35+.36*t)*(.012+np.sin(t*pi*.962)**.67)
    x=b*w
    z=t-.21*bell(b/.28)*t**4
    y=-(.157*b*b*np.sin(t*pi)+.16*t**2+.24*bell(t/.29)+.095*t)-.06*t*b
    Q=(vec3(x,y,z)*size)@rot(Y,angle).T
    Q[...,1]-=Q[...,1].max()+.39
    Q+=pos
    C=pal(t,[('88172a','c3384e','ff8c94'),('a64264','e887a2','ffe1d8'),('63162e','a5112a','d33247')][kind])
    ob=surf('花吹雪 • Falling cherry',Q,'petal',False,C,sd=1)
    solid(ob,.47)
    return ob
pg=random.Random(51)
for j in range(41):
    ag=pg.choice([.38,-.31,-.16,1.17,-1.09,2.14,3.8,5.31])+pg.uniform(-.28,.28)
    radius=pg.uniform(.53,.968) if abs(ag)<.95 else pg.uniform(.843,.958)
    x=cxp+sin(ag)*rxp*radius
    z=czp+cos(ag)*rzp*radius
    typ=pg.choice([0,1,1,2,2])
    sakurapetal(V(x,1517.81,z),pg.random()*tau,pg.uniform(8.2,19.8),typ)

