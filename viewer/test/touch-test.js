async page=>{
 const mobile=await page.context().browser().newPage({
  isMobile:true,hasTouch:true,viewport:{width:390,height:844}
 });
 try{
  await mobile.goto('http://127.0.0.1:48921/');
  await mobile.waitForFunction(()=>loaded);
  const input=await mobile.context().newCDPSession(mobile);
  for(const [index,sign] of [[3,-1],[5,1]]){
   const button=mobile.locator('#touch button').nth(index);
   const {x,y,width,height}=await button.boundingBox();
   const before=await mobile.evaluate(()=>cam.eye);
   await input.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x+width/2,y:y+height/2}]});
   await mobile.waitForTimeout(800);
   // Simulate an unrelated browser script throwing during a long press.
   const prevented=await button.evaluate(b=>{
    window.dispatchEvent(new ErrorEvent('error',{message:'undefined is not an object'}));
    return !b.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}));
   });
   await input.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
   const state=await mobile.evaluate(eye=>({
    distance:dot(sub(cam.eye,eye),norm(cross(sub(cam.at,cam.eye),up))),
    held:keys.size,visible:$('load').hidden
   }),before);
   if(!state.visible||state.held||!(sign*state.distance>0)||!prevented)
    throw Error(JSON.stringify({index,prevented,...state}));
  }
 }finally{await mobile.close()}
}
