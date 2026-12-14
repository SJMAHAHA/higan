"""Invert the previous analytic low frequency detail at original vertex positions.
This avoids stacking two ridges or twice tinting the same surface."""
import numpy as np
def S(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def G(t):
    return np.exp(-np.minimum(t*t,84.))
def col(h):
    a=np.array([int(h[j:j+2],16) for j in (0,2,4)])/255.
    return np.power((a+.055)/1.055,2.4)
def mix(p,h,k):
    return p+(col(h)-p)*k[:,None]
def unmix(p,h,k):
    return (p-col(h)*k[:,None])/(1.-k[:,None])
def coord(b):
    x,y,z=b.T
    u=x-(494.0+.129*(y-725.)+.034*(88.-z))
    v=.847*(y-723.)-.532*(z-90.)+.081*u
    return u,v
def clean(b,lower,ink):
    x,y,z=b.T
    u,v=coord(b)
    da=np.abs(x-(486.3+10.3*G((y-532)/51)+1.9*G((y-587)/57)+11.6*S((y-681)/87)))
    edge=S((811-y)/45)*(1.-S((da-25.)/33.)*S((y-733)/45.))
    lateral=u+1.5*G((v-22)/19)-.47*G((v-1)/10)
    d=np.sqrt(lateral**2+.07)
    w=G((v-16)/26)*S((v+16)/21)*S((56.-v)/14)*S((z-28)/30)*S((119-z)/24.)*S((31.-d)/14)*edge
    a=6.0+1.28*G((v-14.)/13.)-1.03*G((v-36)/11)
    side=G((d-a)/6.7)
    outer=G((d-a-8.8)/3.55)
    seam=G(lateral/(1.55+.64*G((v-19.)/16.)))
    bevel=G((d-3.)/1.96)
    turn=S((v-6.)/41)
    old=(3.6*side-.83*outer+.55*bevel-2.45*seam)*w
    lower-=np.stack([.15*old,(.28+.51*turn)*old,(.96-.41*turn)*old],axis=1)
    ink=unmix(ink,'a74e53',.48*G(lateral/1.78)*w)
    ink=unmix(ink,'de7c79',(.115*side+.085*outer+.15*bevel)*w)
    return lower,ink
