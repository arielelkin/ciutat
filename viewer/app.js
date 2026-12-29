const places=[
 ['Overview',[-155,454,804],[204,10,0],'M2 5l7-2 8 2 7-2v15l-7 2-8-2-7 2zM9 3v15M17 5v15'],
 ['Palau',[-343,43,145],[-236,32,0],'M1 18Q4 -2 25 8Q6 1 4 18M6 17Q12 2 23 10Q18 19 6 17ZM4 20H23'],
 ['Hemisfèric',[-49,6,63],[0,9,0],'M1 17Q12 -4 25 17Q13 23 1 17ZM4 15Q13 11 22 15M9 16a4 4 0 0 1 8 0'],
 ['Museu',[63,52,170],[209,20,-42],'M1 18H25M2 17L4 6L7 16L10 6L13 16L16 6L19 16L22 6L24 17M4 6H22'],
 ['Umbracle',[-48,13,107],[41,14,107],'M2 19C2 -1 18 -1 18 19M6 19C6 -1 21 -1 21 19M10 19C10 -1 24 -1 24 19M2 19H24'],
 ['Assut',[170,91,67],[399,58,-16],'M1 18H25M9 18Q11 4 5 2L22 18M5 2V18M8 7L16 18'],
 ['Àgora',[585,36,81],[470,32,1],'M3 19Q3 7 11 2L13 7L15 2Q23 7 23 19ZM11 2Q7 9 8 19M15 2Q19 9 18 19'],
 ['Oceanogràfic',[547,213,284],[718,7,-54],'M1 17Q7 19 13 4Q19 19 25 17M3 16Q6 5 13 13Q20 5 23 16M2 20Q5 18 8 20T14 20T20 20T25 20'],
 ['Entrance',[619,19,53],[659,13,-7],''],
 ['Restaurant',[646,25,-105],[695,12,-72],''],
 ['Aviary',[523,38,-80],[548,15,-23],''],
 ['Dolphinarium',[776,59,-55],[840,9,-133],'']
];
const ends=[
 [[-155,454,804],[204,10,0]],
 [[-172,25,114],[-237,28,2]],
 [[42,4,61],[0,9,1]],
 [[268,34,168],[202,20,-39]],
 [[212,13,107],[281,14,107]],
 [[303,90,-147],[407,46,-45]],
 [[556,54,-109],[470,32,0]],
 [[715,250,296],[718,7,-53]],
 [[678,13,46],[659,13,-7]],
 [[655,17,-51],[695,12,-72]],
 [[507,24,-29],[548,15,-23]],
 [[862,52,-42],[840,9,-133]]
];
const overview=()=>innerWidth<innerHeight?{eye:[-615,566,173],at:[134,10,0]}:{eye:places[0][1].slice(),at:places[0][2].slice()};
let cam=overview(),selected=0,flight=null,playing=false,elapsed=0,loaded=false,busy=false;
let dirty=true,prev=0,rest=0,hintTimer=0,wasMoving=false,hidden=false;
const keys=new Set(),pointers=new Map(),route=[1,2,3,4,5,6,10,8,9,11,7,0],coarse=matchMedia('(pointer:coarse)').matches;
const stopPose=i=>i===0?overview():({eye:places[i][1].slice(),at:places[i][2].slice()});
function hint(text,delay=4000){
 clearTimeout(hintTimer);$('hint').textContent=text;$('hint').style.opacity=1;
 if(delay)hintTimer=setTimeout(()=>$('hint').style.opacity=0,delay)
}
const svg=d=>'<svg aria-hidden="true" viewBox="0 0 26 23"><path d="'+d+'"/></svg>';
places.forEach((place,i)=>{
 place[0]=tr(place[0]);
 const [name,eye,at,path]=place;
 const btn=document.createElement('button');btn.innerHTML=svg(path)+name;if(i>7)btn.textContent=name;
 btn.title=i>7?name:name+' ('+i+')';btn.onclick=()=>jump(i);$(i>7?'park':'nav').append(btn);
});
// Shortcuts to the actual cladding surfaces, using viewer coordinates.
const details={
 1:[[-261.28,22.379,34.259],[-260.546,22.194,33.264]],
 2:[[0,5.9,16.26],[0,5.32,15.07]],
 4:[[-62.07,13.3,98.33],[-62.07,12.85,97.18]],
 6:[[496.315,20.969,20.123],[495.294,20.796,19.422]]
};
let closeup=false;
function mark(i){
 closeup=false;
 $('tiles').hidden=!(i in details);$('tiles').textContent=tr('Inspect trencadís');

 selected=i;
 for(const [k,b] of [...$('nav').children].entries())b.setAttribute('aria-current',k===Math.min(i,7));
 $('park').hidden=i<7;
 for(const [k,b] of [...$('park').children].entries())b.setAttribute('aria-current',k+8===i);
 if(i>=0){const nav=$('nav'),btn=nav.children[Math.min(i,7)];nav.scrollTo({left:btn.offsetLeft+(btn.offsetWidth-nav.clientWidth)/2,behavior:'smooth'})}
}
function tourButton(){
 $('tour').innerHTML=svg(playing?'M6 4H11V19H6ZM15 4H20V19H15Z':'M7 3L22 11.5L7 20Z')+tr(playing?'Pause':flight?.auto?'Resume':'Start tour');
}
function stop(){
 flight=null;playing=false;elapsed=0;$('progress').style.width='0';tourButton()
}
function journey(i,auto=false){
 mark(i);const to=stopPose(i),distance=Math.hypot(...sub(cam.eye,to.eye));
 const duration=auto?Math.max(3,Math.min(7,distance/56)):Math.min(3.1,1.15+distance/300);
 let lift=distance<45?0:Math.min(162,distance*.37);
 if(cam.eye[1]>200||to.eye[1]>200)lift=12;
 if(Math.max(cam.eye[0],to.eye[0])>390&&Math.min(cam.eye[0],to.eye[0])<400)lift=Math.max(lift,144);
 if(i>=7 && cam.eye[0]>490 && i!==7)lift=Math.max(22,Math.min(70,distance*.3));
 flight={from:cam,to,i,auto,duration,lift};elapsed=0;dirty=true;
 if(auto)hint(i===0?tr('Return to overview'):(i>7?'Oceanogràfic':i+' / 7')+'   ·   '+places[i][0],0);
 else if(matchMedia('(prefers-reduced-motion: reduce)').matches){cam=to;flight=null}
}
function jump(i){stop();journey(i);hint(places[i][0],1800)}
async function inspect(){
 if(busy||!(selected in details))return;
 if(closeup){jump(selected);return}
 stop();if($('quality').value!=='full')await start('full');closeup=true;
 const [eye,at]=details[selected];
 cam={eye:eye.slice(),at:at.slice()};dirty=true;
 $('tiles').textContent=tr('Back to ')+places[selected][0];
 hint('Trencadís   ·   '+places[selected][0],2400)
}
$('tiles').onclick=inspect;
function toggleTour(){
 if(playing)playing=false;
 else{if(!flight?.auto)journey(1,true);playing=true}
 tourButton();dirty=true
}
function animate(dt){
 const {from,to,i,auto,duration,lift}=flight;
 elapsed+=dt;
 let t=clamp(elapsed/duration,0,1),k=t*t*(3-2*t);
 let eye=mix(from.eye,to.eye,k),at=mix(from.at,to.at,k);
 eye[1]+=lift*4*k*(1-k);
 if(Math.hypot(eye[0]-at[0],eye[2]-at[2])<.1)eye[2]+=.2;
 cam={eye,at};
 const dwell=i===4?18:i>7?5:7;
 if(auto){
  const u=clamp((elapsed-duration)/dwell,0,1),v=u*u*(3-2*u);
  if(t===1&&i)cam={eye:mix(to.eye,ends[i][0],v),at:mix(to.at,ends[i][1],v)};
  $('progress').style.width=(100*(route.indexOf(i)+Math.min(1,elapsed/(duration+(i?dwell:0))))/route.length)+'%';
  if(i===0&&t===1){stop();hint(tr('Tour complete'))}
  else if(u===1)journey(route[route.indexOf(i)+1],true)
 }else if(t===1)flight=null;
}
let zoomEase=null;
function manual(){zoomEase=null;if(flight||playing)stop();dirty=true;rest=performance.now()+140;$('hint').style.opacity=0;clearTimeout(hintTimer)}
function angles(){
 const d=sub(cam.at,cam.eye),len=Math.hypot(...d);
 return [Math.atan2(d[0],-d[2]),Math.asin(clamp(d[1]/len,-1,1)),len]
}
function direction(y,p){return [Math.sin(y)*Math.cos(p),Math.sin(p),-Math.cos(y)*Math.cos(p)]}
function rotate(dx,dy,look){
 cam.past=0;
 manual();let [yaw,pitch,len]=angles();
 yaw+=dx;pitch=clamp(pitch+dy,-1.54,1.52);
 if(!look)pitch=Math.min(pitch,Math.asin(clamp((cam.at[1]-1)/len,-1,1)));
 const diff=mul(direction(yaw,pitch),len);
 if(look)cam.at=add(cam.eye,diff);else cam.eye=sub(cam.at,diff);
}
function translate(delta){
 manual();
 const next=add(cam.eye,delta);next[1]=clamp(next[1],1,1400);
 cam.at=add(cam.at,sub(next,cam.eye));cam.eye=next;
}
// Use the orbit depth as the reference plane for panning.
const sensitivity=()=>Number($('sensitivity').value);
function pan(dx,dy){
 const f=norm(sub(cam.at,cam.eye)),r=norm(cross(f,up)),u=cross(r,f);
 const units=2*sensitivity()*lensScale(canvas.clientWidth/canvas.clientHeight)*Math.hypot(...sub(cam.at,cam.eye))/canvas.clientHeight;
 const rise=dy*units*u[1];
 const fraction=rise?(clamp(cam.eye[1]+rise,1,1400)-cam.eye[1])/rise:1;
 translate(add(mul(r,-dx*units),mul(u,dy*units*fraction)));
}
function zoomFrame(now){
 if(!zoomEase||cam!==zoomEase.to)return cam;
 const t=clamp((now-zoomEase.time)/165,0,1);
 if(t>=1){zoomEase=null;return cam}
 const k=1-(1-t)**3;
 return {eye:mix(zoomEase.from.eye,cam.eye,k),at:mix(zoomEase.from.at,cam.at,k)};
}
function zoom(factor,ease=true){
 if(!Number.isFinite(factor)||factor<=0||factor===1)return;
 const time=performance.now(),fromView=zoomFrame(time);
 manual();
 const forward=norm(sub(cam.at,cam.eye)),distance=Math.hypot(...sub(cam.at,cam.eye));
 // Approach exponentially, then fly straight through the old focus at a
 // constant rate. Track the distance flown so reversing recovers the orbit.
 const near=closeup ? .45 : 10;
 const from=distance-(cam.past||0);
 const t=(from>near?Math.log(from/near):from/near-1)+Math.log(factor);
 const to=t>0?Math.min(2400,near*Math.exp(t)):near*(1+t);
 const radius=Math.max(near,to);
 const eye=add(cam.eye,mul(forward,from-to));
 // At the ground or ceiling keep moving horizontally without tipping the view.
 eye[1]=clamp(eye[1],1,1400);
 cam={eye,at:add(eye,mul(forward,radius)),past:radius-to};
 if(ease&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  zoomEase={from:fromView,to:cam,time};
  rest=time+175;
 }
}
function steer(dt){
 const k=s=>keys.has(s)?1:0;
 const x=k('KeyD')-k('KeyA'),z=k('KeyW')-k('KeyS'),h=k('KeyE')-k('KeyQ');
 const a=k('ArrowRight')-k('ArrowLeft'),b=k('ArrowUp')-k('ArrowDown');
 if(a||b)rotate(a*dt*1.14,b*dt*.94,true);
 if(x||h||z){
  const f=norm(sub(cam.at,cam.eye)),r=norm(cross(f,up)),d=add(mul(up,h),add(mul(f,z),mul(r,x)));
  const speed=Math.sqrt(sensitivity())*clamp(7+cam.eye[1]*.45,8,120)*(k('ShiftLeft')||k('ShiftRight')?3:1);
  translate(mul(norm(d),speed*dt))
 }
}
function tick(t){
 const dt=prev?Math.min((t-prev)/1000,.15):0;prev=t;
 if(loaded&&!busy){
  if(keys.size)steer(dt);
  const active=flight&&(!flight.auto||playing);
  if(active)animate(dt);
  const moving=!!active||t<rest;
  if(dirty||moving||wasMoving){
   render(zoomFrame(t),moving);dirty=false;wasMoving=moving;
   $('alt').textContent=Math.round(cam.eye[1])+tr(' m above pools');
   $('needle').style.transform='rotate('+(-40.56-angles()[0]*180/Math.PI)+'deg)';
  }
 }
 requestAnimationFrame(tick)
}
canvas.oncontextmenu=e=>e.preventDefault();
canvas.onmousedown=canvas.onauxclick=e=>{if(e.button===1)e.preventDefault()};
canvas.onpointerdown=e=>{
 if(e.button===1||e.shiftKey)e.preventDefault();
 canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);manual()
};
canvas.onpointermove=e=>{
 const old=pointers.get(e.pointerId);if(!old)return;
 const pos=[e.clientX,e.clientY];pointers.set(e.pointerId,pos);
 if(pointers.size===2){
  const other=[...pointers.values()].find(p=>p!==pos);
  zoom(clamp(Math.hypot(...sub(old,other))/Math.max(1,Math.hypot(...sub(pos,other))),.7,1.4)**(sensitivity()**.25),false);return
 }
 if((e.buttons&4)||((e.buttons&1)&&e.shiftKey)){
  canvas.style.cursor='move';pan(pos[0]-old[0],pos[1]-old[1]);return
 }
 canvas.style.cursor='';
 const look=!!(e.buttons&2);
 const sweep=look?1:.8;
 rotate((old[0]-pos[0])*.005*sweep,(pos[1]-old[1])*(look?.004:-.004)*sweep,look);
};
canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=e=>{pointers.delete(e.pointerId);canvas.style.cursor=''};
canvas.addEventListener('wheel',e=>{
 e.preventDefault();
 const pixels=e.deltaY*(e.deltaMode===1?24:e.deltaMode===2?canvas.clientHeight:1);
 zoom(Math.exp(clamp(pixels*.0004*sensitivity(),-.16,.16)));
},{passive:false});
$('plus').onclick=()=>zoom(.81**sensitivity());
$('minus').onclick=()=>zoom(.81**-sensitivity());
$('compass').onclick=()=>rotate(-40.56*Math.PI/180-angles()[0],0,true);
$('tour').onclick=toggleTour;
for(const [button,box,close] of [['help','helpbox','close'],['sources','sourcebox','closeSources']]){
 const dialog=$(box);
 $(button).onclick=()=>{if(playing)toggleTour();keys.clear();dialog.showModal()};
 $(close).onclick=()=>dialog.close();
 dialog.onclick=e=>{
  const r=dialog.getBoundingClientRect();
  if(e.target===dialog&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))dialog.close();
 };
}
$('full').onclick=()=>{(document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()).catch(()=>hint(tr('Fullscreen unavailable')))};
if(!document.fullscreenEnabled)$('full').hidden=true;
$('touch').oncontextmenu=e=>e.preventDefault();
$('touch').addEventListener('touchstart',e=>e.preventDefault(),{passive:false});
for(let [letter,symbol,label] of [['Q','−','Descend'],['W','↑','Forward'],['E','+','Climb'],['A','←','Left'],['S','↓','Back'],['D','→','Right']]){
 const b=document.createElement('button');b.textContent=symbol;b.setAttribute('aria-label',tr(label));
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys.add('Key'+letter)};
 b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>keys.delete('Key'+letter);$('touch').append(b)
}
window.onkeydown=e=>{
 if(busy||$('sourcebox').open||$('helpbox').open||e.metaKey||e.ctrlKey||e.altKey||!loaded)return;
 const code=e.code;
 if(/^(Key[WASDQE]|Arrow(Up|Down|Left|Right)|Shift(Left|Right))$/.test(code)){e.preventDefault();keys.add(code);return}
 if(e.repeat)return;
 if(/^Digit[0-7]$/.test(code))jump(+code.slice(-1));
 if(code==='Space'&&!e.target.closest('button,select,input,a,textarea')){e.preventDefault();toggleTour()}
 if(code==='KeyT')inspect();
 if(code==='KeyF'&&document.fullscreenEnabled)$('full').click();
 if(code==='KeyH'||(code==='Escape'&&hidden)){$('ui').hidden=hidden=!hidden}
 if(code==='Slash')$('help').click();
 if(code==='Escape'){stop();hint(tr('Free flight'))}
};
window.onkeyup=e=>keys.delete(e.code);
window.onblur=()=>{keys.clear();pointers.clear();if(playing)toggleTour()};
let portrait=innerWidth<innerHeight;
window.onresize=()=>{
 if(!flight&&selected===0&&portrait!==(innerWidth<innerHeight)&&cam.eye[1]>300)cam=overview();
 portrait=innerWidth<innerHeight;dirty=true;
};
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(Error(tr('Graphics context lost. Reload the page to resume.')))});
async function start(detail){
 if(busy)return;
 $('quality').disabled=true;
 busy=true;$('load').hidden=false;$('quality').value=detail;
 await new Promise(resolve=>requestAnimationFrame(resolve));
 await loadModel(detail);loaded=true;busy=false;$('quality').disabled=false;
 if(detail==='light'&&closeup)jump(selected);
 dirty=true;
 render(cam,false);$('load').hidden=true;
 hint(coarse?tr('Drag to orbit · Pinch to zoom · Hold arrows to fly'):tr('Drag to orbit   ·   Shift + drag to pan   ·   Scroll to zoom   ·   WASD to fly'),8500)
}
$('quality').onchange=e=>start(e.target.value);
tourButton();mark(0);requestAnimationFrame(tick);
start(coarse||slow?'light':'full');
