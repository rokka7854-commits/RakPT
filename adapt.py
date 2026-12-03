import pathlib,json,re
from PIL import Image,ImageDraw,ImageFont
base=pathlib.Path(__file__).resolve().parent;units=json.loads((base/'content.json').read_text());by={u['number']:u for u in units}
html=(base/'reference/LogPT.html').read_text()
paths=[('talo','Talonrakennuksen osaamisala','Talonrakentaja',[2,3]),('kivi','Kivialan osaamisala','Kivirakentaja',[4,5,6]),('maa','Maarakennuksen osaamisala','Maarakentaja',[7]),('kone','Maarakennuskoneenkuljetuksen osaamisala','Maarakennuskoneenkuljettaja',[8])]
pair=lambda u:[u['name'],u['osp']]
parts={k:dict(name=n,required=[pair(by[1])]+([pair(by[i]) for i in ids] if k!='kivi' else []),optional=[pair(u) for u in units if u['number']!=1 and (k=='kivi' or u['number'] not in ids)],special=[pair(by[i]) for i in ids],title=t) for k,n,t,ids in paths}
js=lambda x:json.dumps(x,ensure_ascii=False)
html=re.sub(r'  const PARTS=[\s\S]*?  const GENERAL=\[\];',lambda _: '  const PARTS='+js(parts)+';\n  const CRITERIA='+js({u['name']:u['criteria'] for u in units})+';\n  const UNITS='+js({u['name']:u for u in units})+';\n  const GENERAL=[];',html,count=1)
html=re.sub(r'  const COMPLETION_CRITERIA=[\s\S]*?  const COMPLETION_LABELS=', '  const COMPLETION_CRITERIA=new Set(["Kuljetusalan perustason ammattipätevyys suoritettu hyväksytysti"]);\n  const PART_COMPLETION_CRITERIA=new Set();\n  const COMPLETION_LABELS=',html,count=1)
html=re.sub(r'  const DEMONSTRATION_TAIL=[\s\S]*?  const ASSESSMENT_SCALE=', '  const demonstrationMethodFor=name=>UNITS[name]?.demonstration||"";\n  const ASSESSMENT_SCALE=',html,count=1)
# Drop obsolete duplicate function and text cleanup that would damage source requirements.
a=html.index('  function renderEvaluation(){');b=html.index('  function renderEvaluation(){',a+1);html=html[:a]+html[b:]
html=re.sub(r'    const cleanCriterionText=[\s\S]*?    const renderReportBase=', '    const renderReportBase=',html,count=1)
html=html.replace('LogPT','RakPT').replace('Logistiikan perustutkinto','Rakennusalan perustutkinto').replace("path:'service'","path:'talo'").replace('nayttoarviointi-demo','rakpt-arviointi-v1').replace('<span class="mark">L</span>','<span class="mark">R</span>')
html=html.replace('Kirjaa näytön perustiedot ja valitse suoritettava tehtävä.','Rakennusalan perustutkinto · Kirjaa näytön tiedot ja valitse osaamisala.').replace('Valitse tehtävä','Valitse osaamisala')
html=re.sub(r'<div class="paths">[\s\S]*?</div></div><div class="actions">',lambda _:'<div class="paths">'+''.join(f'<button class="path {"selected" if k=="talo" else ""}" type="button" data-path="{k}"><span class="radio"></span><b>{n}</b><span>{t}</span></button>' for k,n,t,ids in paths)+'</div></div><div class="actions">',html,count=1)
html=html.replace('Palvelulogistiikkatyöntekijä','Talonrakennuksen osaamisala')
# Exact source information is available to assessors.
html=html.replace('</main><div class="toast"','<footer class="source-note">Perusteet: OPH-7233-2025 · Voimaan 1.8.2026 · <a href="perusteet.pdf" target="_blank" rel="noopener">Avaa tutkinnon perusteet (PDF)</a></footer></main><div class="toast"')
style='''
.paths .path:last-child{grid-column:auto}.path b{font-size:16px;overflow-wrap:anywhere}.path span{font-size:14px}.field label,.step,.module,.quick,.grading label,.completion label,.hint,.count,.group-title span,.selection-summary span{font-size:14px}.source-note{max-width:860px;margin:30px auto 0;color:var(--muted);font-size:14px}.source-note a{color:var(--blue)}.search-parts{display:block;width:100%;padding:12px;border:1px solid #b9cbdc;border-radius:10px;margin:16px 0}.group-help{padding:0 16px;color:var(--muted);font-size:14px}.criterion-group{margin:6px 0;color:var(--muted);font-size:14px}.demonstration-method p,.report-demonstration p{white-space:pre-line}.save.failed{color:#a42d2d}.save.failed i{background:#a42d2d}.grade-table{table-layout:fixed}.grade-table td{overflow-wrap:anywhere}.grade-table th:first-child{width:50%}.grade-table th:nth-child(2){width:18%}.grade-table th:nth-child(3){width:32%}button:focus-visible,a:focus-visible{outline:3px solid #368bd0;outline-offset:3px}@media(max-width:650px){.grade-table th,.grade-table td{padding:9px 5px}.grade-table th:first-child{width:42%}.grade-table th:nth-child(2){width:18%}.grade-table th:nth-child(3){width:40%}.screen-average{display:block;font-size:12px}.path b{font-size:16px}}
'''
html=html.replace('</style>',style+'</style>')
start=html.index('  function renderSelection(){');end=html.index('  function renderModuleList()',start)
selection='''  function renderSelection(){
 captureInputs();const p=PARTS[state.path];$('#selectedPath').textContent=p.name;$('#selectionInfo').textContent='Rakennusalan perustutkinto'+(state.info.demoId?' · '+state.info.demoId:'');
 const common=[[UNITS['Rakennustyömaalla toimiminen'].name,25]],own=p.special,others=Object.values(UNITS).filter(u=>u.number>=2&&u.number<=8&&!own.some(x=>x[0]===u.name)).map(u=>[u.name,u.osp]),optional=Object.values(UNITS).filter(u=>u.number>=9).map(u=>[u.name,u.osp]);
 const group=(title,list,help='',closed=false)=>`<section class="group ${closed?'closed':''}"><button class="group-title" type="button" aria-expanded="${!closed}"><b>${title}</b><span>Avaa / sulje</span></button><div class="group-body">${help?'<p class="group-help">'+help+'</p>':''}${list.map(([name,osp])=>`<label class="choice"><input class="part-check" type="checkbox" value="${escapeHtml(name)}" ${state.selected.includes(name)?'checked':''}><span><b>${escapeHtml(name)}</b><span>${osp} osp · ${UNITS[name].code}</span></span></label>`).join('')}</div></section>`;
 $('#partGroups').innerHTML='<label for="partSearch">Hae tutkinnon osaa</label><input class="search-parts" id="partSearch" type="search" placeholder="Kirjoita nimi tai tutkinnon osan koodi">'+group('Kaikille pakollinen tutkinnon osa',common)+group(state.path==='kivi'?'Osaamisalan valinnaiset tutkinnon osat · 30 osp':'Osaamisalan pakolliset tutkinnon osat',own,state.path==='kivi'?'Kivialan osaamisalaan valitaan 30 osp näistä vaihtoehdoista. Valitse tähän näyttöön kuuluva tutkinnon osa.':'')+group('Valinnaiset tutkinnon osat · 75–90 osp',optional,'Valitse tässä näytössä arvioitavat tutkinnon osat.',true)+group('Muiden osaamisalojen tutkinnon osat',others,'Tutkintoon voi sisältyä 15–60 osp muiden osaamisalojen tutkinnon osia.',true);
 $$('.group-title').forEach(b=>b.onclick=()=>{const g=b.closest('.group');g.classList.toggle('closed');b.setAttribute('aria-expanded',!g.classList.contains('closed'))});
 $$('.part-check').forEach(i=>i.onchange=()=>{state.selected=$$('.part-check:checked').map(x=>x.value);$('#selectedCount').textContent=state.selected.length;save()});$('#selectedCount').textContent=state.selected.length;
 $('#partSearch').oninput=e=>{const q=e.target.value.toLocaleLowerCase('fi').trim();$$('.choice').forEach(c=>c.hidden=!c.textContent.toLocaleLowerCase('fi').includes(q));$$('.group').forEach(g=>{g.hidden=![...g.querySelectorAll('.choice')].some(c=>!c.hidden);if(q){g.classList.remove('closed');g.querySelector('.group-title').setAttribute('aria-expanded','true')}})};
 }
'''
html=html[:start]+selection+html[end:]
html=html.replace('.choice{display:flex;','.choice[hidden]{display:none}.choice{display:flex;')
# Show source subheadings beside criteria without modifying their wording.
html=html.replace("return '<article class=\"criterion\"", "return (UNITS[p.name].groups[index]&&UNITS[p.name].groups[index]!==UNITS[p.name].groups[index-1]?'<h3 class=\"criterion-group\">'+escapeHtml(UNITS[p.name].groups[index])+'</h3>':'')+'<article class=\"criterion\"")
html=html.replace("save=()=>{localStorage.setItem('rakpt-arviointi-v1',JSON.stringify(state));$('#saveText').textContent='Tallennettu tälle laitteelle'}", "save=()=>{try{localStorage.setItem('rakpt-arviointi-v1',JSON.stringify(state));$('#saveText').textContent='Tallennettu tälle laitteelle';$('.save').classList.remove('failed')}catch(e){$('#saveText').textContent='Tallennus epäonnistui';$('.save').classList.add('failed');toast('Laitteen tallennustila ei ole käytettävissä. Tallenna PDF ennen sulkemista.')}}")
# Allow deselecting an accidentally entered rating.
html=html.replace('state.ratings[p.id][button.dataset.criterion]=+button.dataset.rating;',"if(state.ratings[p.id][button.dataset.criterion]===+button.dataset.rating)delete state.ratings[p.id][button.dataset.criterion];else state.ratings[p.id][button.dataset.criterion]=+button.dataset.rating;")
# Preserve selected parts when clicking the current path.
html=html.replace("state.path=b.dataset.path;state.selected=[];state.active=0;", "if(state.path===b.dataset.path)return;state.path=b.dataset.path;state.selected=[];state.active=0;")
# Paginate long source paragraphs and notes line by line.
html=html.replace('ensure(lines.length*leading+2);doc.text(lines,margin+indent,y);y+=lines.length*leading+2;', 'lines.forEach(line=>{ensure(leading+2);doc.text(line,margin+indent,y);y+=leading});y+=2;')
html=html.replace("heading('Näytön arviointi',20);", "heading('Näytön arviointi',20);")
html=html.replace("['Osaamisala',PARTS[state.path].name]", "['Osaamisala',PARTS[state.path].name],['Tutkinnon perusteet','OPH-7233-2025, voimaan 1.8.2026']")
# Special assessment rule is explicit in the attached PDF.
html=html.replace('${[1,2,3,4,5].map(n=>`<option', "${(p.name==='Kuljetusalan perustason ammattipätevyys'?[5]:[1,2,3,4,5]).map(n=>`<option")
html=html.replace("const missingFinalGrades=()=>selectedParts().filter(part=>!state.finalGrades[part.id]);", "const missingFinalGrades=()=>selectedParts().filter(part=>!state.finalGrades[part.id]);")
# Remove navigation glyphs while preserving labels.
for symbol in ['→','←','↗','↓']:html=html.replace(symbol,'')
html=html.replace("new Date().toISOString().slice(0,10)","new Date().toLocaleDateString('sv-SE')")
html=html.replace("if(!state.reviewProcedureAcknowledged){const acknowledgement=", "if(state.selected.includes('Kuljetusalan perustason ammattipätevyys')&&state.completions['Kuljetusalan perustason ammattipätevyys']?.[0]!=='completed'){toast('Vahvista ammattipätevyyden hyväksytty suoritus arvioinnissa.');return false}if(!state.reviewProcedureAcknowledged){const acknowledgement=")
html=html.replace("<p class=\"lead\">Vahvista tutkinnon osien arvosanat ja piirrä allekirjoitukset ennen raportin tallentamista.</p>","<p class=\"lead\">Vahvista tutkinnon osien arvosanat ja piirrä allekirjoitukset ennen raportin tallentamista. Keskiarvo tukee tarkastelua; arvioijat päättävät lopullisen arvosanan kokonaisuutena.</p>")
html=html.replace("<h2>Ammattitaidon osoittamistavat</h2><p>'+escapeHtml(demonstrationMethodFor(p.name))", "<h2>'+(p.name==='Kuljetusalan perustason ammattipätevyys'?'Suorituksen edellytykset ja arviointi':'Ammattitaidon osoittamistavat')+'</h2><p>'+escapeHtml(demonstrationMethodFor(p.name))")
from extend_catalog import extend
html=extend(html)
(base/'docs/index.html').write_text(html)
icons=base/'docs/icons';icons.mkdir(exist_ok=True)
for size in [192,512]:
 im=Image.new('RGB',(size,size),'#0b3b5f');d=ImageDraw.Draw(im);w=size//9
 d.line([(size*.19,size*.47),(size*.5,size*.20),(size*.81,size*.47)],fill='white',width=w)
 d.rectangle((size*.28,size*.47,size*.72,size*.80),fill='white');d.rectangle((size*.45,size*.60,size*.58,size*.80),fill='#0b3b5f')
 im.save(icons/f'nayttoarviointi-{size}.png')
manifest=dict(name='RakPT – Näytön arviointi',short_name='RakPT',lang='fi',start_url='./',scope='./',display='standalone',background_color='#f5f8fb',theme_color='#0b3b5f',icons=[dict(src=f'icons/nayttoarviointi-{n}.png',sizes=f'{n}x{n}',type='image/png',purpose='any') for n in [192,512]])
(base/'docs/manifest.webmanifest').write_text(js(manifest))
(base/'docs/service-worker.js').write_text('''const CACHE='rakpt-v2';const FILES=['./','./index.html','./jspdf.umd.min.js','./manifest.webmanifest','./icons/nayttoarviointi-192.png','./icons/nayttoarviointi-512.png','./perusteet.pdf','./perusteet/talotekniikka.pdf','./perusteet/puhtaus.pdf','./perusteet/sahko.pdf','./perusteet/taideteollisuus.pdf'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('rakpt-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(fetch(e.request).then(r=>{if(r.ok){const copy=r.clone();caches.open(CACHE).then(c=>c.put(e.request,copy))}return r}).catch(()=>caches.match(e.request).then(r=>r||(e.request.mode==='navigate'?caches.match('./index.html'):Response.error()))))});
''')
print('Built RakPT',len(html),'characters')
