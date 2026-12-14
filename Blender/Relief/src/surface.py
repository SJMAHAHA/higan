"""Local sculpt in the coordinates of the fitted doll. All distances here are
in the original illustrator's units (1.25 mm). Keep the silhouette fully closed."""
import numpy as np
from foundation import coord,S,G,mix

def relief(b,ink):
    x,y,z=b.T
    u,v=coord(b)
    # A curved anatomical meridian turns around the raised thigh, then
    # under the body. Signed lateral distances allow for the shifted weight.
    t=v-.14*u+.36*G((v-8)/15)*np.tanh(u/6)
    p=u+1.83*G((v-20.)/21)-.52*G((v+2.)/9)+1.08*S((v-25)/27)
    p+=.23*G((v-5.)/4.)-.24*G((v-15.)/6.)
    d=np.sqrt(p*p+.022)
    s=np.tanh(p/2.45)
    scope=S((49.-d)/14)*S((z-36.)/20.)*S((126.-z)/20.)*S((y-653.)/18)*S((772.-y)/13)*S((60.-t)/11)
    mid=S((t+23.)/24.)*S((55.-t)/19.)
    # Contour from lower abdomen into the two inguinal creases.
    mound=G((p+1.5)/24.5)*G((t+12.)/21.5)
    line=9.4+.41*np.sqrt((t-21.)**2+86.)+1.25*s+3.1*G((t+32)/16.)
    fold=G((d-line)/(3.2+.053*d))*G((t-1.5-6.*s)/29.)
    rollover=G((d-line-7.8)/8.2)*G((t+3.-4*s)/26.)
    plane=2.13*mound-(1.28+.41*s)*fold+(.68+.23*s)*rollover
    # Soft, nonidentical paired volumes. Wider at the front, tucked in below.
    width=5.05+2.3*G((t-11.)/14.)-1.73*S((t-30.)/18.)+.26*s
    a=G((t-18.-1.6*s)/25.5)*mid
    cushion=G((d-width)/(5.76+.55*s+.6*G(t/11.)))
    crest=G((d-width+.9)/(3.6+.18*s))
    furrow=G((d-width-6.55)/(2.41+.23*s))*G((t-16.-1.3*s)/19.)
    shape=a*((4.99+.36*s)*cushion+.65*crest-.74*furrow)
    # Soft bevel and a narrow secondary return at the medial margin.
    # The return converges to one fine line at either end.
    hf=G((t-10.)/11.2)
    b2=G((t-22.)/13.8)
    r=.98+2.35*hf+1.04*b2+.20*s*G((t-15.)/14)
    hm=G((t-13.-1.2*s)/14.5)*S((t+9.)/12.)*S((39.-t)/11.)
    recess=G((d-r)/(1.16+.12*hf))
    lip=G((d-r+1.19)/(1.03+.23*hf))
    ridge=G((d-r-1.21)/1.7)
    shape+=hm*(-1.25*recess+.99*lip+.49*ridge)
    # Slightly different curvature at each return, blended into the bevel.
    curl=G((d-1.36-.39*s-.43*G((t-17.)/4.6))/.79)*G((t-19.-2.7*s)/7.2)
    shape+=.37*curl
    # Anterior transition. The shallow hood follows the same arc as the
    # surrounding folds and meets the closed seam below it.
    arch=t-4.95-.55*p*p+.42*p
    cap=G((p+.15)/1.84)*G((t-7.6)/4.8)
    arc=G(arch/1.48)*G(p/2.56)
    shade=G((t-10.7+.28*p*p+.18*p)/1.04)*G(p/1.7)
    shape+=1.18*cap+.48*arc-.46*shade
    # Pressure line of the closed figure. Rounded radius keeps the mesh
    # well-conditioned even in the low-angle light along the return.
    curve=p+.41*G((t-12.5)/3.4)-.32*G((t-18.)/4.5)+.41*G((t-24.5)/6.)
    narrow=G(curve/(1.21+.41*G((t-18.)/12.)))
    slit=G(curve/(.63+.26*G((t-17.)/9.)))
    meet=G((t-16.)/24.)*S((t+13.)/14.)*S((50.-t)/16.)
    meet*=1.-.83*G((t-6.)/4.9)
    shape-=meet*(1.24*narrow+.50*slit)
    shape+=.74*mid*G((t-31)/18)*G(p/7.6)
    # Direction turns downwards at the pelvic floor. Mask off the
    # neighbouring surfaces of the two thighs.
    tilt=.355+.82*S((v-13.)/36.)
    dx=.135*shape+.074*plane
    dy=np.sin(tilt)*shape+.18*plane
    dz=np.cos(tilt)*shape+.984*plane
    delta=np.stack((dx,dy,dz),axis=1)*scope[:,None]
    # Thin porcelain washes and occlusion, in linear colour. Leave specular
    # response to the original material so the new work shares the same glaze.
    ink=mix(ink,'e6887a',(.067*mound+.139*fold+.152*furrow+.08*a*cushion)*scope)
    ink=mix(ink,'e68582',(.27*a*G((d-4.5)/7.5)+.25*hm*lip)*scope)
    ink=mix(ink,'b65460',(.41*hm*recess+.20*shade+.12*hm*G(d/3.2))*scope)
    ink=mix(ink,'b8525e',(.239*narrow+.27*slit)*meet*scope)
    ink=mix(ink,'fdad9e',(.13*crest*a+.20*arc+.20*cap)*scope)
    ink=mix(ink,'ffbbac',(.195*hm*lip+.16*curl)*scope)
    return delta,ink
