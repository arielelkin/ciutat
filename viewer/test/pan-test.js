async page=>{
 await page.setViewportSize({width:1280,height:720});
 await page.goto("file:///home/ariel/repos/ciutat/Valencia.html");
 await page.waitForFunction(()=>loaded);
 const drags=[];
 for(const test of ["middle","shift","left","right"]){
  const before=await page.evaluate(()=>{cam=overview();return cam});
  await page.mouse.move(440,254);
  if(test==="shift")await page.keyboard.down("Shift");
  const button=test==="shift"?"left":test;
  await page.mouse.down({button});
  await page.mouse.move(506,294,{steps:4});
  await page.mouse.up({button});
  if(test==="shift")await page.keyboard.up("Shift");
  const result=await page.evaluate(c=>{
    const f=norm(sub(c.at,c.eye)),r=norm(cross(f,up)),u=cross(r,f),delta=sub(cam.eye,c.eye);
    const scale=canvas.clientHeight/(2*lensScale(canvas.clientWidth/canvas.clientHeight)*Math.hypot(...sub(c.at,c.eye)));
    return [Math.round(-dot(delta,r)*scale+1e-6),Math.round(dot(delta,u)*scale),Math.hypot(...sub(delta,sub(cam.at,c.at)))<1e-6,Math.hypot(...sub(cam.at,c.at))<1e-6,Math.hypot(...delta)<1e-6];
  },before);
  if(test==="left"||test==="right"){
   const delta=await page.evaluate(c=>{
    const d=sub(c.at,c.eye),[yaw,pitch]=angles();
    return [yaw-Math.atan2(d[0],-d[2]),pitch-Math.asin(d[1]/Math.hypot(...d))];
   },before);
   const expected=test==="left"?[-.264,-.128]:[-.33,.16];
   if(delta.some((v,i)=>Math.abs(v-expected[i])>1e-6))throw Error(test+JSON.stringify(delta));
  }
  drags.push([test,...result]);
  if((test==="shift"||test==="middle")&&result.slice(0,3).join(",")!=="149,90,true")throw Error(test+JSON.stringify(result));
  if((test==="left"&&!result[3])||(test==="right"&&!result[4]))throw Error("rotation regression");
 }
 for(const test of ["middle","shift"])for(const y of [1,1400]){
  await page.evaluate(y=>{cam={eye:[0,y,50],at:[0,y,0]}},y);
  await page.mouse.move(440,254);
  if(test==="shift")await page.keyboard.down("Shift");
  const button=test==="shift"?"left":test;
  await page.mouse.down({button});
  await page.mouse.move(540,254+(y===1?-1:1));
  await page.mouse.up({button});
  if(test==="shift")await page.keyboard.up("Shift");
  const result=await page.evaluate(()=>[Math.round(-cam.eye[0]*canvas.clientHeight/(100*lensScale(canvas.clientWidth/canvas.clientHeight))),cam.eye[1]]);
  if(result[0]!==225||result[1]!==y)throw Error(test+JSON.stringify(result));
  drags.push([test,...result]);
 }
 const status=await page.evaluate(async()=>{
  const counts=()=>draws.reduce((sum,d)=>sum+d.count/3,0);
  await start('light');const low=counts();
  const next=start('full');
  if(!$('quality').disabled)throw Error('selector unlocked');
  await start('light');await next;
  const high=counts();jump(1);await inspect();
  render(cam,false);
  await start('light');
  if(closeup||$('quality').disabled||counts()!==low||low>=high||g.getError())throw Error('level change');
  return [low,high,counts()]
 });
 const zooms=await page.evaluate(()=>{
  const values=[];
  for(const speed of [1,2.25,3.5]){
   $('sensitivity').value=String(speed);cam=overview();const len=angles()[2];
   canvas.dispatchEvent(new WheelEvent('wheel',{deltaY:-100}));
   const wheel=angles()[2]/len;
   canvas.dispatchEvent(new WheelEvent('wheel',{deltaY:100}));
   $('plus').click();const button=angles()[2]/len;
   $('minus').click();
   if(Math.abs(angles()[2]-len)>.001||Math.abs(wheel-Math.exp(Math.max(-.16,-.04*speed)))>.0001||Math.abs(button-.81**speed)>.0001)throw Error('zoom');
   values.push([speed,wheel,button]);
  }
  $('sensitivity').value="2.25";cam=stopPose(2);
  const target=cam.at.slice(),initial=cam.eye.slice(),forward=norm(sub(target,initial));
  for(let i=0;i<13;i++)$('plus').click();
  if(dot(sub(cam.eye,target),forward)<30)throw Error('button travel blocked');
  for(let i=0;i<13;i++)$('minus').click();
  if(Math.hypot(...sub(cam.eye,initial))>.001)throw Error('button reverse');
  return values;
 });
 return {drags,status,zooms};
}
