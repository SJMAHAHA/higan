import * as T from './stage.mjs';
const vert=`
attribute vec3 tint;
attribute vec3 glaze;
attribute float cavity;
attribute vec3 shade;
varying vec3 col, norm, surf, world, worldN;
varying vec3 occlusion;
varying float kind;
void main(){
 col=tint; norm=normalMatrix*normal; surf=glaze;
 world=position; worldN=normal; occlusion=vec3(cavity,shade.xy); kind=shade.z;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
}`;
const frag=`
varying vec3 col,norm,surf,world,worldN;
varying vec3 occlusion;
varying float kind;
float sq(float x){return x*x;}
float saturateValue(float x){return clamp(x,0.,1.);}
// Area lights in the coordinate system of the original six-light rig.
// Soften diffuse terminators and broaden reflections by the lamp's angular size.
vec2 panel(vec3 source,vec3 n,vec3 refl,float spread,float blur){
 vec3 d=source-world;
 float dist=max(.25,dot(d,d));
 vec3 L=d*inversesqrt(dist);
 float a=spread/dist;
 float h=dot(n,L);
 float diff=.5*(h+sqrt(h*h+a*.42));
 float width=blur+a;
 float spec=exp(-max(0.,1.-dot(refl,L))*2.5/width);
 return vec2(diff, spec*spread/(spread+dist*blur))/sqrt(dist+.38);
}
void main(){
 vec3 v=normalize(norm);
 vec3 n=normalize(worldN);
 if(v.z<0.){v=-v;n=-n;}
 vec3 V=vec3(viewMatrix[0].z,viewMatrix[1].z,viewMatrix[2].z);
 vec3 refl=reflect(-V,n);
 float front=1.-occlusion.y,back=1.-occlusion.z;
 float ao=occlusion.x;
 float rough=surf.x,metal=surf.y,glow=surf.z;
 float rim=sq(1.-v.z);

 float blur=.018+.94*sq(sq(rough));
 vec2 key=panel(vec3(-1.04625,2.34375,1.6125),n,refl,.25,blur);
 vec2 fill=panel(vec3(1.11,1.46875,1.225),n,refl,.30,blur);
 vec2 low=panel(vec3(.1975,.24375,1.4125),n,refl,.12,blur);
 vec2 top=panel(vec3(.19125,2.61875,.01875),n,refl,.24,blur);
 vec2 right=panel(vec3(.8975,1.70625,-.8125),n,refl,.14,blur);
 vec2 left=panel(vec3(-.9025,1.56875,-.9),n,refl,.15,blur);
 vec2 face=(key*1.64+fill*.96+low*.54)*mix(.08,1.,front);
 vec2 edge=(top*.72+left*1.58+right*1.38)*mix(.06,1.,back);
 float energy=face.x+edge.x*.85;
 float diff=sqrt(.175+.78*energy);

 float glint=face.y+edge.y;
 // Pre-exposed diffuse response of porcelain, fiber, silk and lacquer.
 vec3 c;
 if(kind<.5){
    // Porcelain. Retain the blush and warm subsurface fill in the shadows.
    float scatter=.385+.544*diff;
    c=col*vec3(.96,1.01,1.06)*scatter;
    c+=vec3(1.,.92,.91)*(.069*glint+.09*rim);
    c*=1.-vec3(.71,.94,.97)*ao;
    c+=col*.024;
 }else if(kind<1.5){
    // The eyes use a small emissive term to stay clear behind the fringe.
    c=col*vec3(.944,1.072,1.107)*(.745+.22*diff);
    c+=vec3(1.,.89,.9)*(.069*glint+.028*rim);
    c+=col*glow*.57+vec3(.025,.018,.013);
    c*=1.-vec3(.22,.30,.3)*ao;
 }else if(kind<3.5){
    float fur=step(2.5,kind);
    float shine=.36*glint+.4*rim*(.18+edge.x);
    c=col*mix(vec3(.957,.973,.921),vec3(.945,.963,.953),fur)*mix(diff,.95,.53+fur*.15);
    c+=vec3(.067,.058,.066)*(shine+.66)+col*glow*.68;
    c*=1.-mix(vec3(.395,.495,.49),vec3(.21,.275,.262),fur)*ao;
 }else{
    // Brocade: a softer second lobe for the fiber sheen on folds.
    float grazing=sq(1.-abs(v.z));
    vec3 silk=vec3(1.,.82,.76);
    float sheen=(.4*glint+.079*energy+.12*grazing)*(.6+.4*front);
    c=col*vec3(1.18,1.04,.94)*diff + silk*sheen;
    c*=1.-vec3(.56,.675,.64)*ao;
    if(kind<4.5){
       // The turned-in lining receives less bounce than the outer fabric.
       float lining=step(.437,rough)*(1.-step(.1,metal));
       float below=1.-smoothstep(.02,.96,world.y);
       float lit=saturateValue((front-.34)*1.7);
       vec3 inside=col*vec3(.86,.46,.30)*(.24+.98*lit)*(1.-ao*.67);
       inside+=silk*((.57*glint+.054*lit)*(.46+.54*lit));
       c=mix(c,inside,lining);
       c*=vec3(1.049,.953,.844)*(.86+.19*front);
       c*=1.-.33*below*(1.-front);
    }else if(kind<5.5){
       c=col*vec3(1.105,.875,.84)*diff+silk*(.23*glint+.15*sq(energy*.64)+.079*rim);
       c*=1.-vec3(.68,.77,.8)*ao;
    }else if(kind<6.5){
       c=(col*vec3(.92,.54,.44)*diff+silk*(.43*glint+.074*energy*energy))*(1.-ao*.87);
    }else{
       c*=mix(vec3(.999,.936,.91),vec3(1.29,1.24,1.23),step(7.5,kind));
    }
    if(metal>.32){
       float band=.32+.5*smoothstep(-.25,.35,refl.y)+.53*exp(-sq((refl.y+.54)*6.5));
       vec3 gold=col*vec3(1.17,.903,.852)*(band*(.46+.54*max(front,back))+.31*energy);
       gold+=vec3(1.,.95,.89)*(glint*1.82+.24*rim+.085);
       gold*=1.-vec3(.53,.67,.71)*ao;
       gold+=vec3(.0,.0,.017);
       c=mix(c,gold,smoothstep(.32,.70,metal));
    }
 }
 c+=vec3(.012,.005,.008)*(1.-c);
 // Compress highlights before display, preserving color in the whites.
 vec3 excess=max(c-.88,vec3(0.));
 c=c-excess+excess/(1.+7.6*excess);
 gl_FragColor=vec4(c,1.);
}`;
export function createStage(canvas,parts){
 const camera=new T.OrthographicCamera(-1,1,1,-1,.05,16);
 const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 let renderer,shader;
 if(gl){
    renderer=new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true,preserveDrawingBuffer:true});
    renderer.setClearColor(0,0);
    shader=new T.ShaderMaterial({vertexShader:vert,fragmentShader:frag,side:T.DoubleSide});
 }
 const build=items=>{
    if(!renderer)return {items,software:cpu(canvas,items)};
    const scene=new T.Scene();
    for(const item of items){
      const geo=new T.BufferGeometry();
      item.original=new T.BufferAttribute(item.index,1);geo.setIndex(item.original);
      for(const [key,v,k] of [['position',item.pos,3],['normal',item.nor,3],['shade',item.shade,3],['cavity',item.occlusion,1]])
        geo.setAttribute(key,new T.BufferAttribute(v,k));
      // Store fixed albedo and material parameters in the same precision as the source.
      for(const [key,v] of [['tint',item.color],['glaze',item.mat]]){
        geo.setAttribute(key,new T.BufferAttribute(Uint8Array.from(v,x=>Math.round(x*255)),3,true));
        if(key==='tint')item.color=null;else item.mat=null;
      }
      item.obj=new T.Mesh(geo,shader);
      item.obj.frustumCulled=false;scene.add(item.obj);
    }
    return {items,scene};
 };
 const normal=build(parts);
 let detailed;
 function installHD(items){detailed=build(items)}
 const target=new T.Vector3(-.015,.935,-.075);
 const view=new T.Matrix4();
 function render(cam,w,h,ppm,dpr,fast=false,hd=false){
   const level=hd&&!fast&&detailed?detailed:normal;
   const a=cam.az*Math.PI/180, e=cam.el*Math.PI/180;
   const cx=-cam.x,cy=cam.y;
   camera.left=cx-w/(2*ppm);camera.right=cx+w/(2*ppm);
   camera.top=cy+h/(2*ppm);camera.bottom=cy-h/(2*ppm);
   camera.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(4).add(target);
   camera.lookAt(target);camera.updateProjectionMatrix();camera.updateMatrixWorld();
   const W=Math.round(w*dpr),H=Math.round(h*dpr);
   if(renderer){
     if(canvas.width!==W||canvas.height!==H)renderer.setSize(W,H,false);
     if(level===normal)for(const p of parts)if(p.fast){
       if(!p.lod)p.lod=new T.BufferAttribute(p.fast,1);
       p.obj.geometry.setIndex(fast?p.lod:p.original);
     }
     renderer.render(level.scene,camera);
   }else{
     view.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
     level.software(view.elements,camera.matrixWorldInverse.elements,W,H,fast);
   }
 }
 function update(){
   if(!renderer)return;
   for(const set of [normal,detailed])if(set)for(const p of set.items){
     p.obj.visible=p.visible;
     if(!p.visible)continue;
     const attrs=p.obj.geometry.attributes;
     if(p.blend){attrs.position.needsUpdate=attrs.normal.needsUpdate=true;}
     attrs.cavity.needsUpdate=true;
   }
 }
 return {render,update,installHD,gpu:!!renderer};
}
// Local depth-buffer rasterizer for environments where WebGL2 is disabled.
// The same mesh, camera, wardrobe, and baked contact shadows remain available.
function cpu(canvas,parts){
 const context=canvas.getContext('2d',{alpha:true});
 let image,depth,color;
 const max=Math.max(...parts.map(p=>p.count));
 const px=new Float32Array(max),py=new Float32Array(max),pz=new Float32Array(max),r=new Float32Array(max),g=new Float32Array(max),b=new Float32Array(max);
 const clip=x=>x<0?0:x>1?1:x;
 function draw(part,m,V,W,H,fast){
    const {pos,nor,occlusion,mat,shade,color:rgb}=part;
    const index=fast&&part.fast?part.fast:part.index;
    const ids=fast&&part.ids?part.ids:null;
    const length=ids?ids.length:part.count;
    for(let k=0;k<length;k++){
      const i=ids?ids[k]:k,j=i*3;
      let x=pos[j],y=pos[j+1],z=pos[j+2];
      px[i]=(m[0]*x+m[4]*y+m[8]*z+m[12]+1)*W*.5;
      py[i]=(1-m[1]*x-m[5]*y-m[9]*z-m[13])*H*.5;
      pz[i]=V[2]*x+V[6]*y+V[10]*z;
      x=nor[j];y=nor[j+1];z=nor[j+2];
      let nx=V[0]*x+V[4]*y+V[8]*z,ny=V[1]*x+V[5]*y+V[9]*z,nz=V[2]*x+V[6]*y+V[10]*z;
      if(nz<0){nx=-nx;ny=-ny;nz=-nz}
      // CPU fallback: use the same two visibility terms, with interpolated highlights.
      const kind=shade[j+2],ao=occlusion[i],front=1-shade[j],edge=1-shade[j+1];
      const key=clip(.14-.45*x+.53*y+.62*z);
      const fill=clip(.12+.77*x+.28*y+.48*z);
      const bounce=clip(.05+.19*x-.49*y+.73*z);
      const back=clip(.735*Math.abs(x)+.53*y-.57*z);
      let lit=Math.sqrt(.175+.78*((key*.75+fill*.49+bounce*.34)*(.08+.92*front)+(.40*Math.max(0,y)+1.15*back)*(.06+.94*edge)));
      const rim=(1-nz)*(1-nz);
      let spec=clip(-.31*nx+.256*ny+.915*nz);
      spec*=spec;spec*=spec;spec*=spec;spec*=spec;spec*=spec;
      const metal=mat[j+1], glow=mat[j+2];
      let light,add,green,blue,red=1;
      if(kind<.5){
        light=.405+.54*lit;add=.05*spec+.079*rim;red=.96;green=1.01;blue=1.06;
      }else if(kind<1.5){
        light=.75+.22*lit+.52*glow;add=.045*spec+.024*rim+.024;red=.94;green=1.07;blue=1.1;
      }else if(kind<3.5){
        light=(kind===3?.65+.32*lit:.51+.47*lit)+.68*glow;add=.04+.032*spec+.02*rim;
        red=.95;green=.967;blue=.934;
      }else{
        light=lit;add=.041*lit+.21*spec+.063*rim;
        red=1.21;green=.98;blue=.88;
        if(kind===4&&mat[j]>.437&&metal<.1){
          light=.24+.98*clip((front-.34)*1.7);add=.12*spec+.02*front;red=.86;green=.46;blue=.3;
        }else if(kind===5){red=1.06;green=.88;blue=.84;add*=.7}
        else if(kind===6){red=.86;green=.64;blue=.51;add*=.82}
        else if(kind===8){light*=1.25}
        if(metal>.32){
          light=.34+.5*clip((2*nz*ny+.25)*1.7)+.46*clip(1-Math.abs(nz*ny+.27)*8)+.22*lit;
          add=.07+spec*.95+rim*.2;red=1.17;green=.9;blue=.875;
        }
      }
      const falloff=kind===0?.92:kind===1?.27:kind===2?.49:kind===3?.28:kind===6?.86:.68;
      r[i]=clip((rgb[j]*light*red+add)*(1-.79*falloff*ao)+.01)*255;
      g[i]=clip((rgb[j+1]*light*green+add*.85)*(1-falloff*ao)+.005)*255;
      b[i]=clip((rgb[j+2]*light*blue+add*.81)*(1-falloff*ao)+.008)*255;
    }
    for(let i=0;i<index.length;i+=3){
      let u=index[i],v=index[i+1],w=index[i+2];
      const x=px[u],y=py[u],vx=px[v],vy=py[v],wx=px[w],wy=py[w];
      const x0=Math.max(0,Math.ceil(Math.min(x,vx,wx))),x1=Math.min(W-1,Math.floor(Math.max(x,vx,wx)));
      if(x1<x0)continue;
      const y0=Math.max(0,Math.ceil(Math.min(y,vy,wy))),y1=Math.min(H-1,Math.floor(Math.max(y,vy,wy)));
      if(y1<y0)continue;
      const det=(vx-x)*(wy-y)-(wx-x)*(vy-y);
      if(Math.abs(det)<1e-7)continue;
      const ax=(wy-y)/det,ay=(x-wx)/det,bx=(y-vy)/det,by=(vx-x)/det;
      for(let row=y0;row<=y1;row++){
         let s=(x0-x)*ax+(row-y)*ay,t=(x0-x)*bx+(row-y)*by,k=row*W+x0;
         for(let col=x0;col<=x1;col++,s+=ax,t+=bx,k++){
           if(s<0||t<0||s+t>1)continue;
           const f=1-s-t,Z=pz[u]*f+pz[v]*s+pz[w]*t;
           if(depth[k]>=Z)continue;
           depth[k]=Z;
           color[k]=0xff000000|((b[u]*f+b[v]*s+b[w]*t)<<16)|((g[u]*f+g[v]*s+g[w]*t)<<8)|((r[u]*f+r[v]*s+r[w]*t)|0);
         }
      }
    }
 }
 return (m,v,W,H,fast)=>{
    if(!image||canvas.width!==W||canvas.height!==H||image.width!==W||image.height!==H){
      canvas.width=W;canvas.height=H;
      image=context.createImageData(W,H);depth=new Float32Array(W*H);color=new Uint32Array(image.data.buffer);
    }
    depth.fill(-100);color.fill(0);
    for(const p of parts)if(p.visible)draw(p,m,v,W,H,fast);
    context.putImageData(image,0,0);
 };
}
