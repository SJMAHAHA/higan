import {MeshoptDecoder as decoder} from './stage.mjs';
function unpack(buf, range, length, stride, isIndex=false){
  const out=new Uint8Array(length*stride);
  const inBytes=buf.subarray(range[0],range[0]+range[1]);
  if(isIndex) decoder.decodeIndexBuffer(out,length,stride,inBytes);
  else decoder.decodeVertexBuffer(out,length,stride,inBytes);
  return out;
}
export function decode(input){
 const n=new DataView(input).getUint32(0,true);
 const entries=JSON.parse(new TextDecoder().decode(new Uint8Array(input,4,n)));
 const bin=new Uint8Array(input,4+n);
 return Object.entries(entries).map(([name,info])=>{
   const {count,attr,tri,faces,morph}=info;
   const q=unpack(bin,attr,count,20), s=new Int8Array(q.buffer), v=new Int16Array(q.buffer);
   const index=new Uint32Array(unpack(bin,tri,faces*3,4,true).buffer);
   const floats=()=>new Float32Array(count*3);
   const pos=floats(), nor=floats(), color=floats(), ao=floats(), mat=floats(), shade=new Float32Array(count*3);
   const kind=({body:0,nails:0,face:1,hair:2,ears:3,tails:3,g2:4,g8:5,stand:6,support:6,g9:6,g3:8,g11:8})[name]??7;
   for(let i=0, j=0; i<count; i++){
      shade[j]=q[20*i+18]/255; shade[j+1]=q[20*i+19]/255; shade[j+2]=kind;
      for(let f=0;f<3;f++,j++){
         pos[j]=v[10*i+f]/30000+(f===1?1:0);
         nor[j]=s[20*i+6+f]/127;
         color[j]=q[20*i+9+f]/255;
         ao[j]=q[20*i+12+f]/255;
         mat[j]=q[20*i+15+f]/255;
      }
   }
   const item={name,count,index,pos,nor,color,ao,mat,shade,visible:true,occlusion:new Float32Array(count)};
   if(morph){
      const data=unpack(bin,morph,count,28);
      item.blend={base:pos.slice(),normal:nor.slice(),d:new Int16Array(data.buffer),n:new Int8Array(data.buffer)};
   }
   return item;
 });
}
export function updateParts(parts,state){
  const on=id=>state.has('g'+id);
  const keys=[!on(5),!on(6),!on(8),!on(6)&&!on(7)&&!on(3)&&!on(4)].map(Number);
  for(const part of parts){
    const {name,blend,pos,nor,ao,occlusion,count}=part;
    part.visible=name==='support'?state.has('stand')&&!on(9):(!name.startsWith('g')&&name!=='tails'&&name!=='stand')||state.has(name);
    if(!part.visible)continue;
    if(blend){
      const {base,normal,d,n}=blend;
      for(let i=0,j=0;i<count;i++){
        const offset=i*14, ns=i*28+24, changed=keys[n[ns+3]];
        for(let c=0;c<3;c++,j++){
          pos[j]=base[j]+(keys[0]*d[offset+c]+keys[1]*d[offset+3+c]+keys[2]*d[offset+6+c]+keys[3]*d[offset+9+c])/650000;
          nor[j]=changed?n[ns+c]/127:normal[j];
        }
      }
    }
    let a=on(3)||on(4)||on(1)||on(2)?0:1;
    if(name==='face'||name==='ears'||name==='hair')a=on(11)?0:2;
    if(name==='nails')a=keys[3]?2:0;
    if(name==='support')a=2;
    const collar=on(10),top=on(5),bottom=on(6),sleeves=on(1),obi=on(3),apron=on(4),socks=on(8);
    const softness=({face:.57,body:.74,hair:.79,tails:.87,ears:.78,g11:.9})[name]||1;
    for(let i=0;i<count;i++){
      let u=a;
      if(name==='body'){
        const y=pos[i*3+1],x=pos[i*3];
        if(y>1.51)u=collar?1:2;
        else if(y>1.245)u=sleeves&&Math.abs(x)>.17?0:top?1:2;
        else if(y>.93)u=bottom?(obi&&apron?0:1):2;
        else u=socks?1:2;
      }
      occlusion[i]=ao[3*i+u]*softness;
    }
  }
}
export function addMotion(parts,input){
 const length=new DataView(input).getUint32(0,true);
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(input,4,length)));
 const bin=new Uint8Array(input,4+length);
 for(const p of parts){
   const range=meta[p.name];
   const fast=new Uint32Array(unpack(bin,range,range[2],4,true).buffer);
   const seen=new Uint8Array(p.count);
   for(let i=0;i<fast.length;i++)seen[fast[i]]=1;
   const ids=new Uint32Array(p.count);
   let end=0;
   for(let i=0;i<p.count;i++)if(seen[i])ids[end++]=i;
   p.fast=fast;p.ids=ids.subarray(0,end);
 }
}
