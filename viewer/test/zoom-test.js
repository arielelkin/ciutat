async page=>{
 await page.setViewportSize({width:840,height:500});
 await page.goto("file:///home/ariel/repos/ciutat/Valencia.html");
 await page.waitForFunction(()=>loaded);
 return page.evaluate(()=>{
  const wheel=(deltaY,deltaMode=0)=>canvas.dispatchEvent(new WheelEvent('wheel',{deltaY,deltaMode}));
  const traces=[];
  for(const id of [0,1,2,3,4,5,6,7,8,9,10,11]){
   cam=stopPose(id);const initial=cam.eye.slice(),target=cam.at.slice(),dir=norm(sub(target,initial));
   const samples=[];
   const range=Math.hypot(...sub(target,initial));
   for(let i=0;i<168;i++){
    wheel(-100);
    samples.push([dot(sub(cam.eye,target),dir),cam.eye[1]]);
   }
   if(Math.abs(-samples[0][0]/range-Math.exp(-.09))>.0001)throw Error('wheel increment '+id);
   if(samples[167][0]<50||samples[167][0]-samples[166][0]<.5||samples[167][1]<1)throw Error('blocked '+id);
   if(id===3&&samples[65][1]>=20)throw Error('Museu height');
   traces.push([id,samples[0][0],samples[166][0],samples[167][0],samples[167][1]]);
  }
  cam=stopPose(3);const origin=cam.eye.slice();
  for(let i=0;i<600;i++)wheel(-10);
  if(cam.eye[1]>=19)throw Error('trackpad blocked');
  for(let i=0;i<600;i++)wheel(10);
  if(Math.hypot(...sub(cam.eye,origin))>.00001)throw Error('wheel reverse');
  for(let i=0;i<90;i++)wheel(-3,1);
  if(cam.eye[1]>=19)throw Error('line mode blocked');
  return traces;
 });
}
