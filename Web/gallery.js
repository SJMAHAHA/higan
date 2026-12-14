// Existing studio plates plus the new oblique, obi and rear Cycles renders.
export const photos=[
 ['01-higan','绯色振袖',2560,3840,'振袖全身正面'],
 ['02-portrait','花簪与眸',1600,1712,'柔和眼型与彼岸花簪的面部特写'],
 ['03-moon','侧影',1104,1644,'振袖斜侧面与九尾'],
 ['04-bells','金铃结',1216,1264,'腰封、绳结与金铃特写'],
 ['05-plumes','九尾',1080,1610,'振袖背面与九尾'],
 ['06-silk','绢衣',1096,1634,'内搭造型'],
 ['07-figure','素体正面',1060,1590,'第三版素体正面'],
 ['08-reverse','素体背面',1040,1560,'第二版素体背面']
];
const path=(id,small=false)=>{
 const src='gallery/'+id+(small?'-sm':'')+'.webp';
 return globalThis.__galleryFiles?.[src] || src;
};
const number=n=>String(n).padStart(2,'0');
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
export function nearestPhoto(az,portrait,items){
 const angle=Math.abs((az%360+540)%360-180);
 if(portrait)return 1;
 if(!['g1','g2','g3','g4'].some(x=>items.has(x))){
    return items.has('g5')||items.has('g6')?5:angle>=130?7:6;
 }
 return angle>125?4:angle>28?2:0;
}
export function createGallery(onExit){
 const $=id=>document.getElementById(id);
 const modal=$('gallery'),wrap=$('photo'),strip=$('strip'),status=$('photo-status');
 const small=$('smaller'),big=$('bigger'),fit=$('fit-art'),save=$('save-art');
 const pointers=new Map();
 let which=0,img,scale=1,x=0,y=0,width=0,height=0,swipe,lastTap,timer;
 const buttons=[];
 function init(){
   for(const [i,[key,title,,,alt]] of photos.entries()){
     const b=document.createElement('button');
     b.setAttribute('aria-label',number(i+1)+' '+title+'，'+alt);
     b.title=title;
     const thumb=new Image();thumb.src=path(key,true);thumb.alt='';thumb.draggable=false;
     b.append(thumb);b.onclick=()=>show(i);strip.append(b);buttons.push(b);
   }
 }
 function place(){
   if(!img||!modal.open)return;
   const [,title,w,h]=photos[which],W=wrap.clientWidth,H=wrap.clientHeight;
   const size=Math.min(W/w,H/h);
   width=w*size;height=h*size;
   const mx=Math.max(0,(width*scale-W)/2),my=Math.max(0,(height*scale-H)/2);
   x=clamp(x,-mx,mx);y=clamp(y,-my,my);
   img.style.width=width*scale+'px';img.style.height=height*scale+'px';
   img.style.transform='translate3d(calc(-50% + '+x+'px),calc(-50% + '+y+'px),0)';
   wrap.classList.toggle('magnified',scale>1.001);
   fit.textContent=Math.round(scale*100)+'%';
   small.disabled=scale<=1.001;big.disabled=scale>=7.999;
 }
 function zoom(n,clientX,clientY,dx=0,dy=0){
   const rect=wrap.getBoundingClientRect();
   const rx=clientX==null?0:clientX-rect.left-rect.width/2;
   const ry=clientY==null?0:clientY-rect.top-rect.height/2;
   const target=clamp(n,1,8);
   x=rx+(x-rx)*target/scale+dx;y=ry+(y-ry)*target/scale+dy;
   scale=target;place();
 }
 function show(i){
   which=(i+photos.length)%photos.length;
   scale=1;x=y=0;lastTap=swipe=null;pointers.clear();
   const [key,title,w,h,alt]=photos[which];
   $('photo-count').textContent=number(which+1)+' / '+number(photos.length);
   $('photo-title').textContent=title;$('resolution').textContent=w+' × '+h;
   buttons.forEach((b,j)=>b.setAttribute('aria-pressed',j===which));
   buttons[which].scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
   clearTimeout(timer);status.hidden=true;save.disabled=true;
   const picture=new Image();img=picture;
   picture.alt=alt;picture.draggable=false;picture.decoding='async';
   picture.style.visibility='hidden';
   timer=setTimeout(()=>{status.hidden=false;status.textContent='载入渲染图…'},220);
   picture.onload=()=>{
     if(img!==picture)return;
     clearTimeout(timer);status.hidden=true;picture.style.visibility='visible';save.disabled=false;place();
   };
   picture.onerror=()=>{
     if(img!==picture)return;
     clearTimeout(timer);status.hidden=false;status.textContent='图片载入失败，点击缩略图重试';
   };
   wrap.replaceChildren(picture);place();picture.src=path(key);
 }
 $('earlier').onclick=()=>show(which-1);$('later').onclick=()=>show(which+1);
 $('leave').onclick=()=>modal.close();
 fit.onclick=()=>zoom(1);small.onclick=()=>zoom(scale/1.3);big.onclick=()=>zoom(scale*1.3);
 save.onclick=()=>{
   const a=document.createElement('a');a.href=path(photos[which][0]);
   a.download='彼岸-'+number(which+1)+'-'+photos[which][1]+'.webp';
   document.body.append(a);a.click();a.remove();
 };
 wrap.addEventListener('wheel',e=>{
   e.preventDefault();
   zoom(scale*Math.exp(-clamp(e.deltaY*(e.deltaMode===1?16:1)*(e.ctrlKey?.008:.0017),-.7,.7)),e.clientX,e.clientY);
 },{passive:false});
 const double=(x,y)=>zoom(scale>1.01?1:2.5,x,y);
 wrap.ondblclick=e=>{if(e.pointerType!=='touch'&&!e.sourceCapabilities?.firesTouchEvents)double(e.clientX,e.clientY)};
 wrap.onpointerdown=e=>{
   if(pointers.size>=2||e.button!==0)return;
   wrap.setPointerCapture(e.pointerId);
   const point={x:e.clientX,y:e.clientY};pointers.set(e.pointerId,point);
   swipe=pointers.size===1?{...point,t:performance.now()}:null;
   if(!swipe)lastTap=null;
 };
 wrap.onpointermove=e=>{
   const p=pointers.get(e.pointerId);if(!p)return;
   const dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(pointers.size===2){
     const q=[...pointers.values()].find(v=>v!==p);
     const a=Math.hypot(p.x-q.x,p.y-q.y),b=Math.hypot(e.clientX-q.x,e.clientY-q.y);
     if(a>5&&b>5)zoom(scale*b/a,(p.x+q.x)/2,(p.y+q.y)/2,dx/2,dy/2);
   }else if(scale>1){x+=dx;y+=dy;place()}
   p.x=e.clientX;p.y=e.clientY;
 };
 wrap.onpointerup=e=>{
   if(!pointers.delete(e.pointerId)||!swipe)return;
   const dx=e.clientX-swipe.x,dy=e.clientY-swipe.y,now=performance.now();
   const tap=Math.hypot(dx,dy)<9&&now-swipe.t<350;swipe=null;
   if(scale<=1.001&&Math.abs(dx)>42&&Math.abs(dx)>1.45*Math.abs(dy)){show(which+(dx<0?1:-1));return}
   if(e.pointerType==='touch'&&tap){
     if(lastTap&&now-lastTap.t<330&&Math.hypot(lastTap.x-e.clientX,lastTap.y-e.clientY)<32){
       double(e.clientX,e.clientY);lastTap=null;
     }else lastTap={x:e.clientX,y:e.clientY,t:now};
   }
 };
 wrap.onpointercancel=wrap.onlostpointercapture=e=>{if(pointers.delete(e.pointerId))swipe=null};
 modal.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.altKey||e.metaKey)return;
   const action={ArrowLeft:()=>show(which-1),ArrowRight:()=>show(which+1),Home:()=>show(0),End:()=>show(photos.length-1),'+':big.onclick,'=':big.onclick,'-':small.onclick,'0':fit.onclick}[e.key];
   if(typeof action==='function'){e.preventDefault();action();if(strip.contains(e.target))buttons[which].focus({preventScroll:true})}
 });
 modal.addEventListener('close',()=>{
   clearTimeout(timer);pointers.clear();img=null;wrap.replaceChildren();onExit();
 });
 new ResizeObserver(place).observe(wrap);
 return {open(i){modal.showModal();if(!buttons.length)init();show(i)}};
}
