async page=>{
 const base='http://127.0.0.1:48921/';
 const results=[];
 await page.addInitScript(()=>{
  const list=new URL(location.href).searchParams.get('langs')?.split(',');
  if(list)Object.defineProperty(navigator,'languages',{get:()=>list});
 });
 for(const [langs,lang,width,height,credit,tour] of [
  ['ca-ES-valencia,es-ES','ca',390,844,'Fonts i crèdits','Inicia la visita'],
  ['es-MX,en','es',320,640,'Fuentes y créditos','Iniciar visita'],
  ['fr-FR,ca','ca',844,390,'Fonts i crèdits','Inicia la visita'],
  ['de','en',1280,720,'Sources and credits','Start tour']]){
  await page.setViewportSize({width,height});
  await page.goto(base+'?langs='+langs);
  await page.waitForFunction(()=>document.querySelector('#load').hidden,null,{timeout:45000});
  const state=await page.evaluate(()=>{
    const rect=sel=>document.querySelector(sel).getBoundingClientRect();
    return [document.documentElement.lang,$('tour').innerText,$('sourcesTitle').textContent,$('hint').textContent,$('alt').textContent,rect('.brand').right<=rect('#tour').left,rect('#help').right<=innerWidth,$('sources').closest('header')!==null&&rect('#sources').top===rect('#tour').top&&rect('#sources').right<=rect('#help').left,$('nav').innerText,$('park').textContent]
  });
  if(state[0]!==lang||state[1]!==tour||state[2]!==credit||state.slice(5,8).includes(false))throw Error(JSON.stringify(state));
  await page.click('#sources');
  if(!await page.locator('#sourcebox[open] a[href*="openstreetmap"]').isVisible())throw Error('missing credit');
  await page.keyboard.press('Escape');
  await page.click('#help');
  const help=await page.locator('#helpbox').innerText();
  if(lang!=='en'&&/Orbit|Map data|Flight controls|Overview|Speed|Try the guided/.test(help))throw Error(help);
  await page.click('#close');
  await page.click('#tour');
  await page.click('#sources');
  if(await page.evaluate(()=>playing))throw Error('tour did not pause');
  await page.click('#closeSources');
  results.push([state,help.split('\n')[0],await page.locator('#tour').innerText()]);
 }
 return results;
}
