use(EARS)
for side in [-1,1]:
    q=side
    # Pinna cross section, asymmetric and cupped toward the gaze.
    # inner x, outer x, depth at centre, convexity, hollow
    ear=keyed([(-195,80.4,81.,-34.5,.36,.0),(-173,70.6,86,-27,5,6),(-145,50.5,94.6,-21,14,14),(-126,37.2,99.8,-18,18,21),(-101,32,101,-13,23,26),(-84,40,100,-11,24,22),(-63,56,92,-10,22,8),(-53,68,78,-6,9,1),(-48,72,72.1,-4,.35,0)],True)
    y=(-195+147*lin(64))[:,None]
    a=phi(80)[None,:]
    inner,outer,d,bulge,hollow=np.moveaxis(ear(y),-1,0)
    x=(inner+outer)*.5+np.sin(a)*(outer-inner)*.5
    z=d+np.cos(a)*bulge+np.sin(a)*3.5-hollow*smooth((np.cos(a)-.27)/.67)
    base=pal(y,['4e263b','7f5563','eac6ce','f8edf1','ceacbf'],[-195,-182,-146,-94,-48])
    shade=pal(y,['592236','8c4b58','e6949a','b0536c','722e48'],[-195,-161,-116,-82,-48])
    ink=Cmix(base,shade,smooth((np.cos(a)-.405)/.348))
    ink=Cmix(ink,'7c4458',.383*bell((np.cos(a)-.731)/.115))
    ink=Cmix(ink,'5e3042',.726*bell((np.sin(a)-.963)/.068)*smooth((-y-94)/74.))
    ink*= (1+.05*np.sin(21*a+y*.04)+.069*np.sin(39*a+.72*np.sin(y/14.)))[...,None]
    ink*=1-.24*(smooth((np.abs(np.sin(a))-.93)/.07)*(1.-smooth((y+188)/80)*.75))[...,None]
    earP=H(vec3(side*x,y,z))
    surf('天耳 • Velvet ears',earP,'velvetfur',True,ink,side<0,1)
    for h in [-1,1]:
        ys=np.linspace(-194,-76,10)
        vals=ear(ys);xx=vals[:,0] if h<0 else vals[:,1]
        w=np.sin(lin(10)*pi)**.85*V([1,3.2,5.2,6.1,7.3,7.8,7.3,7.3,5.4,2.5])+.10
        xx-=w*.58*h
        pp=np.c_[q*xx,ys,vals[:,2]+vals[:,3]*.73+3.5*h,w,w*.68]
        hairGrid=L(pp,22,40,tone=3,detail=2,tag='霜 • Ear ruff')
        for g in range(13):
            h0=random.uniform(-166,-92);l=random.uniform(12,28)
            ys=np.array([h0,max(-194,h0-l*.56),max(-195,h0-l)])
            vals=ear(ys);xx=vals[:,0] if h<0 else vals[:,1]
            pp=np.c_[q*(xx+V(-2,0,random.uniform(1,5))*h),ys,vals[:,2]+vals[:,3]*V(.62,.48,.15)+3*h,[1.67,.96,.024],[1.02,.71,.017]]
            L(pp,9,10,tone=3,detail=0,tag='狐耳 • Fur point')
    # A compact velour lining surrounded by smaller, fanned fur tufts.
    furry=Batch()
    lowhair=Lines('耳羽 • Inner shadow','shadow',0,shadow=False)
    hilo=Lines('耳羽 • White hairs','hairlite',0,shadow=False)
    earink=Lines('耳羽 • Rim hairs','hairink',0,shadow=False)
    eg=random.Random(783+side)
    def tuft(ctrl,lt,clr,bias=0,ink=False):
        g=spline(ctrl,16)
        u=lin(len(g))
        w,d=frame(np.gradient(g[:,:3],axis=0),Z)
        a=phi(12)[None,:]
        b=a+(u[:,None]*.66)*bias
        radii=g[:,3,None,None]*(1+.12*np.sin(4*b[...,None]))
        q0=g[:,None,:3]+radii*(np.sin(b[...,None])*w[:,None,:]+np.cos(b[...,None])*d[:,None,:]*lt)
        C=pal(u[:,None],clr,[0,.355,.68,1])
        C=C*(.87+.17*np.cos(4*b)+.113*np.cos(b))[...,None]
        furry.add(H(q0),C)
        for k in [0,2,3,9]:
            r=eg.uniform(.073,.233) * np.sin(pi*u)**.55
            v=u[:,None]*(.43+eg.random())
            pp=q0[:,k]+Z*.075+(unit(q0[:,k]-g[:,:3])*v**1.6)
            (earink if ink and k==3 else hilo if k<3 else lowhair).add(H(pp),r)
    light=['965d76','d3b3c1','fffbf6','fbe1e4']
    warm=['955b68','eda4b3','ffe4ea','fff0e8']
    shadowed=['84546c','b28198','daacbc','fdecf0']
    for i in range(74):
        a=i*2.399963229728653
        r=(i/73)**.57
        x0=74+r*11.5*cos(a);y0=-90+r*12.7*sin(a)
        u=r*cos(a);v=r*sin(a)
        x1=75+u*eg.uniform(23,35)+r*eg.uniform(-4.8,5.01)
        y1=-97+v*eg.uniform(23,36)-eg.random()*6.5
        z1=14+eg.uniform(1.6,15.7)*(1-r*.23)-r*5.1
        size=eg.uniform(2.1,5.4)
        curve=eg.uniform(.8,4.8)*(-1 if i%5 else 1)
        g=[(side*x0,y0,-3.5,size*.97),
            (side*(.7*x0+.3*x1+curve*.5),.7*y0+.3*y1-1.3,7+.31*z1,size),
            (side*(.42*x0+.58*x1+curve),.38*y0+.62*y1-1.65,13.4+.28*z1,size*.68),
            (side*x1,y1,z1,.016)]
        tuft(g,.76,light if i%7 and r<=.88 else shadowed if i%2 else warm,eg.random()-.5)
    for j in range(22):
        y0=eg.uniform(-128,-73);k=ear(y0)
        p=[(side*(k[1]-9),y0,k[2]+4,4.8),(side*(k[1]-1),y0-5,k[2]+6,3.1),(side*(k[1]+eg.uniform(2,9)),y0-eg.uniform(7,21),k[2]+7,.045)]
        tuft(p,.58,light if j%3 else shadowed,.86,True)
    # Two warm rims with flyaway guard hairs
    for h in [-1,1]:
        for j in range(83):
            t=lin(11)
            y0=eg.uniform(-185,-76)
            yy=y0+(max(-195,y0-eg.uniform(10.,35.))-y0)*t
            x1,x2,dp,bl,hll=ear(yy).T
            a=h*(eg.uniform(.66,1.77)+t*.12)
            xx=(x1+x2)*.5+np.sin(a)*(x2-x1)*.5
            xx+=h*(.3+eg.uniform(.0,5.8)*t**1.89)
            z=dp+np.cos(a)*bl+3.5*np.sin(a)+t*1.29
            pts=H(vec3(side*xx,yy,z));rr=eg.uniform(.10,.38)*np.sin(pi*t)**.62
            (hilo if j%4 else earink).add(pts,rr)

    furry.finish('小雪 • Layered inner fur '+('L' if side<0 else 'R'),'velvetfur',sd=1)
