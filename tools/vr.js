// Visual regression harness: node vr.js <baseURL> <outDir>
// Loads the app with fixed time + local-only test data (never touches Firebase), then
// captures every page, key drawers, mobile/night variants and printed PDFs.
const {chromium}=require('playwright'); const fs=require('fs');
const [URL0,OUT]=process.argv.slice(2); fs.mkdirSync(OUT,{recursive:true});
const NOANIM='#bkBar,#stgBadge{display:none!important}*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';
async function boot(b,vp,night){
  const ctx=await b.newContext({viewport:vp,reducedMotion:'reduce'});
  const p=await ctx.newPage(); const errs=[];
  p.on('pageerror',e=>errs.push('PAGEERR '+e.message));
  p.on('console',m=>{if(m.type()==='error'&&!/net::|Failed to load|ERR_/.test(m.text()))errs.push('CONSOLE '+m.text())});
  await p.clock.install({time:new Date('2026-12-03T10:00:00+03:00')});
  await p.addInitScript(n=>{let s=7;Math.random=()=>((s=Math.imul(s,48271)%2147483647)&2147483647)/2147483647;
    try{localStorage.clear(); if(n)localStorage.setItem('dawah_theme_night','1')}catch(e){}},night);
  await p.route(u=>!u.href.startsWith(URL0),r=>r.abort());
  await p.goto(URL0+'index.html'); await p.clock.runFor(1500);
  await p.addStyleTag({content:NOANIM});
  return {p,ctx,errs};
}
async function seed(p){await p.evaluate(async()=>{window.__iu1129=1; cloud.db=null; state=await freshState();
  me={u:'modeer',name:'المدير',role:'manager',dept:null,pages:PAGES.map(p=>p[0])};
  store.set(KEY+'_fs_modeer',todayISO()); store.set(KEY+'_nr_modeer',todayISO());
  const D=deptList(); state.office=state.office||{}; const O=state.office; ['tasks','prisons','schools','memos','contacts'].forEach(k=>O[k]=O[k]||[]);
  for(let i=0;i<12;i++){const asst=i%4===1; const secs=asst?[D[0],D[1],'مكتب المساعد']:D.slice(0,3+i%5), rep={};
    (asst?secs.slice(0,2):secs.slice(0,i%4)).forEach(d=>rep[d]={done:true,txt:'تم التنفيذ حسب المطلوب'});
    O.tasks.push({id:'tt'+i,no:'م-0'+(30+i),kind:'مهام للعمل',title:'مراجعة واعتماد بيانات منصة رقم '+i,det:'وصف',secs,rep,due:i%3===0?'2026-11-2'+(i%9):'2026-12-0'+(1+i%8),start:'2026-11-20',prio:'عادية',done:i===11,remind:i%3?{}:{[secs[0]]:[{at:'2026-12-01T09:05'}]}})}
  [9,10,11].forEach(m=>{for(let i=0;i<6+m;i++)O.prisons.push({id:`l${m}-${i}`,sec:'الإرشاد الديني',type:'lesson',month:m,year:'2026',day:'',date:`2026-${String(m).padStart(2,'0')}-${String(i+1).padStart(2,'0')}`,kind:'خاطرة',title:'درس '+i});
    O.prisons.push({id:'q'+m,sec:'القرآن الكريم وعلومه',type:'quran',month:m,year:'2026',name:'حلقات',teachers:5,ben:100+m,workdays:12,halaqat:13});
    O.prisons.push({id:'w'+m,sec:PZ_W_DAWAH,type:'lesson',month:m,year:'2026',date:`2026-${String(m).padStart(2,'0')}-05`,title:'محاضرة',preacher:'أسماء طه',ben:20});});
  for(let i=0;i<30;i++){const m=9+i%3; O.schools.push({id:'s'+i,dept:D[i%3],school:'مدرسة '+(i%8),date:`2026-${String(m).padStart(2,'0')}-${String(5+i%20).padStart(2,'0')}`,count:String(50+i),week:String(1+i%4),domain:i%2?'بنات':'بنين',topic:'موضوع'})}
  window.print=()=>{}; startApp(); const bk=document.querySelector('#bkBar'); if(bk)bk.hidden=true});
  await p.clock.runFor(800);}
const shot=async(p,n)=>{await p.clock.runFor(1500); await p.waitForTimeout(400); await p.clock.runFor(200); await p.screenshot({path:`${OUT}/${n}.png`,fullPage:true})};
async function pdf(p,n){await p.clock.runFor(400); await p.evaluate(()=>dispatchEvent(new Event('beforeprint'))); await p.emulateMedia({media:'print'});
  await p.clock.runFor(300); await p.pdf({path:`${OUT}/${n}.pdf`,preferCSSPageSize:true,printBackground:true});
  await p.emulateMedia({media:'screen'}); await p.evaluate(()=>dispatchEvent(new Event('afterprint')));}
(async()=>{const b=await chromium.launch(); const all=[];
  // 1) login screen
  {const {p,ctx,errs}=await boot(b,{width:1450,height:900}); await shot(p,'00_login'); all.push(...errs); await ctx.close()}
  // 2) desktop: every page + drawers + prints
  {const {p,ctx,errs}=await boot(b,{width:1450,height:900}); await seed(p);
   const V=await p.evaluate(()=>PAGES.map(x=>x[0]));
   for(const v of V){await p.evaluate(v=>{setView(v);scrollTo(0,0)},v); await shot(p,'10_'+v)}
   await p.evaluate(()=>{setView('tasks'); openReplies('tasks','tt1')}).catch(e=>all.push('openReplies '+e.message)); await shot(p,'20_replies');
   await p.evaluate(()=>{closeDrawer(); setView('prisons')}); await p.clock.runFor(300);
   await p.click('#z_perRep'); await p.clock.runFor(300); await p.click('[data-pp="quarter"]');
   await p.evaluate(()=>{$('#prFrom').value='2026-09-01';$('#prTo').value='2026-11-30';$('#prShow').click()}); await shot(p,'21_perRepPz');
   await p.click('#prPrint'); await pdf(p,'30_perRepPz');
   await p.evaluate(()=>{closeDrawer(); setView('schools')}); await p.clock.runFor(300); await p.click('#h_perRep'); await p.clock.runFor(300);
   await p.evaluate(()=>{$('#prFrom').value='2026-10-01';$('#prTo').value='2026-11-30';$('#prShow').click()}); await shot(p,'22_perRepSch');
   await p.click('#prPrint'); await pdf(p,'31_perRepSch');
   await p.evaluate(()=>{closeDrawer(); repCardsPrint('tasks','tt1')}).catch(e=>all.push('cards '+e.message)); await pdf(p,'32_repCards');
   all.push(...errs); await ctx.close()}
  // 3) mobile + night
  {const {p,ctx,errs}=await boot(b,{width:390,height:844}); await seed(p);
   for(const v of ['dash','tasks','prisons','schools']){await p.evaluate(v=>{try{setView(v)}catch(e){};scrollTo(0,0)},v); await shot(p,'40_m_'+v)} all.push(...errs); await ctx.close()}
  {const {p,ctx,errs}=await boot(b,{width:1450,height:900},true); await seed(p);
   for(const v of ['tasks','prisons','events']){await p.evaluate(v=>{try{setView(v)}catch(e){};scrollTo(0,0)},v); await shot(p,'50_n_'+v)} all.push(...errs); await ctx.close()}
  console.log(all.length?all.join('\n'):'NO-ERRORS'); await b.close()})();
