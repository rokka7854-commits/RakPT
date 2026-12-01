import fitz,re,json,pathlib,shutil
BASE=pathlib.Path(__file__).resolve().parent; source=BASE/'docs/perusteet.pdf'
pdf=fitz.open(source)
lines=[]
for page in pdf[11:]:
 for block in page.get_text('dict')['blocks']:
  for line in block.get('lines',[]):
   text=''.join(span['text'] for span in line['spans']).strip()
   if text=='Tutkinnon osat' or re.fullmatch(r'\d+',text):continue
   lines.append(('\x01' if any(span['flags']&16 for span in line['spans']) else '')+text)
s='\n'.join(lines)
ms=list(re.finditer(r'(?m)^\x012\.(\d+)\.\s*\n',s))
def clean(t):return re.sub(r'\s+',' ',t.replace('\xad','-').replace('\x01','')).strip()
units=[]
for i,m in enumerate(ms[:68]):
 b=s[m.end():ms[i+1].start()]; hm=re.match(r'([\s\S]*?),\s*(\d+)\s+osp\s+\((\d+)\)',b.replace('\x01',''))
 assert hm,m[1]
 name,osp,code=clean(hm[1]),int(hm[2]),hm[3]
 req=b.split('Ammattitaitovaatimukset',1)[1].split('\n\x01Arviointi\n')[0]
 rows=[];groups=[];active=None;group='';heading=[]
 for l in req.splitlines():
  l=l.strip()
  if not l:continue
  if l.startswith('\x01'):
   if active is not None:rows.append(clean(' '.join(active)));groups.append(group);active=None
   heading.append(l[1:]);continue
  if l in ['Opiskelija','Opiskelija osaa','Opiskelija osaa:']:
   if heading:group=clean(' '.join(heading));heading=[]
   continue
  if l=='•':
   if active is not None:rows.append(clean(' '.join(active)));groups.append(group)
   if heading:group=clean(' '.join(heading));heading=[]
   active=[]
  elif active is not None:active.append(l.removeprefix('• ').strip())
 if active is not None:rows.append(clean(' '.join(active)));groups.append(group)
 demo=clean(b.split('Ammattitaidon osoittamistavat',1)[1]) if 'Ammattitaidon osoittamistavat' in b else ''
 if int(m[1])==58:
  rows=['Kuljetusalan perustason ammattipätevyys suoritettu hyväksytysti'];groups=['Suoritusmerkintä']
  demo=clean(req)+'\n\n'+clean(b.split('\n\x01Arviointi\n',1)[1])
 assert all(rows) and rows and demo,(m[1],name)
 assert len(rows)==sum(l.strip()=='•' for l in req.splitlines()) or int(m[1])==58,(name,len(rows),req.count('•'))
 units.append(dict(number=int(m[1]),name=name,osp=osp,code=code,criteria=rows,groups=groups,demonstration=demo))
(BASE/'content.json').write_text(json.dumps(units,ensure_ascii=False,indent=2))

print('Extracted',len(units),'units;',sum(len(u['criteria']) for u in units),'criteria')
print('Long criteria:',[(u['number'],len(c),c[:60]) for u in units for c in u['criteria'] if len(c)>450])
