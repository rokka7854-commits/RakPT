"""Extend the existing assessment UI with multiple independent qualifications."""
import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent


def extend(html):
    catalog = json.loads((BASE / 'catalog.json').read_text())
    data = json.dumps(catalog, ensure_ascii=False).replace('</', '<\\/')
    html = re.sub(r'  const PARTS=[\s\S]*?  const GENERAL=\[\];', lambda _: '  const QUALIFICATIONS=' + data + ';\n  let PARTS, CRITERIA, UNITS;\n  const GENERAL=[];', html, count=1)
    html = html.replace('Rakennusalan perustutkinto · Kirjaa näytön tiedot ja valitse osaamisala.', 'Valitse tutkinto ja osaamisala tai tutkintonimike. Kirjaa sitten näytön tiedot.')
    html = html.replace('<div class="panel"><h2>Näytön tiedot</h2>', '''<section class="qualification-picker" aria-labelledby="qualificationHeading"><h2 id="qualificationHeading">Valitse tutkinto</h2><div class="qualification-options" id="qualificationOptions"></div><p class="hint">Jokaisen tutkinnon keskeneräinen arviointi säilyy erikseen tällä laitteella.</p></section><div class="panel"><h2>Näytön tiedot</h2>''', 1)
    html = re.sub(r'<div class="paths">[\s\S]*?</div></div><div class="actions">', '<div class="paths" id="pathOptions"></div></div><div class="actions">', html, count=1)
    # The existing path heading is a div/label, depending on the LogPT template version.
    html = html.replace('>Valitse osaamisala<', '><span id="pathLabel">Valitse osaamisala</span><')
    html = html.replace('<b>Rakennusalan perustutkinto</b>', '<b class="qualification-name"></b>')
    html = html.replace('<b>Arviointi</b> / Rakennusalan perustutkinto', '<b>Arviointi</b> / <span class="qualification-name"></span>')
    html = html.replace('<h1>Näytön arvioinnin yhteenveto</h1>', '<h1>Näytön arvioinnin yhteenveto</h1><p id="reportQualification" class="qualification-context"></p>')
    html = re.sub(r'<footer class="source-note">[\s\S]*?</footer>', '<footer class="source-note" id="sourceNote"></footer>', html, count=1)
    html = html.replace('</style>', '''
.qualification-picker{margin:24px 0}.qualification-picker h2{font-size:20px}.qualification-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.qualification-option{padding:16px;text-align:left;background:white;border:1px solid #b9cbdc;border-radius:12px;color:var(--ink);font:inherit;line-height:1.4;cursor:pointer;min-width:0}.qualification-option b,.qualification-option span{display:block}.qualification-option span{color:var(--muted);font-size:13px;margin-top:5px}.qualification-option.selected{background:#e8f2fb;border:2px solid var(--blue);padding:15px}.qualification-context{font-weight:600;line-height:1.5}.qualification-name{overflow-wrap:anywhere}.source-note{line-height:1.6}.paths{grid-template-columns:repeat(2,minmax(0,1fr))}.path{min-width:0}.group-help{line-height:1.5}@media(max-width:600px){.qualification-options,.paths{grid-template-columns:1fr}.qualification-option{padding:13px}.qualification-option.selected{padding:12px}.crumb{line-height:1.5}}
</style>''', 1)
    start = html.index('  const blank=')
    end = html.index('  const $=', start)
    html = html[:start] + '''  const storageKey=q=>q==='rakennus'?'rakpt-arviointi-v1':'rakpt-arviointi-v1-'+q;
  const blank=(q='rakennus')=>({qualification:q,path:Object.keys(QUALIFICATIONS[q].paths)[0],info:{demoId:'',place:'',schoolName:'',workName:'',date:new Date().toLocaleDateString('sv-SE')},selected:[],active:0,ratings:{},completions:{},notes:{},finalGrades:{},signatures:{}});
  function loadDraft(q){try{const draft=Object.assign(blank(q),JSON.parse(localStorage.getItem(storageKey(q))||'{}'));draft.qualification=q;draft.info=Object.assign(blank(q).info,draft.info||{});for(const field of ['ratings','completions','notes','finalGrades','signatures'])draft[field]=draft[field]||{};draft.selected=Array.isArray(draft.selected)?draft.selected:[];if(!QUALIFICATIONS[q].paths[draft.path])draft.path=Object.keys(QUALIFICATIONS[q].paths)[0];return draft}catch{return blank(q)}}
  let initialQualification='rakennus';try{const q=localStorage.getItem('rakpt-active-qualification');if(QUALIFICATIONS[q])initialQualification=q}catch{}
  let state=loadDraft(initialQualification);
  const qualification=()=>QUALIFICATIONS[state.qualification];
  function activateQualification(){PARTS=qualification().paths;UNITS=Object.fromEntries(qualification().units.map(u=>[u.name,u]));CRITERIA=Object.fromEntries(qualification().units.map(u=>[u.name,u.criteria]));}
  activateQualification();
''' + html[end:]
    html = html.replace("localStorage.setItem('rakpt-arviointi-v1',JSON.stringify(state));", "localStorage.setItem(storageKey(state.qualification),JSON.stringify(state));localStorage.setItem('rakpt-active-qualification',state.qualification);")
    old_load = "function loadInputs(){for(const k in state.info){const e=$('#'+k);if(e)e.value=state.info[k]||''}$$('.path').forEach(b=>b.classList.toggle('selected',b.dataset.path===state.path))}"
    new_load = '''function loadInputs(){
    activateQualification();
    for(const k in state.info){const e=$('#'+k);if(e)e.value=state.info[k]||''}
    $('#qualificationOptions').innerHTML=Object.entries(QUALIFICATIONS).map(([id,q])=>`<button type="button" class="qualification-option ${id===state.qualification?'selected':''}" data-qualification="${id}" aria-pressed="${id===state.qualification}"><b>${escapeHtml(q.name)}</b><span>${Object.keys(q.paths).length} ${q.pathLabel?'tutkintonimikettä':'osaamisalaa'} · ${q.units.length} ammatillista tutkinnon osaa</span></button>`).join('');
    $('#pathLabel').textContent=qualification().pathLabel?'Valitse tutkintonimike':'Valitse osaamisala';
    $('#pathOptions').innerHTML=Object.entries(PARTS).map(([id,p])=>`<button class="path ${id===state.path?'selected':''}" type="button" data-path="${id}" aria-pressed="${id===state.path}"><span class="radio"></span><b>${escapeHtml(p.name)}</b><span>${escapeHtml(p.title)}</span></button>`).join('');
    $$('.qualification-name').forEach(e=>e.textContent=qualification().name);
    $('#sourceNote').innerHTML=escapeHtml(qualification().name)+'<br>Perusteet: '+escapeHtml(qualification().order)+' · Voimaan '+escapeHtml(qualification().effective)+' · <a href="'+qualification().source+'" target="_blank" rel="noopener">Avaa tutkinnon perusteet (PDF)</a><br>Sovellus sisältää tutkinnon ammatilliset osat. Yhteiset ja paikalliset tutkinnon osat eivät sisälly valikoimaan.';
  }'''
    assert old_load in html
    html = html.replace(old_load, new_load)
    start = html.index('  function renderSelection(){')
    end = html.index('  function renderModuleList()', start)
    html = html[:start] + '''  function renderSelection(){
    captureInputs();const p=PARTS[state.path];$('#selectedPath').textContent=p.name;$('#selectionInfo').textContent=qualification().name+(state.info.demoId?' · '+state.info.demoId:'');
    const group=g=>`<section class="group ${g.closed?'closed':''}"><button class="group-title" type="button" aria-expanded="${!g.closed}"><b>${escapeHtml(g.title)}</b><span>Avaa / sulje</span></button><div class="group-body">${g.help?'<p class="group-help">'+escapeHtml(g.help)+'</p>':''}${g.items.map(([name,osp])=>`<label class="choice"><input class="part-check" type="checkbox" value="${escapeHtml(name)}" ${state.selected.includes(name)?'checked':''}><span><b>${escapeHtml(name)}</b><span>${osp} osp · ${UNITS[name].code}</span></span></label>`).join('')}</div></section>`;
    $('#partGroups').innerHTML='<label for="partSearch">Hae tutkinnon osaa</label><input class="search-parts" id="partSearch" type="search" placeholder="Kirjoita nimi tai tutkinnon osan koodi">'+p.groups.map(group).join('');
    $$('.group-title').forEach(b=>b.onclick=()=>{const g=b.closest('.group');g.classList.toggle('closed');b.setAttribute('aria-expanded',!g.classList.contains('closed'))});
    $$('.part-check').forEach(i=>i.onchange=()=>{state.selected=$$('.part-check:checked').map(x=>x.value);$('#selectedCount').textContent=state.selected.length;save()});$('#selectedCount').textContent=state.selected.length;
    $('#partSearch').oninput=e=>{const q=e.target.value.toLocaleLowerCase('fi').trim();$$('.choice').forEach(c=>c.hidden=!c.textContent.toLocaleLowerCase('fi').includes(q));$$('.group').forEach(g=>{g.hidden=![...g.querySelectorAll('.choice')].some(c=>!c.hidden);if(q){g.classList.remove('closed');g.querySelector('.group-title').setAttribute('aria-expanded','true')}})};
  }
''' + html[end:]
    old_handler = "$$('.path').forEach(b=>b.onclick=()=>{if(state.path===b.dataset.path)return;state.path=b.dataset.path;state.selected=[];state.active=0;save();loadInputs()});"
    assert old_handler in html
    html = html.replace(old_handler, '''$('#pathOptions').onclick=e=>{const b=e.target.closest('[data-path]');if(!b||state.path===b.dataset.path)return;state.path=b.dataset.path;state.selected=[];state.active=0;save();loadInputs()};
  $('#qualificationOptions').onclick=e=>{const b=e.target.closest('[data-qualification]');if(!b||state.qualification===b.dataset.qualification)return;captureInputs();state=loadDraft(b.dataset.qualification);activateQualification();loadInputs();save();toast('Tutkinto vaihdettu. Aiemman tutkinnon tiedot säilyvät.');};''')
    html = html.replace("localStorage.removeItem('rakpt-arviointi-v1');state=blank();", "localStorage.removeItem(storageKey(state.qualification));state=blank(state.qualification);")
    html = html.replace('Päätetäänkö näyttö ja poistetaanko kaikki tällä laitteella tallennetut tiedot?', 'Päätetäänkö tämän tutkinnon näyttö ja poistetaanko sen tiedot tältä laitteelta? Muiden tutkintojen tiedot säilyvät.')
    html = html.replace("function renderReport(){const parts=", "function renderReport(){$('#reportQualification').textContent=qualification().name+' · '+PARTS[state.path].name;const parts=")
    html = html.replace("text('Rakennusalan perustutkinto',10)", "text(qualification().name,10)")
    html = html.replace("['Osaamisala',PARTS[state.path].name]", "[qualification().pathLabel||'Osaamisala',PARTS[state.path].name]")
    html = html.replace("['Tutkinnon perusteet','OPH-7233-2025, voimaan 1.8.2026']", "['Tutkinnon perusteet',qualification().order+', voimaan '+qualification().effective]")
    # Wrap long new unit names instead of drawing over the credits and final grade.
    a = html.index('    selectedParts().forEach(p=>{ensure(11);')
    b = html.index('\n', a)
    html = html[:a] + """    selectedParts().forEach(p=>{doc.setFont('helvetica','bold');doc.setFontSize(10);const nameLines=doc.splitTextToSize(p.name,132),rowHeight=Math.max(9,nameLines.length*4.8+3);ensure(rowHeight);doc.text(nameLines,margin,y);doc.setFont('helvetica','normal');doc.setFontSize(10);doc.text(`${p.osp} osp`,174,y,{align:'right'});doc.setFont('helvetica','bold');doc.setFontSize(16);doc.text(String(state.finalGrades[p.id]),194,y+1,{align:'right'});doc.setFont('helvetica','normal');y+=rowHeight});""" + html[b:]
    # Long descriptions (including the existing transport qualification) must flow across pages.
    old = "const text=(value,size=10,indent=0,leading=4.7)=>{doc.setFontSize(size);const lines=doc.splitTextToSize(String(value),contentWidth-indent);ensure(lines.length*leading+2);doc.text(lines,margin+indent,y);y+=lines.length*leading+2};"
    new = "const text=(value,size=10,indent=0,leading=4.7)=>{doc.setFontSize(size);const lines=doc.splitTextToSize(String(value).normalize('NFC'),contentWidth-indent);for(const line of lines){ensure(leading+2);doc.setFontSize(size);doc.text(line,margin+indent,y);y+=leading}y+=2};"
    assert old in html
    html = html.replace(old, new)
    html = html.replace('text(value,10,36,4.7)', 'text(value,10,45,4.7)')
    return html
