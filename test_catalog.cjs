// Regression checks for qualification isolation, legacy drafts and PDF generation.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { jsPDF } = require('./docs/jspdf.umd.min.js');
const html = fs.readFileSync(path.join(__dirname, 'docs/index.html'), 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
scripts.forEach(s => new vm.Script(s));
const data = new Map();
data.set('rakpt-arviointi-v1', JSON.stringify({path:'kivi',info:{demoId:'legacy'},selected:['Kivituotteiden valmistus'],ratings:{'Kivituotteiden valmistus':{0:4}},notes:{'Kivituotteiden valmistus':'legacy-note'},signatures:{sigSchool:'legacy-signature'}}));
const elements = new Map();
const element = key => {
  if (!elements.has(key)) elements.set(key, {value:'',innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},addEventListener(){}});
  return elements.get(key);
};
const sandbox = {
  console, Date, Blob, setTimeout:()=>0, clearTimeout(){},
  window:{jspdf:{jsPDF},scrollTo(){}},
  document:{querySelector:element,querySelectorAll:()=>[]},
  localStorage:{getItem:key=>data.get(key)||null,setItem:(key,v)=>data.set(key,v),removeItem:key=>data.delete(key)},
  assert,
};
vm.createContext(sandbox);
vm.runInContext(scripts[0], sandbox);
vm.runInContext(`
assert.equal(state.qualification,'rakennus');
assert.equal(state.path,'kivi');
assert.equal(state.info.demoId,'legacy');
assert.equal(state.ratings['Kivituotteiden valmistus'][0],4);
assert.equal(state.signatures.sigSchool,'legacy-signature');
assert.equal(selectedParts()[0].name,'Kivituotteiden valmistus');
const legacyBefore=localStorage.getItem('rakpt-arviointi-v1');
for(const q of Object.keys(QUALIFICATIONS).filter(q=>q!=='rakennus')){
  state=blank(q);activateQualification();
  state.info.demoId=q;state.selected=['Huippuosaajana toimiminen'];
  state.ratings['Huippuosaajana toimiminen']={0:q.length};state.notes['Huippuosaajana toimiminen']=q;
  save();
}
assert.equal(localStorage.getItem('rakpt-arviointi-v1'),legacyBefore);
for(const q of Object.keys(QUALIFICATIONS).filter(q=>q!=='rakennus')){
  state=loadDraft(q);activateQualification();
  assert.equal(state.info.demoId,q);
  assert.equal(state.ratings['Huippuosaajana toimiminen'][0],q.length);
  assert.equal(state.notes['Huippuosaajana toimiminen'],q);
}
let paths=0,units=0;
for(const q of Object.keys(QUALIFICATIONS)){
 state=blank(q);activateQualification();
 for(const p of Object.keys(PARTS)){
  state.path=p;const parts=allParts();paths++;
  assert.equal(new Set(parts.map(p=>p.name)).size,parts.length);
  for(const p of parts){assert.ok(criteriaFor(p.name).length);assert.ok(demonstrationMethodFor(p.name));}
 }
 for(const u of qualification().units){assert.equal(u.criteria.length,u.groups.length);assert.ok(u.criteria.every(x=>x.trim()));units++;}
}
assert.equal(paths,25);assert.equal(units,207);
state=blank('puhtaus');activateQualification();
assert.equal(allParts().find(p=>p.name==='Ylläpitosiivouspalvelut').osp,20);
state.path='toimitila';assert.equal(allParts().find(p=>p.name==='Ylläpitosiivouspalvelut').osp,30);
state=blank('taideteollisuus');activateQualification();
state.path='taide5';assert.ok(allParts().some(p=>p.name==='CNC-työstäminen puutuoteteollisuudessa'));
state.path='taide1';assert.ok(!allParts().some(p=>p.name==='CNC-työstäminen puutuoteteollisuudessa'));
console.log('PASS: legacy draft, independent drafts, 25 paths, 207 units and path-specific credits.');
`, sandbox);
(async()=>{
 const output = process.env.RAKPT_TEST_OUTPUT || '/tmp/rakpt-pdf-tests';
 fs.mkdirSync(output,{recursive:true});
 for(const q of ['rakennus','talotekniikka','puhtaus','sahko','taideteollisuus']){
  sandbox.testQualification=q;
  const blob=vm.runInContext(`(()=>{
    state=blank(testQualification);activateQualification();
    const available=allParts();
    const longestName=[...available].sort((a,b)=>b.name.length-a.name.length)[0];
    const longestDemo=[...available].sort((a,b)=>demonstrationMethodFor(b.name).length-demonstrationMethodFor(a.name).length)[0];
    state.selected=[...new Set([available[0].name,longestName.name,longestDemo.name])];
    state.finalGrades=Object.fromEntries(state.selected.map(name=>[name,5]));
    state.reviewProcedureAcknowledged=true;
    return createReportPdf();
  })()`,sandbox);
  fs.writeFileSync(path.join(output,q+'.pdf'),Buffer.from(await blob.arrayBuffer()));
 }
 console.log('PASS: PDF generated for all five qualifications.');
})().catch(e=>{console.error(e);process.exitCode=1;});
