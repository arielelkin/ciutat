async page=>{
 await page.setViewportSize({width:720,height:460});
 await page.goto("file:///home/ariel/repos/ciutat/Valencia.html");
 await page.waitForFunction(()=>loaded);
 await page.evaluate(async()=>{if($('quality').value!=='full')await start('full');$('ui').hidden=true});
 for(let i of [1,2,4,6,-2,-1]){
  await page.evaluate(i=>{
   const [eye,at]=details[Math.abs(i)];
   cam=i>0?{eye,at}:{eye:add(at,mul(sub(at,eye),.82)),at};
   dirty=true
  },i);
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
  await page.screenshot({path:'/home/ariel/repos/ciutat/review/glaze/view'+i+'.png'})
 }
 return page.evaluate(()=>{
  $('ui').hidden=false;cam=stopPose(3);const len=angles()[2];
  canvas.dispatchEvent(new WheelEvent('wheel',{deltaY:-100}));
  const ratios=[0,50,100,165].map(t=>{const c=zoomFrame(zoomEase.time+t);return Math.hypot(...sub(c.at,c.eye))/len});
  if(!ratios.every((x,i)=>i===0||x<ratios[i-1])||g.getError())throw Error('easing');
  return [ratios,maps.length]
 });
}
