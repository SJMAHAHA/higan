# Heirloom kanzashi with pierced leaf combs, silk drops and spider lilies
use('hairpin')
def leaf(c,a,b,w,mat='gold',bend=.12,vein='gline'):
    c=V(c);u=lin(17)[:,None];t=np.linspace(-1.,1.,8)[None,:]
    a=V(a);b=unit(b);d=unit(cross(b,a))
    z=(.37*(1-np.abs(t))*w+w*bend)*np.sin(pi*u)
    P=c+a*u[...,None]+b*(w*t*(np.sin(pi*u)**.85+.002))[...,None]+d*z[...,None]
    ob=surf('笹 • Pointed leaf',P,mat,False,sd=1)
    solid(ob,.52)
    if vein:line('笹 • Vein',P[:,4,:],.34,vein,res=1)
for j in range(2):
    axis=unit(V(1.,-.625-.21*j,-.27))
    root=V(493,177+11*j,41)
    line('簪 • Inlaid comb',[root,root+axis*(130+7*j)],1.65,'gold')
    c=root+axis*(133+7*j)
    ell('簪 • Amber',c,4,'ruby',n=21)
line('簪 • Bloom pin',[(536,163,34),(550,150,66),(573,127,97)],4.4,'maroon',s=16)
for j in range(7):
    a=.26+j*.296
    leaf((566,142,76),V(cos(a)*(38+4*(j%3)),sin(a)*(48-j*2),8),V(sin(a),-cos(a),.5),6.8)
spider_lily((574,125,90),44.3)
suzu((577,183,101),15.6,-.21,-.043,.21)
line('蝶 • Hanging loop',[(572,149,89),(596,171,86),(639,193,65),(637,213,68),(621,211,79),(589,190,85)],3.9,'cord',s=44)
line('蝶 • Gold filament',[(576,148,83),(597,169,82),(639,190,64),(637,210,70),(620,210,82),(589,189,85)],.89,'gold',s=44)
strand([(578,150,79),(598,191,79),(618,227,83),(627,239,90)],2.04,(.51,.82,.925),4.35)
strand([(573,154,86),(583,180,86),(591,205,90)],2.13,(.71,.84,.93),3.2)
tassel((628,242,89),(636,296,96),13.55)
tassel((591,205,89),(596,248,93),12.2)
for i in range(3):
    p0=V(568,168,62)+X*i*3;d=V(4,58+11*i,14-i*5)
    strand([p0,p0+.5*d,p0+d],.72,(.56,.7,.85),2.15)
    diamond(p0+d,2.83,6.42,1.62,r=.06)
# Mandarin collar
use('collar')
def neckwrap(a,v,pad=0):
    y=280.2+v*22.8+7.6*bell((np.cos(a)-1.)/.18)+3.46*np.sin(a)
    return midring(y,a,pad+4.8,pad+5.15)
a=phi(120)[None,:];v=lin(11)[:,None]
Q=neckwrap(a,v)
ringmesh('襟 • Velvet choker',Q,'silkblack',1,2.34,'liner')
for r0,mat,rad in [(.01,'antique',1.5),(.075,'thread',.61),(.93,'cord',1.35)]:
    hem('襟 • Gilt clasp',neckwrap(a,r0,.81)[0],mat,rad,True)
for j in range(19):
    a=(j-9)*.154
    ell('襟 • Diamond stitch',neckwrap(a,.49,1.33),1.43,'gold' if j%3==0 else 'maroon',n=12)
for s in [-1,1]:
    t=lin(122)[:,None]
    a=s*(t*pi-.123+(.128*smooth((t-.06)/.28)))
    v=lin(12)[None,:]
    yy=301.5+11.0*np.sin(np.minimum(t/.27,1)*pi)-7.5*smooth((t-.29)/.33)+3.6*np.sin(3.14*t)
    yy=yy+8.6*(v-.5)+s*np.sin(2*t)*2.7
    Q=midring(yy,a,7.,8.2)+Z*(14.*bell(t/.15))[...,None]
    ringmesh('花紐 • Crisscross strap',Q,'cord',1,1.44,'maroon',s>0,wrap=False)
    for j in (1,-2):line('縫 • Strap trim',Q[:,j],.72,'thread')
    for j in (4,8,12,16,20,24,28,32,36):
        ell('縫 • Plum seed',Q[j,6]+Z*1.3,1.72 if j%8 else 1.29,'gold',n=12)
strand([(510,299,60),(518,305,72),(520,309,83),(520,310,94)],2.32,(.16,.31,.61),3.41)
knotflower((517,305,75),11,4,.83,.76)
suzu((521,325,96),16.35,-.16,.021,-.14)
# central gold ornament between the folded collars
use('top')
diamond((518,468,152),5.8,8.76,2.82,r=.12)
ell('赤 • Heart stone',(518,468,158),(3.25,4.17,1.87),'ruby',n=18)
# Knot at the obi and its three hanging fringes
use('obi')
bow((454,522,129),1.014,.069)
for j in range(7):
    t=j/6;a=(-1.41+.21*j)
    c=obiP(.529,a,15.)
    ell('帯留 • Onyx bead',c,3.34,'antique' if j%2==0 else 'maroon',n=12)
for j in range(5):
    a=.41+.204*j
    c=obiP(.515,a,14.)
    R=rot(Y,a)
    ell('結 • Obi clip',c,(4,8.5,2.7),'silkblack' if j%2 else 'gold',R,n=18)
    ell('結 • Obi clip stone',c+R@Z*2.6,2.83,'ruby' if j%2==0 else 'antique',n=15)
suzu((426,564,154),22.35,.51,.048,.19)
suzu((475,567,156),22.7,-.34,.054,-.32)
strand([(452,523,135),(439,532,140),(436,542,150)],3.3,(.43,.74),3.6)
strand([(453,524,143),(464,533,147),(466,543,155)],3.3,(.45,.7),3.6)
for j,(p,q,r) in enumerate([((414,618,134),(406,685,143),15.0),((446,607,137),(444,678,150),16.6),((471,620,142),(475,690,147),14.8)]):
    strand([(442+j*6,531,126),(426+j*21,573,138),p],2.95,(.55,.735,.809,.92),5.05 if j==1 else 4.4)
    tassel(p,q,r,j==1)
knotflower((446,598,142),11.6,4,.63,.87)
# Kimono sleeve ties
use('coat')
knotflower((719,439,49),26,5,.52,1.065,.27)
line('梅結 • Loop',[(688,425,46),(702,423,56),(710,426,57),(719,439,54)],3.0,'cord',s=30)
strand([(719,443,55),(737,477,62),(748,504,68)],2.16,(.47,.72,.82,.93),3.67)
tassel((748,505,68),(760,563,77),12.3)
strand([(721,442,50),(747,457,51),(755,466,51)],1.9,(.45,.81),3.92)
tassel((757,467,51),(780,494,52),10.11)
knotflower((376,397,74),21.36,5,-.46,.93,-.54)
strand([(376,398,74),(375,419,72),(385,449,58)],1.93,(.53,.79),3.76)
# Garters, gold plaques and a single pendant on a bias-cut ribbon
use('garter')
for s in [-1,1]:
    a=.52 if s<0 else -.02
    end=legcloth(s,a,wale(s,a)+7,6.5)
    angle=(-.206 if s<0 else .113)
    diamond(end-Y*4+Z*1.4,7.4,11.,3.9,angle)
    ell('菱 • Garnet',end+V(0,-4,9),2.35,'ruby',n=14)
    line('菱 • Gold link',[end+V(0,1,2),end+V(1,16,3)],1.3,'gold')
    diamond(end+V(1,19,3),7.8,12.6,3.09,angle,drop=True)
use('tab')
knotflower((543,798,157),20.4,5,.63,1.27,.43)
strand([(541,803,151),(544,836,166),(548,853,180)],2.18,(.42,.67,.89),4.21)
tassel((548,854,179),(553,948,181),14.83)
diamond((559,847,177),6.2,13.34,3.36,angle)
line('佩 • Tassel keeper',[(534,794,151),(529,797,154),(520,802,159)],2.7,'cord',s=20)
for s in [-1,1]:
    use('shoes')
    c=ankleStuds[s]-Z*1.85
    diamond(c,8.15,11.56,3.6,angle=-.12 if s<0 else .12) if False else diamond(c,8.15,11.56,3.6,-.12 if s<0 else .12)
    ell('石 • Stud',c+Z*5.95,2.68,'ruby',n=14)

