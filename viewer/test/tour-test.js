async page=>{
 await page.setViewportSize({width:WIDTH,height:HEIGHT});
 await page.goto("file:///home/ariel/repos/ciutat/Valencia.html");
 await page.waitForFunction(()=>loaded);
 return await page.evaluate(()=>{
  let a=[];toggleTour();
  for(let i=0;i<1800&&flight;i++){
   a.push([i/10,cam.eye.map(v=>Math.round(v*1000)/1000)]);
   animate(.1)
  }
  if(flight||selected!==0)throw Error('Tour failed to return');
  return a
 })
}
