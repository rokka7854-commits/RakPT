"""Extract vocational units and qualification-specific paths from the supplied PDFs."""
import json
import pathlib
import re

import fitz

BASE = pathlib.Path(__file__).resolve().parent


def clean(value):
    return re.sub(r'\s+', ' ', value.replace('\xad', '-').replace('\x01', '')).strip(' •')


def extract(slug, name, order):
    source = f'perusteet/{slug}.pdf'
    pdf = fitz.open(BASE / 'docs' / source)
    toc = pdf.get_toc()
    start = next(x[2] - 1 for x in toc if x[1] == 'Tutkinnon osat')
    formation_start = next(x[2] - 1 for x in toc if x[1] == 'Tutkinnon muodostuminen')
    formation = '\n'.join(p.get_text() for p in list(pdf)[formation_start:start])
    formation = formation.replace('\xad', '-')
    lines = []
    for page in list(pdf)[start:]:
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                text = ''.join(span['text'] for span in line['spans']).strip()
                if text == 'Tutkinnon osat' or re.fullmatch(r'\d+', text):
                    continue
                lines.append(('\x01' if any(s['flags'] & 16 for s in line['spans']) else '') + text)
    text = '\n'.join(lines)
    matches = list(re.finditer(r'(?m)^\x012\.(\d+)\.\s*\n', text))
    units = []
    for i, match in enumerate(matches):
        block = text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        header = re.match(r'([\s\S]*?),\s*(\d+)\s+osp\s+\((\d+)\)', block.replace('\x01', ''))
        assert header, (slug, match[1])
        if 'Ammattitaitovaatimukset' not in block.split('\n\x01Arviointi\n')[0]:
            continue  # Common units (YTO) use learning objectives, not vocational demonstrations.
        req = block.split('Ammattitaitovaatimukset', 1)[1].split('\n\x01Arviointi\n')[0]
        rows, groups, heading = [], [], []
        active, group = None, ''
        for line in req.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith('\x01'):
                if active is not None:
                    rows.append(clean(' '.join(active)))
                    groups.append(group)
                    active = None
                heading.append(line[1:])
                continue
            if line in ['Opiskelija', 'Opiskelija osaa', 'Opiskelija osaa:']:
                if heading:
                    group, heading = clean(' '.join(heading)), []
                continue
            if line == '•' or line.startswith('• '):
                if active is not None:
                    rows.append(clean(' '.join(active)))
                    groups.append(group)
                if heading:
                    group, heading = clean(' '.join(heading)), []
                active = [line[1:].strip()] if len(line) > 1 else []
            elif active is not None:
                active.append(line)
        if active is not None:
            rows.append(clean(' '.join(active)))
            groups.append(group)
        assert 'Ammattitaidon osoittamistavat' in block, (slug, header[1])
        demo = clean(block.split('Ammattitaidon osoittamistavat', 1)[1])
        assert rows and all(rows) and demo, (slug, header[1])
        bullets = sum(line.strip().startswith('•') for line in req.splitlines())
        assert len(rows) == bullets, (slug, header[1], len(rows), bullets)
        units.append(dict(number=int(match[1]), name=clean(header[1]), osp=int(header[2]), code=header[3], criteria=rows, groups=groups, demonstration=demo))
    toc_vocational = [x for x in toc if x[0] == 2 and re.search(r'osp \(\d+\)$', x[1]) and not any(y in x[1] for y in ['Viestintä- ja vuorovaikutusosaaminen', 'Matemaattis-luonnontieteellinen osaaminen', 'Yhteiskunta- ja työelämäosaaminen'])]
    assert len(units) == len(toc_vocational), (slug, len(units), len(toc_vocational))
    return dict(name=name, order=order, effective='1.8.2026', source=source, units=units, paths={}), formation


def group(title, numbers, help='', closed=False, osp_overrides=None):
    return dict(title=title, numbers=list(numbers), help=help, closed=closed, ospOverrides=osp_overrides or {})


def add_paths(q, specs, common, own_title, optional_title, optional_numbers, others_help=''):
    all_own = set(n for _, _, _, ids in specs for n in ids)
    for key, name, title, own in specs:
        groups = []
        if common:
            groups.append(group('Kaikille pakollinen tutkinnon osa', common))
        groups.append(group(own_title, own))
        groups.append(group(optional_title, optional_numbers, closed=True))
        others = sorted(all_own - set(own))
        if others:
            overrides = {str(n): 20 for n in others} if q['name'].startswith('Puhtaus-') else {}
            groups.append(group('Muiden osaamisalojen tutkinnon osat', others, others_help, True, overrides))
        q['paths'][key] = dict(name=name, title=title, groups=groups)


def build():
    catalog = {}
    construction = dict(name='Rakennusalan perustutkinto', order='OPH-7233-2025', effective='1.8.2026', source='perusteet.pdf', units=json.loads((BASE / 'content.json').read_text()), paths={})
    add_paths(construction, [('talo', 'Talonrakennuksen osaamisala', 'Talonrakentaja', [2, 3]), ('kivi', 'Kivialan osaamisala', 'Kivirakentaja', [4, 5, 6]), ('maa', 'Maarakennuksen osaamisala', 'Maarakentaja', [7]), ('kone', 'Maarakennuskoneenkuljetuksen osaamisala', 'Maarakennuskoneenkuljettaja', [8])], [1], 'Osaamisalan pakolliset tutkinnon osat', 'Valinnaiset tutkinnon osat · 75–90 osp', range(9, 69), 'Tutkintoon voi sisältyä 15–60 osp muiden osaamisalojen tutkinnon osia.')
    construction['paths']['kivi']['groups'][1].update(title='Osaamisalan valinnaiset tutkinnon osat · 30 osp', help='Kivialan osaamisalaan valitaan 30 osp näistä vaihtoehdoista. Valitse tähän näyttöön kuuluva tutkinnon osa.')
    catalog['rakennus'] = construction
    q, formation = extract('talotekniikka', 'Talotekniikan perustutkinto', 'OPH-7237-2025')
    specs = [('putki', 'Putkiasennuksen osaamisala', 'Putkiasentaja', [1, 2, 3]), ('iv', 'Ilmanvaihtoasennuksen osaamisala', 'Ilmanvaihtoasentaja', [19, 4, 5]), ('eristys', 'Teknisen eristyksen osaamisala', 'Tekninen eristäjä', [6, 7, 8]), ('pelti', 'Rakennuspeltityön osaamisala', 'Rakennuspeltiseppä', [9, 10, 11, 12]), ('kylma', 'Kylmäasennuksen osaamisala', 'Kylmäasentaja', [36, 35, 13])]
    required = {n for _, _, _, ids in specs for n in ids}
    add_paths(q, specs, [], 'Osaamisalan pakolliset tutkinnon osat', 'Valinnaiset tutkinnon osat · 45–60 osp', [u['number'] for u in q['units'] if u['number'] not in required], 'Tutkintoon voi valita 15–60 osp tämän tutkinnon muiden osaamisalojen pakollisia osia.')
    catalog['talotekniikka'] = q
    q, formation = extract('puhtaus', 'Puhtaus- ja kiinteistöpalvelualan perustutkinto', 'OPH-6473-2025')
    add_paths(q, [('kiinteisto', 'Kiinteistönhoidon osaamisala', 'Kiinteistönhoitaja', [2, 3]), ('koti', 'Kotityöpalvelujen osaamisala', 'Kodinhuoltaja', [4, 5]), ('toimitila', 'Toimitilahuollon osaamisala', 'Toimitilahuoltaja', [6, 7])], [1], 'Osaamisalan pakolliset tutkinnon osat · 60 osp', 'Valinnaiset tutkinnon osat · 70 osp', range(8, 34), 'Toisen osaamisalan pakollisena osana laajuus on enintään 20 osp. Tässä ryhmässä osa merkitään 20 osp:n laajuisena.')
    catalog['puhtaus'] = q
    q, formation = extract('sahko', 'Sähkö- ja automaatioalan perustutkinto', 'OPH-6215-2025')
    q['pathLabel'] = 'Tutkintonimike'
    q['paths'] = {
        'sahkoasentaja': dict(name='Sähköasentaja', title='Tutkintonimike', groups=[group('Kaikille pakollinen tutkinnon osa · 30 osp', [1]), group('Tutkintonimikkeen pakollinen tutkinnon osa · 45 osp', [2]), group('Valinnaiset tutkinnon osat · 70 osp', range(3, 20), closed=True)]),
        'automaatioasentaja': dict(name='Automaatioasentaja', title='Tutkintonimike', groups=[group('Kaikille pakollinen tutkinnon osa · 30 osp', [1]), group('Tutkintonimikkeen vaihtoehtoiset tutkinnon osat · 45 osp', [3, 4, 5], 'Valitse 45 osp näistä vaihtoehdoista.'), group('Valinnaiset tutkinnon osat · 70 osp', [2] + list(range(6, 20)), 'Myös edellisen ryhmän muita osia voi sisällyttää valinnaisiin tutkinnon osiin.', True)])
    }
    catalog['sahko'] = q
    q, formation = extract('taideteollisuus', 'Taideteollisuusalan perustutkinto', 'OPH-5187-2025')
    sections = list(re.finditer(r'(?m)^([^\n]+osaamisala) \| 135 osp\s*$', formation))
    assert len(sections) == 11
    for i, section in enumerate(sections):
        block = formation[section.end():sections[i + 1].start() if i + 1 < len(sections) else formation.index('YHTEISET TUTKINNON OSAT')]
        headers = list(re.finditer(r'(?m)^(Pakolliset|Valinnaiset) tutkinnon osat \| (\d+) osp\s*$', block))
        groups = [group('Kaikille pakollinen tutkinnon osa · 10 osp', [1])]
        seen = {1}
        for j, header in enumerate(headers):
            body = clean(block[header.end():headers[j + 1].start() if j + 1 < len(headers) else len(block)])
            found = []
            for u in q['units']:
                pos = body.find(f"{u['name']}, {u['osp']} osp")
                if pos >= 0 and u['number'] not in seen:
                    found.append((pos, u['number']))
            numbers = [n for _, n in sorted(found)]
            seen.update(numbers)
            title = ('Osaamisalan pakolliset tutkinnon osat' if header[1] == 'Pakolliset' else 'Valinnaiset tutkinnon osat') + f' · {header[2]} osp'
            help_text = 'Valitse tähän näyttöön kuuluvat tutkinnon osat.'
            if len(headers) > 1 and j < len(headers) - 1 and header[1] == 'Valinnaiset':
                title = f'Osaamisalan vaihtoehtoiset tutkinnon osat · {header[2]} osp'
                help_text = f'Valitse {header[2]} osp näistä vaihtoehdoista.'
            assert numbers, (section[1], title)
            groups.append(group(title, numbers, help_text, j == len(headers) - 1 and header[1] == 'Valinnaiset'))
        q['paths'][f'taide{i+1}'] = dict(name=clean(section[1]), title='Artesaani', groups=groups)
    catalog['taideteollisuus'] = q
    for key, q in catalog.items():
        by = {u['number']: u for u in q['units']}
        offered = set()
        for p in q['paths'].values():
            used = set()
            for g in p['groups']:
                assert all(n in by for n in g['numbers'])
                assert not used.intersection(g['numbers']), (key, p['name'], g['title'])
                used.update(g['numbers'])
                g['items'] = [[by[n]['name'], g['ospOverrides'].get(str(n), by[n]['osp'])] for n in g.pop('numbers')]
                del g['ospOverrides']
            offered.update(used)
            p['required'] = [x for g in p['groups'] if 'pakolli' in g['title'].lower() for x in g['items']]
            p['optional'] = [x for g in p['groups'] if 'pakolli' not in g['title'].lower() for x in g['items']]
        assert offered == set(by), (key, 'Units not offered', set(by) - offered)
        print(key, len(q['paths']), 'paths,', len(q['units']), 'units,', sum(len(u['criteria']) for u in q['units']), 'criteria')
    (BASE / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    build()
