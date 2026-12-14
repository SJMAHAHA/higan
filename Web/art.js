const TAU=Math.PI*2;
function brush(ctx,x,y,r,stops,stretch=1){
 ctx.save();ctx.translate(x,y);ctx.scale(1,stretch);
 let g=ctx.createRadialGradient(0,0,0,0,0,r);
 for(const [k,v] of stops)g.addColorStop(k,v);
 ctx.fillStyle=g;ctx.fillRect(-r,-r,r*2,r*2);ctx.restore();
}
function lily(ctx,x,y,R,roll,opacity,mark=false){
 ctx.save();ctx.translate(x,y);ctx.scale(R/100,R/100);ctx.rotate(roll);ctx.globalAlpha*=opacity;
 for(let j=0;j<6;j++){
   ctx.save();ctx.rotate((j-2.5)*.56);ctx.translate(0,-18);
   for(let k=0;k<4;k++){
     ctx.save();ctx.rotate(-.55+k*.35+.13*Math.sin(20*j+9*k));ctx.scale(.83+.36*Math.cos(j+k)**2,.85+.22*Math.cos(k+2*j));
     ctx.beginPath();ctx.moveTo(0,2);ctx.bezierCurveTo(25,-36,-16,-58,-33,-42);ctx.bezierCurveTo(-48,-26,-27,-13,-19,-26);
     ctx.bezierCurveTo(-33,-15,-40,-30,-30,-37);ctx.bezierCurveTo(-18,-44,13,-34,0,2);
     ctx.fillStyle=mark?['#e34443','#fa7b5e','#b61c32','#ee5753'][k]:['#740c22','#ac1b2c','#9b0d22','#cb2936'][k];
     ctx.fill();ctx.restore();
   }
   for(let k=0;k<5;k++){
     ctx.save();ctx.rotate(-.45+.21*k);
     let l=64+21*Math.cos(k*23+j*12);
     let u=(k-2)*9;
     ctx.lineWidth=mark?2.1:.92;ctx.strokeStyle=mark?'#ed5e46':'#e23b3f';
     ctx.beginPath();ctx.moveTo(0,3);ctx.bezierCurveTo(9,-28,u*2-42,-l+12,u,-l);ctx.stroke();
     ctx.fillStyle=mark?'#ffcc7e':'#fa9e60';ctx.beginPath();ctx.ellipse(u,-l,mark?4:2.1,mark?2:1.05,-.38,0,TAU);ctx.fill();ctx.restore();
   }
   ctx.restore();
 }
 ctx.restore();
}
export function emblem(c){
 c.width=260;c.height=240;
 const ctx=c.getContext('2d');
 lily(ctx,128,150,125,.16,1,true);
 ctx.beginPath();ctx.moveTo(128,148);ctx.bezierCurveTo(124,170,142,208,108,233);
 ctx.strokeStyle='#ef6549';ctx.lineWidth=4;ctx.stroke();
}
export function backdrop(canvas,w,h,cx,cy,scale){
 const dpr=Math.min(2,window.devicePixelRatio||1);
 const ctx=canvas.getContext('2d');
 canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
 ctx.scale(dpr,dpr);
 let seed=7251; const rng=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
 const sm=w<=720, s=Math.min(1.8,h/910,w/1060);
 const fill=(a,b,c)=>{let f=ctx.createLinearGradient(0,0,0,h);f.addColorStop(0,a);f.addColorStop(.68,b);f.addColorStop(1,c);ctx.fillStyle=f;ctx.fillRect(0,0,w,h)};
 fill('#160b16','#2c101f','#130c14');
 const R=scale*.793;
 brush(ctx,cx,cy-.24*scale,Math.max(w*.54,scale*1.18),[[0,'#c46b5b'],[.48,'#762337d9'],[.78,'#3b1326a0'],[1,'#2f142000']],.87);
 brush(ctx,cx,cy+.22*scale,scale,[[0,'#ae424e77'],[1,'#43101e00']]);
 // A translucent moon above the lacquer stage.
 const my=cy-scale*.186,r=R*.95;
 brush(ctx,cx,my,r*1.2,[[0,'#f7b783c9'],[.62,'#db735c6e'],[.89,'#bc424229'],[1,'#c9454700']]);
 let orb=ctx.createLinearGradient(cx,my-r,cx,my+r);
 orb.addColorStop(0,'#ffb87347');orb.addColorStop(.48,'#f8987244');orb.addColorStop(.95,'#c8615d00');
 ctx.beginPath();ctx.arc(cx,my,r,0,TAU);ctx.fillStyle=orb;ctx.fill();
 // Diffused layers of haze, then grain.
 for(let i=0;i<88;i++){
    let xx=rng()*w,yy=cy+(rng()-.5)*scale*2;
    brush(ctx,xx,yy,(rng()*.48+.14)*scale,[[0,i%2?'#f4ab800a':'#310a260e'],[1,'#72323700']],.26+rng()*.43);
 }
 ctx.save();ctx.translate(cx,my);
 function arc(ra,a,b,opacity,thick){
   ctx.lineWidth=thick;ctx.strokeStyle='rgba(255,201,132,'+opacity+')';
   ctx.beginPath();ctx.arc(0,0,ra,a,b);ctx.stroke();
 }
 arc(r,-Math.PI*1.13,.13*Math.PI,.48,.95);
 arc(r+6,-Math.PI*.98,-.02*Math.PI,.3,.65);
 arc(r+17,-Math.PI*1.04,-.64*Math.PI,.56,.65);
 arc(r+17,-Math.PI*.36,.04*Math.PI,.56,.65);
 arc(r+20,-Math.PI*.93,-.70*Math.PI,.46,1);
 arc(r+20,-Math.PI*.30,-.07*Math.PI,.46,1);
 for(let side of [-1,1])for(let i=0;i<4;i++){
    ctx.save();ctx.rotate(-Math.PI/2+side*(.44+i*.35));
    ctx.translate(r+17,0);ctx.rotate(Math.PI/4);ctx.fillStyle='#f9cd84';ctx.fillRect(-2.1,-2.1,4.2,4.2);
    ctx.strokeStyle='#f2bb7a9e';ctx.lineWidth=.8;ctx.strokeRect(-4,-4,8,8);ctx.restore();
 }
 ctx.restore();
 const floor=cy+scale*.945;
 brush(ctx,cx,floor,scale*1.35,[[0,'#de8c6788'],[.47,'#951e34a3'],[1,'#300c2000']],.19);
 brush(ctx,cx,floor+scale*.018,scale*.90,[[0,'#180911f7'],[.65,'#170911b5'],[1,'#1f0e1300']],.11);
 for(let j=0;j<2;j++){
    ctx.strokeStyle=j?'#ffd8922c':'#ffcb7c66';ctx.lineWidth=.8;ctx.beginPath();
    ctx.ellipse(cx,floor,scale*(.77+j*.036),scale*(.078+j*.004),0,0,TAU);ctx.stroke();
 }
 // Blurred clusters of red spider lilies at the edges.
 if(!sm)for(let side of [-1,1]){
   ctx.save();ctx.translate(side<0?0:w,h);ctx.scale(-side,1);
   for(let j=0;j<9;j++){
     let xx=(rng()*w*.165),yy=-(h*(.06+rng()*.25)),size=h*(.038+.079*rng());
     ctx.beginPath();ctx.moveTo(xx,yy);ctx.quadraticCurveTo(xx-14,yy*.5,xx+size*.4,0);
     ctx.strokeStyle='#b9303545';ctx.lineWidth=1.5;ctx.stroke();
     lily(ctx,xx,yy,size,-.6+rng(),.085+rng()*.13);
   }
   ctx.save();ctx.filter='blur(2px)';lily(ctx,w*.014,-h*.186,h*.148,.22,.33);ctx.restore();
   ctx.restore();
 }
 const edge=ctx.createLinearGradient(0,0,w,0);
 for(let [k,v] of [[0,.35],[.25,.02],[.5,0],[.76,.02],[1,.33]])edge.addColorStop(k,'rgba(9,4,13,'+v+')');
 ctx.fillStyle=edge;ctx.fillRect(0,0,w,h);
 fill('#110a1390','#20091900',sm?'#0b0712d9':'#0d0711b8');
 for(let j=0;j<(sm?100:315);j++){
   let px=rng()*w,py=rng()*h,rad=.28+1.1*rng()**3;
   if(j%11===0)brush(ctx,px,py,11,[[0,'#ffba6046'],[1,'#ffab3500']]);
   ctx.fillStyle='rgba(255,202,123,'+(.14+.7*rng())+')';
   ctx.beginPath();ctx.arc(px,py,rad,0,TAU);ctx.fill();
 }
 for(let i=0;i<(sm?11:36);i++){
   let xx=rng()*w,yy=rng()*h;
   if(Math.abs(xx-cx)<.21*scale)continue;
   let k=(.24+.85*rng()**2)*Math.max(s,.64);
   ctx.save();ctx.translate(xx,yy);
   ctx.rotate(-2.3+rng()*4.6);ctx.scale(k,k*(.34+.66*rng()));
   if(i%4===0)ctx.filter='blur(1.8px)';
   let g=ctx.createLinearGradient(-10,-5,7,7);
   g.addColorStop(0,'#fc9375c9');g.addColorStop(.34,'#dd3845cc');g.addColorStop(1,'#93082776');
   ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(-12,1);ctx.bezierCurveTo(-6,3,-1,-8,12,-4);ctx.bezierCurveTo(7,4,-3,10,-12,1);ctx.fill();
   ctx.restore();
 }
 const grain=document.createElement('canvas');grain.width=grain.height=160;
 const gx=grain.getContext('2d'), buf=gx.createImageData(160,160);
 for(let i=0;i<buf.data.length;i+=4){const c=rng()*256;buf.data.set([c,c,c,10],i);}
 gx.putImageData(buf,0,0);ctx.fillStyle=ctx.createPattern(grain,'repeat');ctx.fillRect(0,0,w,h);
}
