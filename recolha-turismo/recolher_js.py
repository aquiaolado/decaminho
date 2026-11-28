"""2.ª passagem: sites que só mostram as páginas com JavaScript (não é anti-robô) + dados abertos do Turismo de Portugal.
Corre no portátil, na pasta turismo-oficial:  python -I recolher_js.py   (retoma sozinho)
Precisa de:  pip install playwright  &&  python -m playwright install chromium
Escreve em saida/<id>-js/paginas.jsonl (mesmo formato do recolher_turismo.py) e saida/dados-gov-tp/.
NÃO usar em sites com proteção anti-robô (Visit Portugal, Visit Lisboa): esses ficam pelos dados abertos.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recolher_turismo as R

SITES_JS = [('ert-algarve', 'https://www.visitalgarve.pt/'), ('ert-norte', 'https://www.visitportoandnorth.travel/'),
            ('rede-aldeiashistoricas', 'https://www.aldeiashistoricasdeportugal.com/'), ('cim-tamegasousa', 'https://www.cimtamegaesousa.pt/')]
PAUSA = 3.0

def dados_gov():
    pasta = os.path.join(R.SAIDA, 'dados-gov-tp'); os.makedirs(pasta, exist_ok=True)
    def get(u):
        time.sleep(1.5)
        return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': R.UA}), timeout=60))
    orgs = get('https://dados.gov.pt/api/1/organizations/?q=' + urllib.parse.quote('Turismo de Portugal') + '&page_size=20')['data']
    lista = []
    for o in orgs:
        if 'turismo' not in o['name'].lower(): continue
        u = 'https://dados.gov.pt/api/1/datasets/?organization=%s&page_size=100' % o['id']
        while u:
            r = get(u); lista += r['data']; u = r.get('next_page')
    json.dump([{'titulo': d['title'], 'licenca': d.get('license'), 'url': d.get('page'),
                'recursos': [{'titulo': x.get('title'), 'formato': x.get('format'), 'url': x.get('url')} for x in d.get('resources', [])]}
               for d in lista], open(os.path.join(pasta, 'catalogo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for d in lista:
        for x in d.get('resources', []):
            fmt = (x.get('format') or '').lower(); url = x.get('url') or ''
            if fmt not in ('json', 'geojson', 'csv', 'xml', 'kml', 'kmz', 'gpx', 'zip', 'xlsx'): continue
            nome = re.sub(r'[^A-Za-z0-9._-]+', '_', (d['slug'] + '__' + (x.get('title') or 'r')))[:150] + '.' + fmt
            dest = os.path.join(pasta, nome)
            if os.path.exists(dest): continue
            try:
                time.sleep(1.5)
                dados = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': R.UA}), timeout=120).read(300_000_000)
                open(dest, 'wb').write(dados)
            except Exception as e:
                print('falhou', url, e)
    print('dados.gov.pt:', len(lista), 'conjuntos')

def site_js(sid, base):
    from playwright.sync_api import sync_playwright
    d = os.path.join(R.SAIDA, sid + '-js'); os.makedirs(d, exist_ok=True)
    fest = os.path.join(d, 'estado.json')
    est = json.load(open(fest, encoding='utf-8')) if os.path.exists(fest) else {'feitas': [], 'fila': [base], 'fase': 'a correr'}
    if est['fase'] == 'feito': return
    feitas = set(est['feitas']); fila = [u for u in est['fila'] if u not in feitas]
    dom = urllib.parse.urlsplit(base).netloc
    rp = urllib.robotparser.RobotFileParser(base + 'robots.txt')
    try: rp.read()
    except Exception: pass
    with sync_playwright() as p, open(os.path.join(d, 'paginas.jsonl'), 'a', encoding='utf-8') as out:
        nav = p.chromium.launch(); pg = nav.new_page(user_agent=R.UA, locale='pt-PT')
        n = 0
        while fila:
            u = fila.pop(0)
            if u in feitas: continue
            feitas.add(u)
            try:
                if not rp.can_fetch(R.UA, u): continue
            except Exception: pass
            time.sleep(PAUSA)
            try:
                pg.goto(u, wait_until='networkidle', timeout=60000)
                html_ = pg.content()
            except Exception:
                continue
            ex = R.Extrator(); ex.feed(html_)
            texto = re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t\r\f\v]+', ' ', ''.join(ex.texto))).strip()
            ligs, fich = [], []
            for h in ex.ligacoes:
                v = urllib.parse.urljoin(u, h).split('#')[0]
                if R.EXT_GEO.search(v) or R.EXT_PDF.search(v): fich.append(v)
                elif urllib.parse.urlsplit(v).netloc == dom:
                    ligs.append(v)
                    if v not in feitas and not R.EXT_SALTAR.search(v) and not R.LINGUAS_OUTRAS.search(v): fila.append(v)
            coords = list(dict.fromkeys('%s.%s,%s' % m for m in R.COORD.findall(texto + ' ' + ' '.join(ex.ligacoes))))[:200]
            out.write(json.dumps({'url': u, 'titulo': ex.titulo.strip()[:300], 'h1': ex.h1.strip()[:300], 'descricao': ex.desc[:600],
                                  'jsonld': ex.jsonld[:10], 'coords': coords, 'ficheiros': list(dict.fromkeys(fich))[:100],
                                  'ligacoes': list(dict.fromkeys(ligs))[:400], 'texto': texto[:8000]}, ensure_ascii=False) + '\n')
            out.flush(); n += 1
            if n % 20 == 0:
                est.update(feitas=sorted(feitas), fila=list(dict.fromkeys(fila))); json.dump(est, open(fest, 'w', encoding='utf-8'))
        nav.close()
    est.update(feitas=sorted(feitas), fila=[], fase='feito'); json.dump(est, open(fest, 'w', encoding='utf-8'))
    print(sid, 'feito', len(feitas))

if __name__ == '__main__':
    import urllib.robotparser
    try: dados_gov()
    except Exception as e: print('dados.gov.pt falhou:', e)
    for sid, base in SITES_JS:
        site_js(sid, base)
    print('FIM JS', time.strftime('%Y-%m-%d %H:%M'))
