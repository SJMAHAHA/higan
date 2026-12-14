use(TAIL)
# Spiral plumes supported by individual curved spines. Profile radii follow the
# centreline in its parallel transported frame. The frontmost pair are lowest.
plumes=[
[(464,657,-117,29),(380,566,-298,65),(340,411,-382,98),(290,330,-413,111),(221,267,-404,74),(197,214,-373,30),(215,177,-327,7),(241,158,-294,.22)],
[(503,650,-121,29),(574,560,-289,66),(609,401,-398,86),(678,315,-429,106),(735,248,-400,76),(747,197,-365,37),(725,160,-318,9),(693,142,-274,.18)],
[(453,669,-107,32),(356,630,-231,60),(232,512,-306,99),(148,472,-299,107),(98,431,-269,72),(79,387,-246,30),(84,355,-228,7),(92,339,-201,.18)],
[(521,667,-108,31),(640,581,-240,68),(747,460,-346,102),(834,419,-340,114),(901,362,-316,81),(908,310,-291,42),(878,279,-254,12),(830,270,-211,.16)],
[(452,682,-113,35),(323,669,-189,61),(224,622,-231,84),(142,558,-242,99),(81,533,-228,71),(31,548,-207,44),(11,580,-183,14),(12,613,-160,3),(28,632,-133,.14)],
[(516,679,-120,32),(639,680,-199,66),(775,611,-248,95),(880,601,-259,113),(951,628,-245,78),(995,677,-191,38),(999,714,-152,11),(985,761,-116,.12)],
[(453,694,-121,28),(340,726,-184,64),(231,767,-212,85),(156,788,-221,108),(96,820,-196,83),(63,873,-143,45),(67,928,-69,12),(87,956,-38,.12)],
[(514,696,-119,29),(629,753,-190,59),(761,791,-247,96),(848,850,-236,126),(900,905,-191,84),(909,947,-148,41),(883,993,-91,9),(854,1005,-51,.12)],
[(467,699,-120,26),(391,788,-200,55),(312,884,-229,78),(227,953,-203,106),(180,1017,-164,76),(170,1071,-132,40),(181,1117,-96,12),(217,1139,-50,.11)]
]
def plume(j,path):
    P=V(path)
    # Keep root connections even when the train is taken off.
    P[0,2]+=29
    # Keep the bases below the mane but above the back of the mantle.
    P[1:4,2]-=V((58.,41.,17.)) if j>=6 else V((21.,18.,8.))
    t=lin(98)
    lineP=spline(P,evalat=t)
    T=unit(np.gradient(lineP[:,:3],axis=0))
    w,d=frame(T,Z)
    off=j*7.513
    theta=np.sin(pi*t*.8)[:,None]*.66*(-1)**j
    w,d=np.cos(theta)*w+np.sin(theta)*d,-np.sin(theta)*w+np.cos(theta)*d
    basis=keyed(np.c_[t,lineP,w,d],True)
    def locus(t,a,out=0):
        h=basis(t);p=h[...,:3];r=h[...,3];w=h[...,4:7];d=h[...,7:10]
        b=a+.67*np.sin(3.77*t+off)+2.2*t
        stria=.55*np.sin(b*6+2*t)+np.sin(b*11+off)*.28+np.sin(b*17+off+3.8*t)*.17+.095*np.cos(b*27-6*t)
        R=r*(1.+.046*stria)+out
        T=(np.sin(a)[...,None]*w+np.cos(a)[...,None]*d*.94)
        return p+T*R[...,None],stria
    m=group('尾 %02d   |   Plume'%(j+1),TAIL,6)
    use(m)
    U=phi(112)[None,:];Vv=t[:,None]
    Q,K=locus(Vv,U)
    tint=pal(Vv,['89485e','b6728b','d5a1b8','efccd7','f5dfe5','fff9f0','f7d7d7'],[0,.18,.36,.53,.71,.88,1])
    cc=tint*(.938+.131*K+.054*np.sin(U*3+off)+.037*np.cos(28*U+Vv*48+off))[...,None]
    ob=surf('尾 %02d • Silk plume'%(j+1),Q,'fur',True,cc,sd=1)
    # fine guard curls round the perimeter and rising tufts inside the silhouette
    fins=Batch()
    fil=Lines('綾 %02d • Fine guard hairs'%(j+1),'wisps',0,shadow=False)
    tone=Lines('綾 %02d • Rose guard hairs'%(j+1),'hairrose',0,shadow=False)
    for i in range(154):
        t0=rng.uniform(.20,.885)
        a0=i*2.399963+off
        ts=.12 if i%3 else .179
        t1=min(.995,t0+ts*rng.uniform(.68,1.3))
        size=rng.uniform(3.4,11.85)*(.51+.61*sin(pi*t0))
        cr=rng.uniform(-.45,.33)
        u=lin(12)
        ts=mix(t0,t1,u)
        aa=a0-.74*(ts-t0)+cr*u**2
        amt=rng.uniform(.58,1.53)
        out=(size*(-.57+.63*u+.77*amt*(u**2.45))+.83*np.sin(u*pi))*(1-smooth((ts-.822)/.18))
        crv,K=locus(ts,aa,out)
        rad=size*np.interp(u,[0,.27,.57,.8,1],[.75,1,.68,.31,.002])
        nor=unit(crv-basis(ts)[:,:3])
        ew=unit(cross(unit(np.gradient(crv,axis=0)),nor))
        ed=unit(cross(ew,unit(np.gradient(crv,axis=0))))
        a=phi(10)[None,:,None]
        D=crv[:,None,:]+rad[:,None,None]*(np.sin(a)*ew[:,None,:]+np.cos(a)*.51*ed[:,None,:])
        c0=pal(ts,['ab657d','e7bdcc','f3d2db','ffedec','fff9f4'],[0,.40,.55,.77,1.])
        colr=Cmix(c0,'fff5e9',u**2*.59)
        fins.add(D,colr[:,None,:])
        if i%3==0:fil.add(crv+ed*rad[:,None]*.55,.36*np.sin(pi*u)**.42)
    fins.finish('穂 %02d • Layered ruff'%(j+1),'fur',sd=1)
    # fine swept fibres. These follow the surface of the volume, no alpha cards.
    n=760;k=15
    ts0=rng.uniform(.15,.888,(n,1));u=lin(k)[None,:];dr=rng.uniform(.052,.24,(n,1))
    ts=mix(ts0,np.minimum(.999,ts0+dr),u)
    aa0=rng.uniform(0,tau,(n,1))
    aa=aa0-1.33*(ts-ts0)+rng.uniform(-.165,.165,(n,1))*np.sin(2.56*u)
    out=(rng.uniform(1.3,5,(n,1))*u**2.6-1.6*bell(u/.18)+.21)*(1-smooth((ts-.835)/.16))
    Q,K=locus(ts,aa,out)
    RR=(rng.uniform(.115,.395,(n,1))*np.sin(pi*u)**.57)
    for i in range(n):
        (fil if i%9 else tone).add(Q[i],RR[i])
    # Long guard locks break up the silhouette between the furry ridges.
    tips=Batch()
    for k in range(32):
        start=rng.uniform(.41,.782)
        az=rng.uniform(0,tau)
        u=lin(24)
        stop=min(.99,start+rng.uniform(.105,.297))
        tt=mix(start,stop,u)
        aa=az-(tt-start)*1.76+rng.uniform(-.43,.43)*u
        r0=basis(tt)[:,3]
        bulge=rng.uniform(.067,.166)*np.sin(pi*u*.79)**1.65+rng.uniform(.04,.166)*u**3-.125*bell(u/.39)
        path,st=locus(tt,aa,r0*bulge*.86)
        fw=unit(path-basis(tt)[:,:3])
        w0=unit(cross(np.gradient(path,axis=0),fw))
        a=phi(12)[None,:,None]
        r=(r0*rng.uniform(.026,.083)*(.649+.32*np.sin(pi*u*1.34))*(1-u**1.43))+.006
        QQ=path[:,None,:]+(np.sin(a)*w0[:,None,:]+np.cos(a)*.43*fw[:,None,:])*r[:,None,None]
        C=pal(tt,['c58597','d4a6b6','f1cfd8','ffedee','fffcf4'],[0,.30,.51,.71,.89])
        tips.add(QQ,C[:,None,:])
        for j_ in range(2):
            bb=path+r[:,None]*(w0*(-1 if j_ else 1)*.73+fw*.28)
            fil.add(bb+fw*u[:,None]**2*rng.uniform(1.3,4.),np.sin(pi*u)**.713*rng.uniform(.17,.45))
    tips.finish('遊毛 %02i • Free guard tufts'%(j+1),'fur')
    return ob
tailList=[plume(j,pa) for j,pa in enumerate(plumes)]

