# A miniature embroidery loom. Petals, leaves, central knots and lines of seed
# stitches are mapped onto the actual cloth in parametric space.
from scipy.ndimage import spline_filter
class Yuzen:
    def __init__(self,title,s,fun,h,w,flip=1,wrap=False):
        self.name=title;self.s=s;self.w=w;self.h=h;self.flip=flip
        q=fun(lin(h)[:,None],lin(w)[None,:])
        if wrap:q[:,-1]=q[:,0]
        n=flatfield(q)*flip
        self.q=np.stack([spline_filter(P) for P in np.moveaxis(np.concatenate((q,n),axis=2),-1,0)])
        self.pet=Batch();self.leaf=Batch();self.dots=Batch()
        self.vein=Lines(title+' • Stamen lines','antique',1,shadow=False)
        self.stem=Lines(title+' • Vine','thread',1)
        self.shiny=Lines(title+' • Lustre','thread2',1,shadow=False)
        self.copper=Lines(title+' • Keel','copper',1,shadow=False)
        self.seeds=Batch()
        self.warp=Lines(title+' • Silk stitches','stitch',0,shadow=False)
    def sample(self,v,u,d=0):
        u,v,d=np.broadcast_arrays(u,v,d)
        ind=np.asarray([v.ravel()*(self.h-1),u.ravel()*(self.w-1)])
        m=np.stack([map_coordinates(q,ind,order=3,prefilter=False,mode='mirror') for q in self.q],axis=-1)
        return (m[:,:3]+unit(m[:,3:])*d.ravel()[:,None]).reshape((*v.shape,3))
    def motif(self,v0,u0,r,typ=0,phase=0.):
        loc=self.sample(v0,u0,.0)
        dv=self.sample(v0+.001,u0,.0)-loc;du=self.sample(v0,u0+.001,.0)-loc
        rx=max(.1,norm(du))*1000
        ry=max(.1,norm(dv))*1000
        sheer=np.dot(du,dv)/(norm(du)*norm(dv)+1e-9)
        # Ornament is woven to the vertical grain and follows the fabric curvature.
        def W(x,y,d=0):
            return self.sample(v0+y*r/ry,u0+(x-.58*y*sheer)*r/rx,1.37+d)
        if typ==2:
            # small drifting petal, a brocade teardrop
            b=np.linspace(-1,1,6)[None,:];t=lin(10)[:,None]
            g=.31*(np.sin(pi*t)**.74+.016)
            y=1.5*t-.72
            x=b*g+.1*np.sin(t*pi)
            p=W(x*cos(phase)-y*sin(phase),x*sin(phase)+y*cos(phase),.11)
            self.leaf.add(p,None,False)
            return
        count=5 if typ==0 else 8 if typ==1 else 6
        big=r>=12.
        for j in range(count):
            ca=phase+j*tau/count
            e=V(cos(ca),sin(ca));f=V(-sin(ca),cos(ca))
            t=lin(15 if big else 9)[:,None];b=np.linspace(-1.,1.,11 if big else 7)[None,:]
            # Five notched petals, with a raised radial rib
            reach=.97+.072*sin(j*3.81+phase)
            width=.412 if typ==0 else .235 if typ==1 else .278
            x=width*(.021+np.sin(t*pi*.982)**.63)*(.56+.72*t)*b
            y=.093+reach*t-t**4*(.16 if typ==0 else .043)*bell(b/.25)
            xx=e[0]*y+f[0]*x;yy=e[1]*y+f[1]*x
            height=.045+(.4*bell(b/.55)+.15*np.sin(5*pi*b))*(np.sin(t*pi)**.7)
            P=W(xx,yy,height)
            self.pet.add(P,None,False,flip=(self.flip>0))
            if big:
                k=np.sin(np.linspace(0,pi,15))**.38
                # Satin-stitch ridges from the keel of the petal to the edges.
                for ii in (1,2,3,4,6,7,8,9):
                    self.warp.add(P[:,ii],k*(.078+.0022*r))
                self.shiny.add(P[:,-1],k*(.215+r*.003))
                self.shiny.add(P[:,0],k*(.215+r*.003))
                self.vein.add(P[:,P.shape[1]//2]+unit(P[:,0]-P[:,-1])*.06,k*.263)
                for m in [-.45,.48]:
                    b1=lin(8);l=(.19+.31*b1)
                    x=e[0]*l+f[0]*b1*.29*m;y=e[1]*l+f[1]*b1*.29*m
                    p=W(x,y,.71)
                    self.copper.add(p,.245 if r<19 else .346)
                    cball(self.seeds,p[-1],(.47 if r<18 else .71),n=7)
            dot=W(e[0]*.285,e[1]*.285,.86)
            cball(self.seeds,dot,r*.034,n=8)
        cball(self.dots,W(0,0,.48),min(r*.107,1.87),n=10)
        if big:
            a=phi(21);self.copper.add(W(.165*np.sin(a),.165*np.cos(a),.65),r*.017,True)
    def vine(self,points,rad=.6,spark=True,leaves=7):
        p=spline([(v,u,0.,w) for v,u,w in points],72)
        v=p[:,0];u=p[:,1];w=p[:,3]*rad
        self.stem.add(self.sample(v,u,1.25),w)
        for j in range(leaves):
            idx=round((j+1)*69/(leaves+1))
            dv,du=p[idx+1,:2]-p[idx,:2]
            a=atan2(dv*self.h,du*self.w)-pi/2+(1-2*(j%2))*.78
            n=8+random.random()*3.5
            self.motif(v[idx]-.003*cos(a),u[idx]+.009*sin(a),n*rad,2,a)
        if spark:
            for i in range(21):
                k=random.randrange(3,69)
                uv=u[k]+random.uniform(-.043,.043);tv=v[k]+random.uniform(-.038,.038)
                if .007<tv<.996 and .011<uv<.995:
                    cball(self.dots,self.sample(tv,uv,1.28),random.uniform(.33,1.56)*rad,n=7)
    def finish(self):
        for o in [self.pet.finish(self.name+' • Sakura silk','thread'),self.leaf.finish(self.name+' • Scattered petals','thread2'),self.dots.finish(self.name+' • Seed stitches','gline'),self.seeds.finish(self.name+' • Pollen','copper')]:
            if o:o.visible_shadow=False
        for ll in (self.stem,self.vein,self.copper,self.shiny,self.warp):
            if not len(ll.cu.splines):bpy.data.objects.remove(ll.ob,do_unlink=True)
def embroider():
    random.seed(127)
    for s in [-1,1]:
        use('coat')
        embro=Yuzen('枝垂桜 • Weeping cherry',s,lambda t,u:fallcloth(s,t,u),114,109,s)
        if s<0:
            stems=[[(.18,.075,.1),(.28,.103,.76),(.39,.154,1.1),(.50,.221,1.2),(.575,.244,1.0),(.653,.257,.26)],
                   [(.42,.17,.51),(.514,.115,.89),(.624,.091,1.15),(.714,.163,.91),(.835,.23,.82),(.98,.297,.12)],
                   [(.908,.054,.21),(.826,.131,.76),(.813,.23,.77),(.735,.37,.6),(.725,.463,.05)]]
            blooms=[
              (.224,.115,11,0),(.27,.131,18,0),(.324,.130,5.2,0),(.369,.135,10,1),
              (.426,.185,19,0),(.46,.158,11,0),(.508,.24,6.54,1),(.541,.136,11,0),(.588,.185,25,0),(.64,.256,13.4,0),(.643,.105,8,1),(.671,.18,20,0),(.722,.118,14,0),(.759,.187,9,1),(.81,.242,18,0),(.837,.208,10,1),(.938,.289,8,0),
              (.813,.331,24,0),(.778,.392,16,0),(.844,.4,9.4,1),(.704,.462,11,0),(.841,.537,24,0),(.81,.587,12.7,0),(.75,.516,7,1),(.9,.618,17.9,0),(.932,.685,9,0),(.655,.58,18,0),(.577,.411,9,1)]
        else:
            stems=[[(.25,.123,.05),(.48,.19,.63),(.584,.141,1.1),(.732,.179,.97),(.838,.246,.8),(.93,.231,.1)],
                   [(.561,.05,.13),(.626,.146,.87),(.767,.375,1.0),(.878,.536,.94),(.914,.74,.05)],
                   [(.962,.307,.1),(.853,.318,.71),(.801,.54,.87),(.69,.612,.53),(.62,.58,.05)]]
            blooms=[(.328,.169,6,0),(.459,.146,8.7,1),(.536,.228,19,0),(.587,.116,10,1),
             (.628,.159,24.7,0),(.658,.234,13.6,1),(.685,.115,11,0),(.714,.176,21.5,0),(.756,.257,27,0),(.798,.134,16.1,0),(.826,.217,11.5,1),
             (.868,.308,24.4,0),(.893,.208,8,1),(.924,.251,14,0),(.961,.361,8.5,1),(.745,.389,18,0),(.692,.452,11,0),(.769,.539,26,0),(.823,.6,16,0),(.816,.494,10,1),(.876,.663,24,0),(.895,.588,13,0),(.591,.595,18,0),(.49,.504,8.6,1)]
        for i,vine in enumerate(stems):embro.vine(vine,rad=.91 if i!=1 else 1.13,leaves=9)
        for v,u,r,typ in blooms:embro.motif(v,u,r,typ,random.uniform(0,tau))
        for k in range(31):
            ic=random.choice(blooms)
            v=ic[0]+random.uniform(-.067,.067);u=ic[1]+random.uniform(-.104,.104)
            if .05<u<.98 and .05<v<.976:embro.motif(v,u,random.uniform(2.,5.8),2,random.uniform(0,tau))
        embro.finish()
        # Garden picked out on the upper bolero
        embro=Yuzen('桜 • Shoulder border',s,lambda t,u:armsilk(s,t,u*tau),86,105,s)
        for i in range(11):
            embro.motif(.103,(i+.63)/11,random.uniform(5.2,8.7),0,random.random()*pi)
        for k in range(23):
            embro.motif(random.uniform(.03,.14),random.uniform(0,1),random.uniform(1.4,3.1),2,random.random()*pi)
        embro.finish()
        use('train')
        em=Yuzen('花筏 • Blossom train',s,lambda t,u:dullsatin(s,t,u),116,104,s)
        for v,u,r,typ in [
              (.103,.122,9,0),(.151,.124,6,0),(.258,.105,13,0),(.307,.09,9,0),
              (.564,.12,11,1),(.59,.091,7,0),(.617,.137,18,0),(.649,.204,12,0),(.678,.143,7,0),(.76,.137,6,0),
              (.792,.066,10,0),(.832,.141,18.5,0),(.86,.203,9,1),(.883,.07,11.3,1),(.902,.143,24,0),(.932,.228,11,0),
              (.961,.139,14,0),(.988,.202,8,0),
              (.753,.396,9.2,1),(.793,.449,11,0),(.84,.492,21,0),(.863,.427,15,0),(.921,.503,26,0),(.934,.585,15,0),
              (.864,.677,25.5,0),(.87,.782,20,0),(.939,.348,18.7,0),(.953,.68,18,0),(.977,.867,23,0),(.958,.794,9,1),(.821,.755,10.6,0),(.721,.694,14,0),(.675,.773,8,1)]:
            em.motif(v,u,r,typ,random.random()*tau)
        em.vine([(.546,.08,.1),(.62,.129,.99),(.706,.11,.67),(.742,.202,.2)],.86)
        em.vine([(.792,.104,.15),(.884,.136,1.24),(.92,.202,.97),(.973,.143,.09)],1.21)
        em.vine([(.69,.73,.16),(.871,.697,.81),(.91,.483,1.22),(.874,.389,.83),(.76,.4,.13)],1.21)
        em.vine([(.989,.81,.3),(.953,.64,.94),(.91,.506,.86),(.95,.293,.14)],1.2)
        em.finish()
    use('tab')
    em=Yuzen('紅葉 • Bodice spray',1,lambda t,u:apron(t,u*2-1),94,78)
    for i in range(2):
        for v,u,r,typ in [(.24,.925,6,0),(.343,.884,7,1),(.413,.90,10,0),(.479,.88,6,0),(.534,.835,9,0),(.59,.854,5,1),(.692,.78,5.7,0),(.75,.74,4,0)]:
            em.motif(v,(1-u) if i else u,r,typ,random.uniform(0,pi))
    em.finish()
    em=Yuzen('比翼 • Scarlet streamer',1,lambda t,u:tq[:,np.arange(25,39)%32],57,14)
    for j in range(8):
        em.motif(.126+j*.068,.49+.14*sin(j*2.6),[4,6,10.1,5,8.6,4,8,3.8][j],0 if j!=3 else 1,.72*j)
    em.vine([(.13,.48,.1),(.3,.426,.76),(.448,.65,.64),(.642,.53,.18)],.49,False,5)
    em.finish()
    use('obi')
    em=Yuzen('桐 • Gilt brocade',1,lambda t,u:goldband(t,u*tau),36,179,1)
    for j in range(23):
        em.motif(.235+.33*(j%2),((j+.5)/23),random.uniform(6.,11.7),1 if j%2 else 0,j*2.997)
    em.finish()
    # Lacquer lozenges and pale gold threads are woven into the curved obi.
    jewel=Lines('菱繋 • Lozenge damask','stitch',1,shadow=False)
    shine=Lines('菱繋 • Gilt weft','thread2',0,shadow=False)
    inlay=Batch()
    for j in range(26):
        ac=tau*(j+.28)/26.
        for h in [0,1]:
            cen=(.235 if h==0 else .786);a0=ac+.12*h
            step=.1133
            q=lin(12)
            for d in (-1,1):
                pa=a0+step*(2*q-1)
                y=cen+.175*d*(1-np.abs(2*q-1))
                jewel.add(goldband(y,pa,1.15),.65 if j%2 else .73)
                shine.add(goldband(y+.021,pa,1.32),.251)
            for r,ma in [(1.,0),(.43,1)]:
                y=cen+np.array([-.132,.0,.132,0])*r
                aa=a0+np.array([0,.064,0,-.064])*r
                q=goldband(y,aa,1.68)
                if ma:shine.add(q,.495,True)
                elif j%3!=0:
                    t=lin(4)[:,None];a=phi(4)[None,:]
                    ink=goldband(cen+.121*t*np.cos(a),a0+.048*t*np.sin(a),1.5)
                    inlay.add(ink)
    inlay.finish('菱繋 • Mulberry lozenges','crest')
embroider()


def liningGarden():
    random.seed(84)
    use('bottom')
    for back in [False,True]:
        G=Yuzen('宵桜 • Dusk petals',1,lambda t,u:drawers(back,u,t),54,104,-1 if back else 1)
        for sign in (-1,1):
            def f(v):return .5+sign*(.5-v)
            d=.06 if back else 0.
            G.vine([(.117,f(.046),.05),(.183,f(.129),.54),(.256,f(.222),.94),(.295,f(.306),.81),(.275,f(.396),.27),(.363,f(.42),.01)],.62,True,6)
            G.vine([(.159,f(.069),.06),(.231,f(.102),.44),(.34,f(.133),.97),(.418,f(.099),.61),(.431,f(.07),.1)],.82,False,4)
            for v,u,r in [(.181,.11,5.73),(.207,.191,6.35),(.245,.26,4.33),(.31,.312,8.7),(.27,.372,4.47),(.39,.39,3.41),(.322,.157,9.73),(.383,.11,4.4),(.438,.119,5.12)]:
                G.motif(v+d*.15,f(u),r,0,random.uniform(0,pi))
            for j in range(9):
                G.motif(random.uniform(.176,.481),f(.079+random.random()*.217),random.uniform(1.8,3.31),2,random.uniform(0,pi))
        G.finish()
    use('top')
    # The clasp works even when both long sleeves are hidden.
    y=lin(30)[:,None];a=np.linspace(-.72,.72,58)[None,:]+pi
    band=midring(414+89*y,a,8.7,9.78)
    p=midring(418+82*y,pi,9.28,11.2)
    for sign in (-1,1):
        for j in range(7):
            pts=[]
            for k in range(9):
                v=(j+k/8.)/7.
                h=418+83*v
                u=pi+sign*.182*cos(pi*k/8.)
                pts.append(midring(h,u,8.92+1.42*sin(pi*k/8),11+1.41*sin(pi*k/8)+sign*.71))
            line('織 • Cross lacing',pts,1.52,'cord')
            c=pts[0]
            tor('織 • Grommet',c,X*2.46,Y*2.46,.76,'gline',20)
    for k in (-1,1):
        hem('織 • Back seam',midring(413+94*y,pi+.226*k,8.32,10.64)[:,0],'antique',.87)
liningGarden()

# An asymmetrical branch sweeps around the back. It is part of the train and
# goes with it in every combination of the outfit.
def rearBranch():
    use('train')
    random.seed(8719)
    for s in [-1,1]:
        rear=Yuzen('月見 • Evening cherry',s,lambda t,u:dullsatin(s,t,u),116,104,s)
        if s>0:
            rear.vine([(.938,.687,.19),(.879,.759,1.05),(.823,.802,1.41),(.736,.849,.81),(.657,.812,.75),(.596,.76,.35),(.512,.803,.06)],1.27,True,11)
            rear.vine([(.816,.704,.13),(.797,.787,.56),(.784,.87,.73),(.749,.921,.33),(.709,.907,.064)],.957,True,6)
            rear.vine([(.71,.845,1.19),(.682,.759,.78),(.661,.695,.94),(.59,.628,.061)],1.17,True,8)
            sites=[(.638,.756,7,1),(.551,.77,10,0),(.594,.786,14,1),(.624,.81,7.6,0),
              (.646,.682,17,0),(.664,.773,7,1),(.692,.773,15,0),(.729,.791,8,1),(.727,.854,18,0),
              (.743,.903,9,0),(.798,.849,10,0),(.766,.864,7,0),(.804,.798,26,0),(.773,.748,12,0),
              (.837,.795,13,0),(.853,.869,8,1),(.89,.883,13,0),(.915,.829,13,0),(.89,.707,17,1),
              (.885,.78,9,0),(.918,.646,12,0),(.915,.706,19,0)]
        else:
            rear.vine([(.974,.941,.11),(.924,.843,.94),(.825,.853,1.21),(.756,.788,.78),(.681,.742,.044)],1.193,True,11)
            rear.vine([(.846,.865,.81),(.772,.93,.85),(.711,.903,.66),(.66,.844,.09)],.94,True,7)
            rear.vine([(.846,.883,.11),(.815,.747,.834),(.775,.715,.92),(.76,.658,.13)],1.26,True,6)
            sites=[(.72,.769,8,1),(.694,.887,7,0),(.74,.905,15,0),(.724,.878,5.4,0),
               (.788,.874,8,0),(.758,.81,14,1),(.792,.75,21,0),(.798,.824,12,1),(.831,.847,18,0),
               (.846,.914,8,0),(.873,.862,13,0),(.9,.859,9,1),(.939,.863,23,0),(.93,.735,12.8,0),(.91,.689,19,0),(.892,.725,10,1),
               (.826,.675,13,1),(.763,.71,9,0),(.749,.676,18,0),(.701,.687,8,1)]
        for v,u,r,typ in sites:
            rear.motif(v,u,r,typ,random.uniform(.0,tau))
        for _ in range(41):
            tv,tu,_,_=random.choice(sites)
            u=tu+random.uniform(-.103,.099);v=tv+random.uniform(-.043,.063)
            if .031<u<.98 and .02<v<.978:rear.motif(v,u,random.uniform(2.,6.),2,random.random()*tau)
        rear.finish()
rearBranch()

