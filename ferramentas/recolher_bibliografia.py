"""Recolha no portátil para a bibliografia geral do vol. X de «Portugal Património» (fio C, 16 nov 2026).

A nuvem não chega ao archive.org, à BND nem aos sítios citados; este script corre no portátil (Remote Control)
e escreve em dados/bibliografia/recolha/:
  obras_archive.json   resultados da pesquisa no archive.org para cada obra candidata (obras_candidatas.json)
  textos/<id>.txt.gz   texto OCR (_djvu.txt) das obras de autor em domínio público com correspondência segura
  sitios.json          estado atual de cada sítio da internet citado (sitios_citados.json)
Uso: python ferramentas/recolher_bibliografia.py   (só biblioteca padrão; demora uns minutos)
"""
import gzip, json, re, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / 'dados' / 'bibliografia'
OUT = RAIZ / 'recolha'
UA = {'User-Agent': 'decaminho-bibliografia/1.0 (projeto pessoal, sem fins comerciais)'}


def get(url, binario=False, tent=3):
    for k in range(tent):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read()
                return (b if binario else b.decode('utf-8', 'replace')), r.status, r.geturl()
        except urllib.error.HTTPError as e:
            return None, e.code, url
        except Exception as e:
            err = str(e); time.sleep(3 * (k + 1))
    return None, 'erro: ' + err[:120], url


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9 ]', ' ', s)


def archive(o):
    res = []
    palavras = [w for w in norm(o['titulo']).split() if len(w) > 3][:5]
    apelido = norm(o.get('autor', '')).split()[-1:] if o.get('autor') else []
    qs = []
    if palavras and apelido: qs.append('title:(%s) AND creator:(%s)' % (' AND '.join(palavras), apelido[0]))
    if palavras: qs.append('title:(%s)' % ' AND '.join(palavras))
    for q in qs:
        url = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(
            [('q', q), ('fl[]', 'identifier'), ('fl[]', 'title'), ('fl[]', 'creator'), ('fl[]', 'date'), ('fl[]', 'language'),
             ('fl[]', 'access-restricted-item'), ('rows', '15'), ('output', 'json')])
        t, st, _ = get(url)
        if not t: continue
        for d in json.loads(t).get('response', {}).get('docs', []):
            if d['identifier'] not in {x['identifier'] for x in res}: d['consulta'] = q; res.append(d)
        if res: break
        time.sleep(1)
    for d in res[:6]:  # ficheiros: há texto OCR?
        t, st, _ = get(f'https://archive.org/metadata/{d["identifier"]}/files')
        fs = json.loads(t).get('result', []) if t else []
        d['djvu_txt'] = next((f['name'] for f in fs if f['name'].endswith('_djvu.txt')), '')
        d['pdf'] = next((f['name'] for f in fs if f['name'].endswith('.pdf')), '')
        time.sleep(0.5)
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True); (OUT / 'textos').mkdir(exist_ok=True)
    obras = json.loads((RAIZ / 'obras_candidatas.json').read_text(encoding='utf-8'))
    resultado = {}
    for o in obras:
        r = archive(o); resultado[o['id']] = {'obra': o, 'archive': r}
        print(o['id'], o['titulo'][:50], '->', len(r))
        for d in r:  # texto só de obras livres e com o apelido do autor no criador
            ap = norm(o.get('autor', '')).split()[-1:] if o.get('autor') else []
            if o.get('livre') and d.get('djvu_txt') and ap and ap[0] in norm(str(d.get('creator', ''))) and not d.get('access-restricted-item'):
                b, st, _ = get(f'https://archive.org/download/{d["identifier"]}/{urllib.parse.quote(d["djvu_txt"])}', binario=True)
                if b: (OUT / 'textos' / f'{o["id"]}--{d["identifier"]}.txt.gz').write_bytes(gzip.compress(b)); d['texto_guardado'] = True
        time.sleep(1)
    (OUT / 'obras_archive.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding='utf-8')
    sitios = json.loads((RAIZ / 'sitios_citados.json').read_text(encoding='utf-8'))
    for s in sitios:
        s['estado'] = []
        for u in s['procurar']:
            if not u.startswith('http'): continue
            t, st, fim = get(u, tent=2)
            tit = re.search(r'<title[^>]*>(.*?)</title>', t or '', re.S | re.I)
            s['estado'].append({'url': u, 'codigo': st, 'final': fim, 'titulo': (tit.group(1).strip()[:150] if tit else '')})
        print(s['id'], [x['codigo'] for x in s['estado']])
    (OUT / 'sitios.json').write_text(json.dumps(sitios, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
