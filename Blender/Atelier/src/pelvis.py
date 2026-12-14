# The waist and pelvis follow the weight-bearing right leg and the flexed left.
# This relief is part of the same watertight surface, with no separate shells.
lower=base.copy()
xx,yy,zz=base.T
sel=(yy>504)&(yy<811)&(xx>325)&(xx<650)
x,y,z=base[sel].T
cx=486.3+10.3*G((y-532)/51)+1.9*G((y-587)/57)+11.6*S((y-681)/87)
off=x-cx
da=np.abs(off);sa=np.tanh(off/8.)
front=S((z-10)/50)
back=S((-z-13)/38)
edge=S((y-504)/41)*S((811-y)/45)*S((x-325)/27)*S((650-x)/28)
# A mask for the right hand and the fingertips in front of the hip.
edge*=1.-S((x-525)/23)*S((661-y)/23)*S((y-551)/24)*S((z-33)/45)
abdo=G((y-611)/48)*G(off/62)
linea=G(off/6.5)*G((y-548)/52)
oblique=G((da-42.+.12*(y-560))/12.)*G((y-550)/62.)
climb=G((y-616+da*.25)/26)*G((da-90.)/26)
less=1.2*G((da-61.)/16.)*G((y-623)/37)
navx=x-489.25+.146*(y-592.)
navy=y-591.9
navr=np.hypot(navx/5.8,navy/8.4)
dz=front*(4.07*abdo-1.65*linea-1.4*oblique+2.3*climb-less
          +1.05*G((navr-1.)/.51)-1.05*G(navx/2.4)*G((navy+1.4)/4.3)
          +.49*G((navy-3.8)/2.1)*G(navx/3.4))
# Weight transfer at the iliac crest, surface dimples and sacrum.
d=x-(484.+1.5*G((y-607.)/36))
dx=np.tanh(d/15.)*(1.5*G((y-632.+.044*d)/17)-2.9*G((y-669.+.054*d)/24))*S((abs(d)-83)/36)*G(z/83.)
dy=.34*G((y-627)/38)*G(off/80)*front
dz+=back*(2.05*G(d/9.8)*G((y-573.)/64)+1.85*G((abs(d)-31)/6.8)*G((y-614.-.043*d)/7.)-1.2*G((abs(d)-21.)/16.)*G((y-585.)/36.))
# Soft iliac fold which changes direction and width into the upper thigh.
# Increase depth gradually towards the supporting thigh, never cutting the mesh.
arc=750.-1.34*da+.00255*da**2+5.*sa
ingu=G((y-arc)/(8.7+.026*da))*S((da-11)/15.)*S((104.-da)/29.)*G((z-94.)/52.)
onleg=G((y-arc-20.)/22.)*G((da-64.)/37.)
dz+=front*(-(2.71+.32*sa)*ingu+1.23*onleg+1.14*G((y-arc+13.)/24.)*G((da-48.)/30.)-.9*G((y-656.)/9.)*G(off/54.))
# The pubic mound and paired outer labial folds turn beneath the pelvis.
# Arc length is measured on an oblique plane through the lower portion of
# the sculpt, allowing the relief to taper under the seated crease rather
# than painting a line on the front of the legs.
ax=494.0+.129*(y-725.)+.034*(88.-z)
u=x-ax
v=.847*(y-723.)-.532*(z-90.)+.081*u
dome=G((y-702)/32.)*G((x-490.)/31.)*S((z-55)/29)
lateral=(u+1.5*G((v-22)/19)-.47*G((v-1)/10))
dist=np.sqrt(lateral**2+.07)
w=G((v-16)/26)*S((v+16)/21)*S((56.-v)/14)*S((z-28)/30)*S((119-z)/24.)*S((31.-dist)/14)
lip_x=6.0+1.28*G((v-14.)/13.)-1.03*G((v-36)/11)
sidefold=G((dist-lip_x)/6.7)
outer=G((dist-lip_x-8.8)/3.55)
cleft=G(lateral/(1.55+.64*G((v-19.)/16.)))
bank=G((dist-3.)/1.96)
turn=S((v-6.)/41)
lift=(3.6*sidefold-.83*outer+.55*bank-2.45*cleft)*w
dy+=.34*dome+lift*(.28+.51*turn)
dz+=4.2*dome+lift*(.96-.41*turn)
dx+=.15*lift
# Gluteal landmarks, asymmetric gluteal cleft and the corresponding leg folds.
gc=477.5+.062*(y-683.)+3.*G((y-631.)/46)
gum=x-gc
ab=np.abs(gum)
sign=np.tanh(gum/11)
gy=y-697.-4.5*sign
foldy=761.+5.3*sign-.00196*(ab-41.)**2
crease=G(gum/(5.2+2.8*G(gy/42.)))*G(gy/48)
roll=G((ab-40.)/35)*G((gy-4.)/51)
legcrease=G((y-foldy)/6.1)*G((ab-46.)/28)
dz+=back*(11.25*crease-4.9*roll-1.91*G((ab-25.)/12.3)*G((gy+8.)/38)
        +2.45*legcrease-.76*G((y-foldy+11.)/8.7)*G((ab-56.)/31.))
dy+=back*(1.13*roll-.56*legcrease)
# Keep the scene's wardrobe seam and all stocking collars unchanged.
edge*=1.-S((da-25.)/33.)*S((y-733)/45.)
lower[sel]+=np.column_stack((dx,dy,dz))*edge[:,None]
u0=tints[sel,:3]
u0=cmix(u0,col('d77972'),front*(.094*ingu+.048*G(off/32.)*G((y-709)/28.)+.072*oblique+.073*linea)*edge)
u0=cmix(u0,col('c86964'),back*(.18*crease+.095*legcrease)*edge)
u0=cmix(u0,col('bc5e59'),(.17*G(navx/3.1)*G((navy+1.2)/4.4)+.045*G((navr-.7)/.36))*front*edge)
u0=cmix(u0,col('de7c79'),(.115*sidefold+.085*outer+.15*bank)*w*edge)
u0=cmix(u0,col('a74e53'),.48*G(lateral/1.78)*w*edge)
tints[sel,:3]=u0
lower=relax(lower,.39*G((yy-668.)/61)*G((abs(xx-483.)-118.)/21.)*G(zz/79.),25)
lowerkey=write_key('06 骨盆与腰腹 · Pelvis',6,lower)
# Bare leg adjustments. The supporting leg has a different knee and calf plane.
legs=base.copy()
for side in (-1,1):
    sel=(yy>753)&(yy<1344)
    x,y,z=base[sel].T
    if side<0:
        knee=958.;knee_x=476.;knee_z=137.
        midx,midz,rad,depth=np.array([[754,804,865,905,958,997,1032,1079,1113,1166,1234,1282,1332],
            [414,424,450,467,476,460,444,429,423,418,412,409,408],
            [42,75,112,132,137,121,91,44,4,-53,-113,-146,-163],
            [77,70,57,49,43,39,42,46,47,32,24,20,22],
            [99,88,69,56,46,41,46,52,47,37,27,21,24]])[1:]
        span=[754,804,865,905,958,997,1032,1079,1113,1166,1234,1282,1332]
    else:
        knee=977.;knee_x=517.;knee_z=-13.
        span=[754,781,817,860,908,953,977,1030,1074,1110,1167,1234,1294,1335]
        midx=[567,564,556,544,530,521,517,511,508,506,501,500,501,501]
        midz=[-21,-20,-21,-24,-23,-16,-13,-18,-18,-20,-18,-23,-27,-18]
        rad=[81,77,71,62,52,44,42,40,43,47,40,28,21,23]
        depth=[99,94,87,76,62,50,46,47,51,54,45,33,24,24]
    u=(x-np.interp(y,span,midx))/np.interp(y,span,rad)*side
    v=(z-np.interp(y,span,midz))/np.interp(y,span,depth)
    t=y-knee
    valid=G((np.hypot(u,v)-1.)/.45)*S((y-756.)/81)*S((1338-y)/62)
    valid*=S((v+1.65)/.5)*S((1.58-v)/.35)
    # Permit overlap in x at the crossing by way of the two distinct depth bands.
    # A sloped partition follows the space between the two knees. The front
    # knee passes across the centre line and must have no vertical boundary.
    split_y=[753,805,870,959,1015,1079,1113,1166,1234,1282,1338]
    centre_x=np.interp(y,split_y,[491,491,496,497,480,469,465,459,456,455,455])
    centre_z=np.interp(y,split_y,[11,27,43,61,43,13,-8,-37,-68,-87,-93])
    ux=np.interp(y,split_y,[.916,.81,.574,.27,.38,.797,.96,.916,.71,.603,.56])
    uz=-np.sqrt(1.-ux**2)
    distance=((x-centre_x)*ux+(z-centre_z)*uz)*side
    valid*=S((distance-1.)/23.)
    front=S(v*2.7)
    patella=G((u-.01)/.47)*G((t+3.)/23.)
    tibia=G((u+.13)/.34)*G((t-128.)/83.)
    pad=G((u+.57)/.3)*G((t+54.)/34.)
    tendon=G((u+.025)/.23)*G((t-28.)/21.)
    rel=front*(1.25*patella+.95*pad+.86*tibia+.54*tendon-1.06*G((abs(u)-.57)/.16)*G((t-10.)/17.))
    rel+=S(-v*2.4)*(-1.35*G((t-1.4-4.7*u)/8.3)*G(u/.84)+1.5*G((t-105.)/70)*G((u+.35)/.42))
    rel+=1.37*G((u-.68)/.36)*G((t+110.)/75.)-.7*G((u-.91)/.38)*G((t-37.)/34.)
    rel+=1.17*G((abs(u)-.85)/.25)*G((y-1272.-8.*u)/16.)-.89*G((y-1232)/38)*S(-v*1.3)
    legs[sel,0]+=side*u*rel*valid
    legs[sel,2]+=v*rel*valid
    tints[sel,:3]=cmix(tints[sel,:3],col('d4746c'),(.051*G((abs(u)-.53)/.27)*G((t-6)/22.)+.052*G((y-1270)/17.)*G(abs(u)-.78))*valid)
legkey=write_key('08 膝踝与小腿 · Legs',8,legs)
log('Finished lower surface')

