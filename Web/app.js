import {createGallery,nearestPhoto} from './gallery.js';
import {decode,updateParts,addMotion} from './model.js';
import {createStage} from './renderer.js';
import {backdrop,emblem} from './art.js';
const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)];
const main=$('main'),canvas=$('#figure'),sky=$('#sky'),poster=$('#poster'),prog=$('#progress'),slider=$('#parts'),help=$('#help-dialog');
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const buttons=all('[data-view]'),looks=all('[data-outfit]'),spin=$('#spin');
const partNames=['振袖','曳裾','腰封与铃铛','前垂与缎带','上衣','下装','吊带','长袜','木屐','颈铃','彼岸花簪','九尾','台座'];
const codes=partNames.map((_,i)=>i===11?'tails':i===12?'stand':'g'+(i+1));
const presets=[codes,codes.slice(4),codes.slice(10)];
let state=new Set(codes),parts=[],stage,spinOn=false,pinned='front',pending=0,msgTimer,angTimer,tween,prev,settleTimer;
let w=0,h=0,px=0,cx=0,cy=0,mobile=false;
const start={az:0,el:4.7,x:0,y:0,zoom:1};
const cam={...start},pointers=new Map();
const quality=$('#quality'),gallery=$('#gallery');
let hdParts=null,hdOn=false,resumeSpin=false;
const album=createGallery(()=>{
 if(resumeSpin)rotate(true);else requestFrame();
 resumeSpin=false;
});
$('#album').onclick=()=>{
 resumeSpin=spinOn;rotate(false);tween=null;
 album.open(nearestPhoto(cam.az,pinned==='face'||cam.y>.58&&cam.zoom>=2,state));
};
emblem($('#lily'));
function notify(txt){
  const el=$('#message');el.textContent=txt;el.classList.add('visible');$('#angle').classList.remove('visible');
  clearTimeout(msgTimer);msgTimer=setTimeout(()=>el.classList.remove('visible'),2200);
}
function indicate(){
 const el=$('#angle');el.textContent=(Math.round(cam.az)%360+360)%360+'°';
 el.classList.add('visible');clearTimeout(angTimer);angTimer=setTimeout(()=>el.classList.remove('visible'),800);
}
function selectView(key){
 pinned=key;buttons.forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===key));
}
function constrain(){
 const xMax=.6+Math.max(0,(w/2-36)/(px*cam.zoom)-.36);
 const yMax=.88+Math.max(0,(h/2-70)/(px*cam.zoom)-.5);
 cam.x=clamp(cam.x,-xMax,xMax);cam.y=clamp(cam.y,-yMax,yMax);
}
function fit(){
 w=main.clientWidth;h=main.clientHeight;mobile=matchMedia('(max-width:720px) and (orientation:portrait)').matches;
 const short=h<=540&&!mobile;
 const top=mobile?Math.max(70,h*.09):short?8:Math.max(18,h*.041);
 const bottom=mobile?Math.max(145,h*.19):short?55:Math.max(82,h*.136);
 px=Math.min((h-top-bottom)/1.98,(mobile?w-49:w-Math.min(316,w*.31))/1.38);
 cx=w*.5+(mobile?9:0);cy=top+(h-bottom-top)*.5;
 Object.assign(poster.style,{height:px*2.17875+'px',left:cx+'px',top:cy+'px'});
 backdrop(sky,w,h,cx,cy,px);requestFrame();
}
function requestFrame(){
 if(!pending)pending=requestAnimationFrame(frame);
}
function draw(high=false){
 if(!stage||gallery.open)return;
 const moving=(spinOn||tween||pointers.size||settleTimer)&&!high;
 const cap=moving?(stage.gpu?1080000:360000):high?(hdOn?7350000:4900000):stage.gpu?(hdOn?5150000:3350000):2300000;
 const dpr=window.devicePixelRatio||1;
 const target=moving?Math.min(1.16,dpr):high?(hdOn?4:3):Math.min(3,Math.max(dpr,stage.gpu?(hdOn?2:1.48):1.22));
 const ratio=Math.min(target,Math.sqrt(cap/(w*h)),4096/Math.max(w,h));
 const ppm=px*cam.zoom;
 stage.render({...cam,x:cam.x+(cx-w*.5)/ppm,y:cam.y+(cy-h*.5)/ppm},w,h,ppm,ratio,!!moving,hdOn);
}
function frame(now){
 pending=0;
 if(tween){
   const k=clamp((now-tween.start)/tween.duration,0,1);
   const t=k*k*(3-2*k);
   for(let field in cam)cam[field]=tween.from[field]+(tween.to[field]-tween.from[field])*t;
   if(k===1)tween=null;
 }else if(spinOn){
   cam.az+=Math.min(180,now-(prev||now))*.0156;
 }
 prev=now;
 draw();
 $('#zoom').textContent=Math.round(cam.zoom*100)+'%';
 $('#less').disabled=cam.zoom<=.551;$('#more').disabled=cam.zoom>=8.99;
 if(stage&&(tween||spinOn))requestFrame();
}
function rotate(on){
 spinOn=on;prev=0;
 if(on){tween=null;selectView(null)}
 spin.setAttribute('aria-pressed',on);spin.querySelector('use').setAttribute('href',on?'#pause':'#play');
 spin.querySelector('span').textContent=on?'暂停旋转':'自动旋转';requestFrame();
}
function changeView(k){
 rotate(false);selectView(k);
 const to={...start};
 if(k==='face')Object.assign(to,{x:.019,y:.715,zoom:3.75,el:2.2});
 if(k==='side')to.az=90;
 if(k==='back')to.az=180;
 to.az+=Math.round((cam.az-to.az)/360)*360;
 tween={from:{...cam},to,start:performance.now(),duration:matchMedia('(prefers-reduced-motion: reduce)').matches?0.001:530};
 requestFrame();
}
function zoomAt(value,x=cx,y=cy){
 tween=null;const next=clamp(value,.55,9);
 cam.x+=(x-cx)/px*(1/next-1/cam.zoom);
 cam.y+=(y-cy)/px*(1/next-1/cam.zoom);
 cam.zoom=next;
 if(pinned==='face')selectView(null);
 constrain();requestFrame();
}
function center(){
 tween=null;cam.x=0;cam.y=0;cam.zoom=1;
 if(pinned==='face')selectView('front');requestFrame();
}
function refresh(){
 if(stage){
   updateParts(parts,state);
   if(hdParts)updateParts(hdParts,state);
   stage.update();requestFrame();
 }
 all('#list button').forEach(b=>b.setAttribute('aria-checked',state.has(b.dataset.part)));
 looks.forEach((b,i)=>b.setAttribute('aria-pressed',presets[i].length===state.size&&presets[i].every(k=>state.has(k))));
}
function choose(k){
 state=new Set(presets[k]);refresh();
}
partNames.forEach((label,i)=>{
 const el=document.createElement('button');el.setAttribute('role','switch');el.dataset.part=codes[i];
 el.textContent=label;el.append(document.createElement('i'));
 el.onclick=()=>{const k=codes[i];if(state.has(k))state.delete(k);else state.add(k);refresh()};
 $('#list').append(el);
});
function panel(visible){
 slider.hidden=!visible;$('#adjust').setAttribute('aria-expanded',visible);
 if(visible)$('#close-parts').focus({preventScroll:true});
 else $('#adjust').focus({preventScroll:true});
}
$('#adjust').onclick=()=>panel(true);
$('#done').onclick=$('#close-parts').onclick=()=>panel(false);
$('#restore').onclick=()=>choose(0);
looks.forEach((b,i)=>b.onclick=()=>choose(i));
buttons.forEach(b=>b.onclick=()=>changeView(b.dataset.view));
$('#reset-view').onclick=()=>changeView('front');
$('#zoom').onclick=center;
$('#more').onclick=()=>zoomAt(cam.zoom*1.25);
$('#less').onclick=()=>zoomAt(cam.zoom/1.25);
spin.onclick=()=>rotate(!spinOn);
$('#guide').onclick=()=>help.showModal();
$('#close-help').onclick=()=>help.close();
help.onclick=e=>{if(e.target===help){const r=help.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)help.close()}};
function fsUpdate(){
 let full=!!document.fullscreenElement||main.classList.contains('quiet');
 const b=$('#fullscreen');b.dataset.tip=full?'退出全屏':'全屏';b.setAttribute('aria-label',b.dataset.tip);
 b.querySelector('use').setAttribute('href',full?'#shrink':'#expand');
}
$('#fullscreen').onclick=async()=>{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 if(main.classList.contains('quiet'))main.classList.remove('quiet');
 else try{await main.requestFullscreen()}catch{main.classList.add('quiet')}
 fsUpdate();fit();
};
document.addEventListener('fullscreenchange',fsUpdate);
$('#capture').onclick=()=>{
 if(!stage){notify('模型载入后即可保存');return}
 draw(true);
 const out=document.createElement('canvas');out.width=canvas.width;out.height=canvas.height;
 const c=out.getContext('2d');c.drawImage(sky,0,0,out.width,out.height);c.drawImage(canvas,0,0);
 out.toBlob(blob=>{
   if(!blob){notify('保存失败，请重试');return}
   const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='彼岸-'+((Math.round(cam.az)%360+360)%360)+'度.png';
   document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),15000);notify('已生成 PNG 图片');
 },'image/png');requestFrame();
};
canvas.oncontextmenu=e=>e.preventDefault();
canvas.addEventListener('wheel',e=>{
 e.preventDefault();
 clearTimeout(settleTimer);settleTimer=setTimeout(()=>{settleTimer=0;requestFrame()},145);
 const f=e.deltaMode===1?16:1;
 zoomAt(cam.zoom*Math.exp(-clamp(e.deltaY*f*(e.ctrlKey?.007:.00135),-.72,.72)),e.clientX,e.clientY);
},{passive:false});
canvas.addEventListener('pointerdown',e=>{
 if(pointers.size>=2)return;
 canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});tween=null;
 if(spinOn)rotate(false);
});
canvas.addEventListener('pointermove',e=>{
 if(!pointers.has(e.pointerId))return;
 const old=pointers.get(e.pointerId),x=e.clientX,y=e.clientY;
 const dx=x-old.x,dy=y-old.y;
 if(pointers.size===2){
   const o=[...pointers.values()].find(q=>q!==old);
   const a=Math.hypot(old.x-o.x,old.y-o.y),b=Math.hypot(x-o.x,y-o.y);
   if(a>8&&b>8)zoomAt(cam.zoom*b/a,(old.x+o.x)*.5,(old.y+o.y)*.5);
   cam.x+=dx/(px*cam.zoom*2);cam.y+=dy/(px*cam.zoom*2);
 }else if(e.buttons===2||e.buttons===4||e.shiftKey){
   cam.x+=dx/(px*cam.zoom);cam.y+=dy/(px*cam.zoom);
 }else{
   cam.az-=dx*235/Math.max(290,px*1.52)/Math.pow(cam.zoom,.54);
   cam.el=clamp(cam.el+dy*.19/Math.sqrt(cam.zoom),-26,42);
   selectView(null);indicate();
 }
 old.x=x;old.y=y;constrain();requestFrame();
});
function end(e){pointers.delete(e.pointerId);requestFrame()}
for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,end);
canvas.ondblclick=e=>{if(cam.zoom>=2)center();else zoomAt(cam.zoom*2.15,e.clientX,e.clientY)};
window.addEventListener('keydown',e=>{
 if(gallery.open||help.open||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.key==='Escape'){
   if(!slider.hidden)panel(false);
   else if(main.classList.contains('quiet')){main.classList.remove('quiet');fsUpdate()}
   return;
 }
 if(e.key===' '&&e.target.closest('button'))return;
 if(e.key===' '){e.preventDefault();rotate(!spinOn)}
 if(e.key.toLowerCase()==='r')changeView('front');
 if(e.key==='+'||e.key==='=')zoomAt(cam.zoom*1.25);
 if(e.key==='-')zoomAt(cam.zoom/1.25);
 if(e.key.startsWith('Arrow')){
   e.preventDefault();rotate(false);tween=null;selectView(null);
   cam.az+=e.key==='ArrowLeft'?-12:e.key==='ArrowRight'?12:0;
   cam.el=clamp(cam.el+(e.key==='ArrowUp'?5:e.key==='ArrowDown'?-5:0),-26,42);indicate();requestFrame();
 }
});
canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();notify('图形资源正在恢复')});
canvas.addEventListener('webglcontextrestored',()=>{stage?.update();requestFrame()});
new ResizeObserver(fit).observe(main);
fit();refresh();
const chunks=['porcelain','silk','adornments'];
async function detailedModel(){
 let worker;
 const threaded=!globalThis.__galleryFiles&&typeof Worker!=='undefined';
 // Decode one chunk at a time to bound peak memory, and keep the 3D controls live.
 const result=[];
 try{
   for(const key of chunks){
     const response=await fetch('hd/'+key+'.bin');
     if(!response.ok)throw new Error('HD '+response.status);
     const buffer=await response.arrayBuffer();
     let items;
     if(threaded&&key===chunks[0]){
       try{worker=new Worker('hd-worker.js',{type:'module'})}catch{}
     }
     if(worker){
       try{
         items=await new Promise((resolve,reject)=>{
           const timeout=setTimeout(()=>reject(new Error('Worker timeout')),15000);
           worker.onmessage=e=>{clearTimeout(timeout);resolve(e.data)};
           worker.onmessageerror=worker.onerror=e=>{e.preventDefault();clearTimeout(timeout);reject(new Error('Worker'))};
           worker.postMessage(buffer);
         });
       }catch{worker.terminate();worker=null}
     }
     if(!items){
       await new Promise(resolve=>setTimeout(resolve,10));
       items=decode(buffer);
     }
     result.push(...items);
     quality.querySelector('b').textContent=(chunks.indexOf(key)+1)+'/3';
   }
 }finally{worker?.terminate()}
 return result;
}
quality.onclick=async()=>{
 if(!stage||quality.disabled)return;
 if(!hdParts){
   quality.disabled=true;quality.setAttribute('aria-busy','true');
   quality.querySelector('b').textContent='0/3';
   notify('高清模型载入中，仍可旋转查看');
   try{
     const detailed=await detailedModel();
     updateParts(detailed,state);stage.installHD(detailed);stage.update();hdParts=detailed;
   }catch(err){
     console.error(err);notify('高清模型载入失败，可点击 HD 重试');return;
   }finally{
     quality.disabled=false;quality.removeAttribute('aria-busy');quality.querySelector('b').textContent='HD';
   }
 }
 hdOn=!hdOn;
 quality.setAttribute('aria-pressed',hdOn);
 quality.dataset.tip=hdOn?'切回标准模型':'切换到高清模型';
 if(spinOn)rotate(false);
 notify(hdOn?'已开启高清 · 静止时显示全部细节':'已切回标准模型');
 requestFrame();
};
async function load(){
 try{
    let done=0;
    const src=await Promise.all(chunks.map(async key=>{
      const r=await fetch(key+'.bin');
      if(!r.ok)throw new Error('Model '+r.status);
      const data=await r.arrayBuffer();
      prog.textContent='正在载入模型 · '+Math.round(++done/3*100)+'%';
      return data;
    }));
    parts=src.flatMap(decode);
    stage=createStage(canvas,parts);refresh();draw();main.classList.add('loaded');
    requestFrame();
    prog.hidden=true;quality.disabled=false;
    fetch(stage.gpu?'motion.bin':'lite.bin').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)addMotion(parts,b)}).catch(()=>{});
 }catch(e){
    console.error(e);
    prog.innerHTML='模型载入失败<button type="button">重新载入</button>';prog.querySelector('button').onclick=()=>location.reload();
 }
}
load();
