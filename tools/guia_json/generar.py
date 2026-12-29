"""Extrae las lecturas de las guías revisadas españolas de Arkham Horror LCG."""
import argparse
import collections
import copy
import difflib
import hashlib
import json
from pathlib import Path
import re
import unicodedata

import pymupdf as fitz


def clean(text):
    return ' '.join(unicodedata.normalize("NFKC", text).split())


def join_lines(rows):
    result = ""
    last = None
    for row in rows:
        t = row['text']
        if last:
            if result.endswith(('-', '\xad')) and t[0].islower():
                result = result[:-1]
            elif row['col'] == last['col'] and row['y'] - last['y'] > 12.5:
                result += "\n\n"
            else:
                result += " "
        result += t
        last = row
    return result.replace('\xad', '').strip()


def lines(page):
    # La capa de texto puede empezar por la columna derecha.
    rows = []
    for block in page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)['blocks']:
        for line in block['lines']:
            spans = [s for s in line['spans'] if s['size'] >= 6 and s['text'].strip()]
            if not spans:
                continue
            x, y = spans[0]['origin']
            if y > page.rect.height - 29:
                continue
            col = f"{page.number+1}{'L' if x < page.rect.width / 2 else 'R'}"
            text = clean(''.join(s['text'] for s in spans))
            if not text:
                continue
            rows.append(dict(text=text, col=col, x=x, y=y, key=col+str(round(y)), spans=spans))
    return sorted(rows, key=lambda a: (a['col'], a['y'], a['x']))



def classify(row):
    spans = row['spans']
    first = spans[0]['font']
    if 'Teutonic' in first:
        return 'heading', row['text']
    if first.startswith(('Anke','Wolgast')):
        return 'story', ''
    if first.startswith('ArnoPro-Bold'):
        label = ''
        for j,s in enumerate(spans):
            if 'Bold' in s['font']:
                label += s['text']
            else:
                break
        if label.strip().endswith(':'):
            if j and ('Italic' in spans[j]['font'] or any('Italic' in s['font'] for s in spans[j+1:])):
                row['text'] = clean(''.join(s['text'] for s in spans[j:]))
                return 'start', clean(label)[:-1]
            if clean(label) == row['text']:
                return 'label', clean(label)[:-1]
    if first == 'ArnoPro-Italic' and not re.search(r', (?:pasa|ve|lee) (?:a |la )',row['text'],re.I):
        return 'story',''
    return 'other',''


def passages(doc, cfg):
    rows = [l for page in doc for l in lines(page)]
    blocks = []
    section = group = active = None
    pending = ""
    skip_next = False
    for i,row in enumerate(rows):
        if skip_next:
            skip_next = False
            continue
        key = row['key']
        kind, label = classify(row)
        if kind == 'heading':
            active = None
            pending = ""
            if re.match(r'^(Escenario (?:secreto )?[IVX]+(?:[-–][AB])?:|Interludio [IVX]+:|Prólogo$|Epílogo$)',label):
                if label.endswith(':') or label.endswith(' en'):
                    label += ' ' + rows[i+1]['text']
                    skip_next = True
                section = label.replace('–','-')
                group = 'introduccion'
            elif label.startswith('NO LEAS') and section and section.startswith('Escenario '):
                group = 'resoluciones'
            elif not label.lower().startswith('hasta el final'):
                group = None
            continue
        if not group:
            continue
        if key in cfg.get('tail', []):
            row['text'] = clean(row['spans'][-1]['text'])
            kind, label = 'start', cfg['labels'][key]
        if key in cfg.get('force',[]):
            kind = 'story'
        if key in cfg.get('stop',[]):
            active = None
            continue
        if kind=='label':
            pending = label
        if kind=='other' and active and any('Italic' in s['font'] for s in row['spans']) and not row['text'].startswith(('Æ','=')):
            last = active['rows'][-1]
            if row['col']==last['col'] and row['y']-last['y']<12 and not last['text'].endswith(('.',':','!','?','”')):
                kind = 'story'
        if kind not in ('story','start'):
            active = None
            continue
        if active and not label:
            last = active['rows'][-1]
            if last['col']!=row['col'] or row['y']-last['y']>20:
                active = None
        if active is None or label:
            if key in cfg.get('continue',[]):
                active = blocks[-1]
            else:
                active = dict(key=key, section=section, group=group, label=label or pending, rows=[])
                blocks.append(active)
            pending = ''
        active['rows'].append(row)
    for b in blocks:
        b['text'] = join_lines(b['rows'])
    return blocks


def selected(doc, cfg):
    for b in passages(doc, cfg):
        key = b['key']
        label = cfg.get('labels',{}).get(key,b['label'])
        if not label and len(b['text'])<240:
            continue
        if key in cfg.get('exclude',[]):
            continue
        if 'derrotados)' in label or (not label and b['group']=='resoluciones'):
            label = 'Ninguna resolución'
        b['label'] = label or b['section']
        # Acotaciones editoriales del diario, ausentes de las locuciones.
        text = re.sub(r'^\(El siguiente texto está garabateado [^\n]+\)\.\s*', '', b['text'])
        text = re.sub(r'\s*(?:\(La entrada del diario termina de forma abrupta\)\.|–Alejandro Vela)$', '', text)
        b['text'] = text.replace('construyórealmente','construyó realmente').replace('...Pero', '... Pero')
        yield b



def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii","ignore").decode()
    return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')


def section_id(title):
    if title == 'Prólogo':
        return 'intro'
    if title == 'Epílogo':
        return 'escenario_epilogo'
    head = title.split(':')[0].replace(' secreto','')
    name, number = head.split()
    roman, _, part = number.partition('-')
    values = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX'.split()
    return slug(f'{name}_{values.index(roman)+1}_{part}')


def about(doc):
    rows = [r for r in lines(doc[1]) if r['col']=='2L']
    try:
        start = next(i for i,r in enumerate(rows) if r['text'].startswith('“'))
        end = next(i for i,r in enumerate(rows) if r['text']=='Índice')
        split = next(i for i,r in enumerate(rows) if 'es una campaña' in r['text'])
        quote = join_lines(rows[start:split-1])+'\n'+rows[split-1]['text']
        return [quote,join_lines(rows[split:end])]
    except StopIteration:
        return []


def component(kind, title, entries=None):
    return dict(type=kind, title=title, items=entries or [])


def scene(sid, title, components):
    return dict(id=sid,title=title,components=components)


def suffix(group, label, n, size):
    if group == 'introduccion':
        return 'intro' if size==1 else f'intro_{n}'
    if label == 'Ninguna resolución':
        return 'no_reso'
    if label.startswith('Investigador derrotado'):
        return 'derrotado' if '(' not in label else 'derrotado_'+slug(label.split('(')[1])
    match = re.match(r'Resolución (\d+)', label)
    return 'reso_'+match[1] if match else 'reso_extra_'+str(n)


def generate(doc, cfg, blocks):
    # No se leen transcripciones ni listas de escenarios del catálogo.
    campaign = dict(type='campaign',origin='oficial',era=1,comingSoon=False,beta=True,
                    id=cfg['id'],title=cfg['title'],banner='',about=about(doc),
                    intro=component('introduccion','Introducción'),scenarios=[])
    prefix = 'cap1_'+cfg['code']+'_'
    groups = collections.defaultdict(list)
    for block in blocks:
        groups[block['section'],block['group']].append(block)
    inter = scene('interludios','Interludios',[])
    for (title,kind), batch in groups.items():
        sid = section_id(title)
        entries = []
        for n,b in enumerate(batch,1):
            if sid=='intro':
                name = 'intro' if n==1 else 'intro_'+str(n)
            elif sid.startswith('interludio_') or sid=='escenario_epilogo':
                name = f'{sid}_{n}'
            else:
                name = sid+'_'+suffix(kind,b['label'],n,len(batch))
            b['id'] = prefix+name
            entries.append(dict(id=b['id'],label=b['label'],text=b['text'],audio=''))
        if sid=='intro':
            campaign['intro']['items'] = entries
        elif sid.startswith('interludio_'):
            if not inter['components']:
                campaign['scenarios'].append(inter)
            inter['components'].append(component('interludio',title,entries))
        elif sid=='escenario_epilogo':
            campaign['scenarios'].append(scene(sid,title,[component('introduccion',title,entries)]))
        elif kind=='introduccion':
            heading = 'Introducciones' if len(entries)>1 else 'Introducción'
            campaign['scenarios'].append(scene(sid,title,[
                component(kind,heading,entries),component('actos_planes','Actos y Planes'),
                component('resoluciones','Resoluciones')]))
        else:
            target = next(s for s in campaign['scenarios'] if s['id']==sid)
            target['components'][-1]['items'] = entries
    return campaign


def parts(campaign):
    yield 'intro',campaign['intro']
    for s in campaign['scenarios']:
        for c in s['components']:
            yield section_id(c['title']) if s['id']=='interludios' else s['id'], c


def words(text):
    return re.findall(r'\w+',clean(text).casefold())


def compare(blocks, ref):
    # Se restringe la comparación al capítulo correspondiente. Hay párrafos
    # repetidos en capítulos distintos y ramas que solo difieren al final.
    available = collections.defaultdict(list)
    for b in blocks:
        available[section_id(b['section'])].append(b)
    for sid,c in parts(ref):
        if c['type']=='actos_planes':
            continue
        for item in c['items']:
            for seg in item.get('segments',[item]):
                text = seg['content'] if 'content' in seg else seg['text']
                a = words(text)
                def score(b):
                    return difflib.SequenceMatcher(None,a,words(b['text']),autojunk=False).ratio()
                candidates = sorted(available[sid],key=score,reverse=True)
                if not candidates or score(candidates[0])<0.96:
                    raise ValueError(f"No se pudo validar {item['id']}. Revisa la versión de la guía.")
                if len(candidates)>1 and score(candidates[0])==score(candidates[1]):
                    candidates = [b for b in candidates if b['label']==item['label'] and score(b)==score(candidates[0])]
                    if len(candidates)!=1:
                        raise ValueError(f"Coincidencia ambigua para {item['id']}")
                b = candidates[0]
                available[sid].remove(b)
                b['original'] = item['id']
                b['coincidencia'] = round(score(b),6)
                b['mismas_palabras'] = a==words(b['text'])
                b['mismo_texto_sin_espacios_extra'] = clean(text)==clean(b['text'])
                if not b['mismo_texto_sin_espacios_extra']:
                    old,new = text.split(),b['text'].split()
                    b['cambios'] = [dict(catalogo=' '.join(old[x:y]),pdf=' '.join(new[u:v]))
                                    for tag,x,y,u,v in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes()
                                    if tag!='equal']


def merge(raw, ref, blocks):
    # Solo se incorporan lecturas nuevas. La voz existente puede reflejar
    # decisiones de edición que no están en la guía.
    result = copy.deepcopy(ref)
    by_id = {b['id']:b for b in blocks}
    scenarios = {s['id']:s for s in result['scenarios']}
    for s in raw['scenarios']:
        sid = s['id']
        if sid not in scenarios and sid!='interludios':
            result['scenarios'].append(copy.deepcopy(s))
        elif sid=='interludios':
            for c in s['components']:
                if not any(k==section_id(c['title']) for k,_ in parts(result)):
                    if sid not in scenarios:
                        scenarios[sid] = scene(sid,s['title'],[])
                        result['scenarios'].append(scenarios[sid])
                    scenarios[sid]['components'].append(copy.deepcopy(c))
    for sid,c in parts(raw):
        if c['type']=='actos_planes':
            continue
        anchor = None
        for item in c['items']:
            b = by_id[item['id']]
            if 'original' in b:
                anchor = b['original']
                continue
            targets = [part for key,part in parts(result) if key==sid and part['type']==c['type']]
            if len(targets)!=1:
                raise ValueError(f"Revisar el componente {sid} / {c['type']}")
            entries = targets[0]['items']
            ids = [e['id'] for e in entries]
            if item['id'] not in ids:
                position = ids.index(anchor)+1 if anchor in ids else 0
                entries.insert(position,copy.deepcopy(item))
            elif item!=entries[ids.index(item['id'])]:
                raise ValueError(f"Identificador ocupado {item['id']}")
            anchor = item['id']
    return result



def unique_routes(campaign):
    # main.js busca el primer componente cuyo type coincide con la ruta.
    for s in campaign['scenarios']:
        if s['id']=='interludios':
            for n,c in enumerate(s['components']):
                if n:
                    c['type'] = section_id(c['title'])


def check(campaign, ref=None):
    seen = {}
    routes = set()
    for s in campaign['scenarios']:
        for c in s['components']:
            route = (s['id'],c['type'])
            if route in routes:
                raise ValueError(f'Ruta repetida {route}')
            routes.add(route)
            if not c['items'] and c['type']!='actos_planes':
                raise ValueError(f'Componente vacío {route}')
    for _,c in parts(campaign):
        for item in c['items']:
            key = item['id']
            if key in seen or not key or not item['label'].strip():
                raise ValueError(f'ID duplicado o incompleto {key}')
            seen[key] = item
            if 'segments' in item:
                if not item['segments'] or any('src' not in s or 'content' not in s for s in item['segments']):
                    raise ValueError(f'Segmentos incompletos {key}')
            elif not isinstance(item['audio'],str) or not item['text'].strip():
                raise ValueError(f'Entrada incompleta {key}')
            if c['type']!='actos_planes' and re.search(r'[\xad\ue000-\uf8ff\ufffdÆ]',item.get('text','')):
                raise ValueError(f'Revisar símbolos en {key}')
    if ref:
        for _,c in parts(ref):
            for item in c['items']:
                if seen.get(item['id'])!=item:
                    raise ValueError(f"Cambio en la entrada original {item['id']}")
    return len(seen)


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    if read(path)!=obj:
        raise ValueError(f'Error al verificar {path}')


def trace(block):
    entry = {k:v for k,v in block.items() if k not in ('rows','text')}
    entry['hasta'] = block['rows'][-1]['key']
    entry['caracteres'] = len(block['text'])
    return entry


def export(pdf, out, cfg, catalog=None):
    with fitz.open(pdf) as doc:
        blocks = list(selected(doc,cfg))
        if not blocks or len(blocks)!=cfg['expected']:
            raise ValueError(f"{pdf.name}: se esperaban {cfg['expected']} lecturas y salieron {len(blocks)}")
        raw = generate(doc,cfg,blocks)
    name = cfg['id']+'.json'
    if not raw['about'] or not raw['intro']['items']:
        raise ValueError(f'Falta la introducción de {name}')
    summary = dict(pdf=pdf.name,sha256=cfg['sha256'],lecturas_pdf=len(blocks))
    if catalog and (catalog/name).exists():
        ref = read(catalog/name)
        compare(blocks,ref)
        merged = merge(raw,ref,blocks)
        unique_routes(merged)
        total = check(merged,ref)
        old = sum('original' in b for b in blocks)
        cards = sum(len(c['items']) for _,c in parts(ref) if c['type']=='actos_planes')
        if total!=sum(len(c['items']) for _,c in parts(ref))+len(blocks)-old:
            raise ValueError('Número inesperado de entradas tras la combinación')
        summary.update(lecturas_localizadas=old,
            mismas_palabras=sum(b.get('mismas_palabras',False) for b in blocks),
            nuevas=len(blocks)-old,entradas_de_cartas_conservadas=cards,items_combinados=total)
        write(out/'combinados'/name,merged)
    unique_routes(raw)
    if check(raw)!=len(blocks):
        raise ValueError('Pérdida de lecturas')
    write(out/'solo_pdf'/name,raw)
    write(out/'revision'/name,dict(resumen=summary,lecturas=[trace(b) for b in blocks]))
    return summary


def explore(pdf,out,digest):
    # Diagnóstico para otra edición. Se incluyen también los fragmentos
    # breves, para no perder pasajes sin título al ajustar un perfil.
    with fitz.open(pdf) as doc:
        candidates = passages(doc,{})
        rows = [dict(key=l['key'],text=l['text'],fonts=[s['font'] for s in l['spans']])
                for p in doc for l in lines(p)]
    write(out/'exploracion'/(pdf.stem+'.json'),dict(sha256=digest,
          candidatos=[dict(trace(b),text=b['text']) for b in candidates],lineas=rows))
    print(f'{pdf.name}: {len(candidates)} candidatos sin validar. Revisa exploracion/.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proyecto',type=Path,default=Path.cwd())
    parser.add_argument('--pdf',type=Path,help='Procesar solo este PDF')
    parser.add_argument('--salida',type=Path,required=True)
    parser.add_argument('--solo-pdf',action='store_true',help='No abrir el catálogo existente')
    parser.add_argument('--explorar',action='store_true',help='Listar candidatos y líneas sin aplicar perfiles')
    args = parser.parse_args()
    root = args.proyecto.resolve()
    out = args.salida.resolve()
    catalog = root/'src/i18n/es/data/campaigns'
    if out.is_relative_to(root/'src') or out.is_relative_to(root/'guias'):
        parser.error('Elige una carpeta de salida separada de src y guias.')
    profiles = read(Path(__file__).with_name('perfiles.json'))
    source = [args.pdf] if args.pdf else sorted((root/'guias').glob('*.pdf'))
    if not source:
        parser.error('No se encontraron guías. Indica --proyecto o --pdf.')
    for pdf in source:
        with pdf.open('rb') as f:
            digest = hashlib.file_digest(f,'sha256').hexdigest()
        cfg = next((p for p in profiles if p['sha256']==digest),None)
        if args.explorar or cfg is None:
            explore(pdf,out,digest)
            continue
        summary = export(pdf,out,cfg,None if args.solo_pdf else catalog)
        print(json.dumps(summary,ensure_ascii=False))


if __name__ == '__main__':
    main()
