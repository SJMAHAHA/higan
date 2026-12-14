def diamond(c,w,h,depth=2.2,r=0,mat='gline',drop=False):
    c=V(c);R=rot(Z,r)
    p=[(0,-h,0),(w,0,0),(0,h,0),(-w,0,0),(0,0,depth*1.85),(0,0,-depth*.82)]
    if drop:p[0]=(0,-h*.48,0);p[4]=(0,-h*.05,depth*1.96)
    f=[]
    for j in range(4):
        f.append((j,4,(j+1)%4));f.append((j,(j+1)%4,5))
    ob=mesh('菱 • Faceted clapper',V(p)@R.T+c,f,mat,sm=False)
    bevel(ob,.36,2)
    tor('菱 • Clasp',c+R@V(0,-h*.68,0),R@X*w*.39,R@Y*w*.43,max(.49,w*.14),'gold',22)
    return ob
def suzu(c,r,ang=.12,pitch=.18,yaw=0):
    # hollow bell around a dark cavity. The keyholes and the slot are negative space.
    c=V(c);B=rot(Z,ang)@rot(Y,yaw)@rot(X,pitch)
    def tf(v):return c+np.asarray(v)@B.T*r
    ell('鈴 • Shadow cavity',c,r*.908,'cut',B,n=36)
    a=phi(80)[None,:];h=np.linspace(-1.5706,-.034,36)[:,None]
    Q=tf(vec3(np.cos(h)*np.sin(a),np.sin(h),np.cos(h)*np.cos(a)))
    ringmesh('鈴 • Upper shell',Q,'gold',1,.059*r,'antique')
    for i in [-1,1]:
        # rounded two keyhole ends
        yy=np.r_[lin(8)*.142,.143,.147,.152,.165,.185,.222,.26,.30,.33,.37,.395,.411,.424,.431,.437,.441,.45,np.linspace(.459,.98,33),.991,.996,.99855,.9998][:,None]
        rad=np.sqrt(1-yy**2)
        cut=np.sqrt(np.maximum(0,.142**2-(yy-.29)**2))
        cut=np.maximum(cut,smooth((yy-.22)/.095)*.038)
        k=np.arcsin(np.clip(cut/rad,0,.999))
        a=k+(pi-2*k)*lin(56)[None,:]
        Q=tf(vec3(i*np.sin(a)*rad,yy,np.cos(a)*rad))
        shell=ringmesh('鈴 • Slotted shell',Q,'gold',1,.062*r,'antique',i<0,wrap=False)
        bevel(shell,.011*r)
    for ypos,rad,mt,w in [(-.053,1.001,'antique',.041),(-.121,.993,'gline',.024),(-.018,1.018,'gold',.059),(-.013,1.053,'gline',.025),(.044,1.,'antique',.019)]:
        tor('鈴 • Rolled lip',tf((0,ypos,0)),B@X*(rad*r),B@Z*(rad*r),r*w,mt,76)
    tor('鈴 • Bail',tf((0,-1.05,0)),B@X*(.164*r),B@Y*(.21*r),.056*r,'gold',32)
    ell('鈴 • Crown',tf((0,-.971,0)),V(.237,.102,.237)*r,'gold',B,n=22)
def knotflower(c,r,n=5,angle=.2,stretch=1.,faceangle=0):
    c=V(c);R=rot(Y,faceangle)@rot(Z,angle)
    for j in range(n):
        a=tau*j/n
        t=lin(38)
        x=.286*np.sin(t*tau)*np.sin(t*pi)**.52
        y=.093+.845*np.sin(t*pi)**1.48
        z=.091*np.sin(tau*t)
        p=c+(vec3(cos(a)*x+sin(a)*y,(-sin(a)*x+cos(a)*y)*stretch,z)@R.T)*r
        line('梅結 • Cord petal',p,.093*r,'cord',res=3)
        line('梅結 • Glint',p+R@Z*(.081*r),.016*r,'cherry',res=1)
        line('梅結 • Gold edging',p-.051*R@V(sin(a),cos(a),-.96)*r,.018*r,'gline',res=1)
    ell('梅結 • Heart',c+R@Z*r*.076,V(.225,.221,.177)*r,'cherry',R,n=20)
    tor('梅結 • Heart bezel',c+R@Z*r*.155,R@X*(.174*r),R@Y*(.174*r),.031*r,'gold',28)
    ell('梅結 • Garnet',c+R@Z*r*.22,.113*r,'ruby',R,n=16)
def tassel(p,q,r,white=False):
    p,q=V(p),V(q)
    tang=unit(q-p);w=unit(cross(tang,Z));D=unit(cross(w,tang))
    # Silk is gathered at the top and opens under the weight of the brush
    tint=['b07e88','f7e2e5','ffefea','e2a9b3'] if white else ['610917','9f0c1b','d11929','6f0913']
    t=lin(17)[:,None];a=phi(54)[None,:]
    b=a+t*.13
    f=(.36+.61*np.sin(t*1.62)**.88)*(.928+.066*np.sin(17*b)+.041*np.cos(11*b))
    def surfaceat(t,a,h):
        return p+(q-p)*t[...,None]+(np.sin(a)[...,None]*w+np.cos(a)[...,None]*D)*(r*h)[...,None]+w*r*.19*np.sin(t*pi)[...,None]
    Q=surfaceat(t,a,f)+t[...,None]**5*np.sin(14*a)[...,None]*r*.087*tang
    C=pal(t,tint,[0,.2,.67,1])*(.896+.183*np.sin(17*b)+.093*np.cos(11*b))[...,None]
    surf('房 • Silk tassel',Q,'silk',True,C,sd=1)
    strd=Lines('房 • Unspun threads','hairlite' if white else 'cherry',1)
    strd2=Lines('房 • Thread shadows','shadow' if white else 'maroon',1)
    for j in range(40):
        t0=lin(9)*random.uniform(.984,1.044)
        a0=np.full_like(t0,j/40*tau)-t0*.12
        rad=np.maximum(.3,.36+.61*np.sin(t0*1.62)**.88)*random.uniform(.92,1.033)
        P=surfaceat(t0,a0,rad)
        (strd2 if j%3 else strd).add(P,r*random.uniform(.01,.039))
    ell('房 • Cut ends',q,V(r*.935,r*.095,r*.935),'shadow' if white else 'maroon',np.stack((w,tang,D),axis=-1),n=31)
    ell('房 • Knot',p-tang*r*.21,V(.493,.60,.49)*r,'pearl' if white else 'cord',n=20)
    for k,mt in enumerate(['gold','gline','antique']):
        tor('房 • Ring',p+tang*r*(k*.105+.064),w*r*(.386+.042*k),D*r*(.386+.042*k),.073*r,mt,25)
def strand(pts,r=1.8,beads=(.58,.76,.83),size=3.65):
    p=spline(pts,61)
    line('組紐 • Pendant',p,r,'maroon')
    for j,t in enumerate(beads):
        c=p[round(t*(len(p)-1))]
        ell('瑪瑙 • Bead',c,size*(.73 if j%2 else 1.),'gline' if j%2 else 'ruby',n=16)
def bow(c,scale=1.,angle=0):
    # Looped ribbon with contrasting edges and a knotted, tighter inner cord.
    R=rot(Z,angle)
    def pt(p):return V(c)+V(p)@R.T*scale
    for s in [-1,1]:
        P=V([(s*4,-1,-5,6,4),(s*19,-14,0,9,5),(s*37,-22,1,9,5),(s*51,-18,3,8,5),(s*56,-5,7,8,6),(s*49,12,10,10,5),(s*36,18,8,12,6),(s*17,12,6,9,6),(s*2,4,6,6,4)])
        P[:,:3]=pt(P[:,:3]);P[:,3:5]*=scale
        P=spline(P,57)
        Q=tubepts(P,22)
        C=pal(lin(57)[:,None],['5b0d1b','c11a2e','861124','db2835','690b1e','ae1425','430817'])
        surf('結 • Folded bow silk',Q,'silk',True,C,sd=1)
        for ii,mt in [(4,'antique'),(19,'gline'),(20,'cherry')]:hem('結 • Selvedge',Q[:,ii],mt,.83*scale)
        small=pt([(s*6,-1,12),(s*25,-10,13),(s*42,-9,14),(s*44,4,15),(s*29,10,14),(s*9,3,18)])
        line('結 • Inner cord',small,3.4*scale,'maroon',s=42)
        line('結 • Inner gold',small+1.42*Y*scale+Z*3.03*scale,.63*scale,'gold',s=42)
        line('結 • Inner thread',pt([(s*4,-3,10),(s*25,5,16),(s*38,4,18),(s*42,-1,17)]),1.89*scale,'cord',s=32)
    ell('結 • Knot',pt([0,0,13]),V(12,14,11)*scale,'cherry',R,n=35)
    for j in range(4):
        a=phi(40)
        p=vec3((j-1.5)*3.25+2.3*np.sin(a+j*.91),12.85*np.sin(a),13+10.4*np.cos(a))
        line('結 • Binding',pt(p),1.93*scale,'cord' if j%2 else 'maroon',True)
def spider_lily(p,rad=44):
    c=V(p)
    R=rot(Z,-.21)@rot(Y,.21)@rot(X,.26)
    def tf(q):return c+q@R.T*rad
    ell('曼珠沙華 • Calyx',c,(.52*rad,.48*rad,.32*rad),'maroon',R,n=26)
    hi=Lines('花脈 • Tip veins','petallite',1,shadow=False)
    # Curling, recurved lycoris petals are folded sheets with a gilded keel.
    for layer,count in enumerate([13,12,10,7]):
        for j in range(count):
            a=j*tau/count+layer*1.77+random.uniform(-.115,.115)
            e=V(cos(a),sin(a),0);w=V(-sin(a),cos(a),0)
            L=(1.-layer*.17)*random.uniform(.89,1.12);lift=.03+layer*.125
            k=1 if j%3<2 else -1
            bend=random.uniform(.77,1.13)
            path=V([.026*e+Z*lift,.37*e*L+Z*(.32+lift),.76*L*e+.15*L*w*k+Z*(.48+lift+layer*.02),
                    .94*e*L+.19*L*w*k+Z*(.24+lift),.847*e*L+.06*L*w*k+Z*(.066+lift),
                    .98*e*L-.108*w*L*k+Z*(.147+lift)])*bend
            ts=lin(28)[:,None];u=np.linspace(-1.,1.,10)[None,:]
            ph=ts*1.7+1.3*j
            center=spline(path,28)
            T=unit(np.gradient(center,axis=0))
            W0,D0=frame(T,e)
            tilt=(.29+.75*np.sin(ts*4.2+layer))*k+.34*layer
            W0=unit(w[None,:]-T*np.sum(T*w,axis=1)[:,None]);D0=unit(cross(W0,T))
            W1=np.cos(tilt)*W0+np.sin(tilt)*D0;D1=np.cos(tilt)*D0-np.sin(tilt)*W0
            h=(np.sin(pi*ts)**.71+.015)*(.102+.047*np.sin(ts*pi*1.94))*(1-.056*layer)*random.uniform(.89,1.24)
            width=h*(1+.084*np.cos(31*ts+u*1.93))
            P=center[:,None,:]+W1[:,None,:]*(u*width)[...,None]+D1[:,None,:]*((.48*u*u+.126*bell(u/.2))*h)[...,None]
            tint=pal(ts,['34071a','5b081e','ab1323','700718','eb3139'],[0,.16,.37,.68,1])
            C=Cmix(tint,'ee4849',.286*bell((u-.875)/.16)+.14*bell(u/.16))
            pet=surf('彼岸花 • Recurved petal',tf(P),'petal',False,C,sd=1)
            solid(pet,.48,0)
            hi.add(tf(P[:,0]),np.sin(ts[:,0]*pi)*.25)
    stam=Lines('蕊 • Arching filaments','cord',2)
    pollen=Batch();stars=Batch()
    for j in range(26):
        a=j*tau/26+random.uniform(-.15,.15)
        L=random.uniform(1.42,2.0) if cos(a)>-.52 else random.uniform(1.15,1.66)
        w=V(-sin(a),cos(a),0);e=V(cos(a),sin(a),0);sign=-1 if j%4==0 else 1
        s=L*random.uniform(.32,.57)
        p=V([[0,0,.04],e*.36+Z*.3,e*(L*.61)+w*.061*sign+Z*.38,e*(L*.89)+w*s*.35*sign+Z*.41,e*L+w*s*.67*sign+Z*.49,e*L*.975+w*s*.91*sign+Z*.65])
        p[:,2]+=random.uniform(-.24,.24)*lin(6)
        p=tf(spline(p,30))
        avoid=smooth((p[-1,1]-154)/40)*smooth((609-p[-1,0])/41)
        p+=avoid*(lin(30)[:,None]**2.2)*V(18,-38,-6.)
        stam.add(p,np.linspace(.85,.52,30))
        D=unit(p[-1]-p[-2])
        W0=unit(cross(D,Z));D0=unit(cross(W0,D))
        cball(pollen,p[-1],[1.29,3.13,1.16],n=12,basis=np.stack((W0,D,D0),axis=-1))
        cball(stars,p[-1]+D*1.17+Z*.85,.63,n=8)
    pollen.finish('紅 • Anther','cherry');stars.finish('花粉 • Dust','thread2')
    for i in range(26):
        a=random.random()*tau;b=random.uniform(.14,.68)
        q=V(cos(a),sin(a),0)*b
        p=V([[0,0,.05],q*.71+Z*.6,q+Z*random.uniform(.77,1.0)])
        line('金蕊 • Anther',tf(p),.34,'gold',s=9,res=1)
        ell('金蕊 • Pollen',tf(p[-1]),.95,'gline',n=12)

