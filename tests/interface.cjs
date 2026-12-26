// Serveur de démonstration déjà actif. Installer Playwright et Chrome pour ce contrôle.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
(async () => {
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
  const p=await b.newPage();
  const url=process.env.DEMO_URL || 'http://127.0.0.1:8765/';
  await p.goto(url);
  await p.getByRole('button',{name:'Superviseur',exact:true}).click();
  await p.waitForSelector('tbody tr');
  for(const width of [768,390,1360]){
   await p.setViewportSize({width,height:850});
   const times=[];
   for(let k=0;k<4;k++){
    const start=Date.now();
    await p.goto(url+'#tickets');
    await p.reload();
    await p.waitForSelector('tbody tr');
    await p.evaluate(()=>document.fonts.ready);
    times.push(Date.now()-start);
    assert(await p.evaluate(()=>innerWidth===document.body.scrollWidth));
   }
   console.log(width,times);
  }
  await p.getByRole('button',{name:'Filtres'}).click();
  await p.locator('.filters input').first().fill('2099-01-01');
  await p.waitForSelector('.blank');
  await p.getByText('Effacer',{exact:true}).click();
  await p.waitForSelector('tbody tr');
  await p.locator('.search input').fill('facture');
  assert(await p.locator('tbody tr').count()>0);
 } finally {await b.close()}
})();
