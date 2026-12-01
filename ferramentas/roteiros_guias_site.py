#!/usr/bin/env python3
"""Roteiros a partir dos guias de viagem (28 nov 2026, programa 5 dos livros novos).

Os guias portugueses (Percursos de Evasão, Fim-de-Semana, Terra Fria, Fortalezas da Raia, Castelos do Tejo…) propõem itinerários;
daí tirámos só QUE sítios cada itinerário junta. O percurso, a ordem (para não andar para trás), os títulos e os textos são nossos.
Fonte: comum/roteiros_guias.json do asfeiras (ferramentas/guias_para_comum.py), copiado para dados/roteiros/roteiros_guias.json.
Saídas:
  roteiros/index.html            todos os roteiros, por região
  roteiros/<id>/index.html       um roteiro: paragens pela ordem, porquê parar, Google Maps, partilhar, imagem do traçado
  dados/roteiros/paginas.txt     endereços para o sitemap (o paginas_site.py junta-os)
Uso: python3 ferramentas/roteiros_guias_site.py [../asfeiras/comum/roteiros_guias.json]
"""
import html, json, math, pathlib, re, shutil, sys, unicodedata
from urllib.parse import quote, urlencode
raiz = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(raiz / 'ferramentas'))
from paginas_site import pagina, curto, SITE  # noqa: E402
COPIA = raiz / 'dados' / 'roteiros' / 'roteiros_guias.json'
e = lambda s: html.escape(str(s), quote=True)
def norm(s): return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
def slug(s): return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'
def km(a, b): return math.hypot((a[0] - b[0]) * 110.57, (a[1] - b[1]) * 111.32 * math.cos(math.radians(a[0])))
REGIOES = ['Várias regiões', 'Norte', 'Centro', 'Lisboa e Tejo', 'Alentejo', 'Algarve', 'Madeira', 'Açores']
TIPO = {'miradouro': 'Miradouro', 'museu': 'Museu', 'jardim': 'Jardim', 'praia': 'Praia', 'praia_fluvial': 'Praia fluvial', 'cascata': 'Cascata',
        'arvore_notavel': 'Árvore notável', 'geossitio': 'Geossítio', 'igreja': 'Igreja', 'capela': 'Capela', 'convento': 'Convento', 'castelo': 'Castelo',
        'torre': 'Torre', 'palacio': 'Palácio', 'ponte': 'Ponte', 'fonte': 'Fonte', 'arqueologia': 'Sítio arqueológico', 'lagoa': 'Lagoa', 'gruta': 'Gruta',
        'moinho': 'Moinho', 'mata': 'Mata', 'levada': 'Levada', 'aqueduto': 'Aqueduto', 'termas': 'Termas', 'farol': 'Farol', 'barragem': 'Barragem'}
CSS = '''<style>.rot-ol{list-style:none;padding:0;counter-reset:p}.rot-ol li{position:relative;padding:10px 0 12px 44px;border-bottom:1px solid var(--line)}
.rot-ol li:before{counter-increment:p;content:counter(p);position:absolute;left:0;top:10px;width:32px;height:32px;border-radius:50%;background:var(--acc);color:var(--on);display:grid;place-items:center;font-weight:700}
.rot-seg{font-size:13px;color:var(--mut);margin-top:4px}.rot-img{width:100%;height:auto;border-radius:14px;border:1px solid var(--line);margin:12px 0}
.rot-btns{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.rot-lista li{margin:6px 0}</style>'''


def main():
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else COPIA
    dados = json.loads(src.read_text(encoding='utf-8'))
    if src != COPIA:
        COPIA.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, COPIA)
    s = (raiz / 'porque.js').read_text(encoding='utf-8'); PQ = json.loads(s[s.index('{'):s.rindex('}') + 1]).get('q', {})
    pags = set(p.name for p in (raiz / 'locais').iterdir())
    def url_local(p):
        if p['k'] != 'b': return ''
        u = slug(curto(p['n'])) + '-' + slug(p['c'])
        return f'locais/{u}/' if u in pags else ''
    shutil.rmtree(raiz / 'roteiros', ignore_errors=True)
    urls, idx = ['roteiros/'], {r: [] for r in REGIOES}
    for r in dados['roteiros']:
        st = r['paragens']; u = f'roteiros/{r["id"]}/'
        pe = r['modo'] == 'pe'
        cods = '.'.join(c for c in (p.get('q') or ('S' + p['s'] if p.get('s') else '') for p in st) if c)[:900]
        gm = {'api': 1, 'origin': f'{st[0]["la"]},{st[0]["lo"]}', 'destination': f'{st[-1]["la"]},{st[-1]["lo"]}', 'travelmode': 'walking' if pe else 'driving'}
        meio = st[1:-1][:9]
        if meio: gm['waypoints'] = '|'.join(f'{p["la"]},{p["lo"]}' for p in meio)
        gmaps = 'https://www.google.com/maps/dir/?' + urlencode(gm, safe=',|')
        partilha = '../../r/?' + urlencode({'t': r['titulo'], 'd': r['desc'][:160], 's': cods}) if cods else ''
        corpo = [CSS, f'<h2>{e(r["titulo"])}</h2>', f'<p class="lead">{e(r["desc"])}</p>',
                 f'<p class="note">{"A pé" if pe else "De carro"} · {len(st)} paragens · cerca de {str(r["km"]).replace(".", ",")} km'
                 + (' · para fazer em vários dias' if r.get('longo') else '') + ' · ' + e(', '.join(r['concelhos'][:4])) + '</p>',
                 '<div class="rot-btns">' + f'<a class="btn" href="{e(gmaps)}" target="_blank" rel="noopener"><b>Seguir no Google Maps</b></a>'
                 + f'<a class="btn" href="../../#ver={st[0]["la"]},{st[0]["lo"]}">Abrir no mapa do De Caminho</a>'
                 + (f'<a class="btn" href="{e(partilha)}">Mandar a alguém</a>' if partilha else '') + '</div>']
        if cods and len(cods.split('.')) > 1:
            corpo.append(f'<img class="rot-img" loading="lazy" src="../../r/img.php?{e(urlencode({"s": cods, "t": r["titulo"]}))}" alt="O traçado do roteiro com as paragens numeradas" width="1200" height="630">')
        corpo.append('<ol class="rot-ol">')
        for i, p in enumerate(st):
            ul = url_local(p)
            nome = e(curto(p['n']))
            ln = f'<a href="../../{ul}">{nome}</a>' if ul else f'<a href="../../#ver={p["la"]},{p["lo"]}">{nome}</a>'
            info = [p['c']] if p.get('c') else []
            if p.get('cl') and 'Sem prote' not in p['cl']: info.append(p['cl'])
            elif p.get('t') in TIPO: info.append(TIPO[p['t']])
            if p['k'] == 'g': info.append('recomendado nos guias de viagem')
            txt = PQ.get(p.get('q') or '', '')
            seg = f'<div class="rot-seg">Até à paragem seguinte: cerca de {max(1, round(km((p["la"], p["lo"]), (st[i + 1]["la"], st[i + 1]["lo"])) * (1.25 if pe else 1.3)))} km</div>' if i < len(st) - 1 else ''
            if pe and i < len(st) - 1:
                d = km((p["la"], p["lo"]), (st[i + 1]["la"], st[i + 1]["lo"])) * 1.25
                seg = f'<div class="rot-seg">Até à paragem seguinte: cerca de {max(50, round(d * 1000, -1))} m a pé</div>'
            corpo.append(f'<li><b>{ln}</b><br><span class="note">{e(" · ".join(info))}</span>' + (f'<br>{e(txt)}' if txt else '') + seg + '</li>')
        corpo.append('</ol>')
        corpo.append('<p class="note">A ordem é nossa: começa numa ponta e segue para a mais próxima, para não andares para trás. '
                     'Confirma horários antes de ir. Paragens citadas em: ' + e('; '.join(r['guias'])) + '. Percurso e textos do De Caminho.' + (f' <a href="{e(r["url"])}" rel="noopener nofollow">Ver no site oficial</a>.' if r.get('url') else '') + '</p>')
        corpo.append('<p>' + ' · '.join(f'<a href="../../terras/{slug(c)}/">O que ver em {e(c)}</a>' for c in r['concelhos'][:3]) + ' · <a href="../">Outros roteiros</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'TouristTrip', 'name': r['titulo'], 'description': r['desc'], 'url': SITE + u,
              'itinerary': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'TouristAttraction', 'name': p['n'],
                            'geo': {'@type': 'GeoCoordinates', 'latitude': p['la'], 'longitude': p['lo']}}} for i, p in enumerate(st)]}}
        pth = raiz / u; pth.mkdir(parents=True, exist_ok=True)
        (pth / 'index.html').write_text(pagina('../../', r['titulo'], r['desc'][:300], '\n'.join(corpo), u, ld,
                                               migalhas=[('Roteiros', 'roteiros/'), (r['titulo'], u)]), encoding='utf-8')
        urls.append(u); idx.setdefault(r['regiao'], []).append(r)
    corpo = [CSS, '<h2>Roteiros de um dia</h2>', '<p class="lead">Os guias de viagem portugueses juntaram, ao longo de décadas, sítios que vale a pena ver no mesmo dia. '
             'Fizemos com eles roteiros nossos: paragens pela ordem certa, o porquê de cada uma e o caminho no Google Maps.</p>',
             '<p class="note">Também há <a href="../caminhos/">o que ver entre duas terras</a>, <a href="../percurso/#cidade">passeios a pé na cidade</a> e <a href="../caminhos-laicos/">caminhos a pé com passaporte</a>.</p>']
    for reg in REGIOES:
        rs = idx.get(reg) or []
        if not rs: continue
        corpo.append(f'<h3>{e(reg)}</h3><ul class="rot-lista">')
        for r in sorted(rs, key=lambda r: norm(r['titulo'])):
            corpo.append(f'<li><a href="{e(r["id"])}/"><b>{e(r["titulo"])}</b></a> <span class="note">· {"a pé" if r["modo"] == "pe" else "de carro"}, {len(r["paragens"])} paragens</span></li>')
        corpo.append('</ul>')
    (raiz / 'roteiros' / 'index.html').write_text(pagina('../', 'Roteiros de um dia', 'Roteiros de um dia por Portugal, a partir dos sítios que os guias de viagem juntam: paragens pela ordem certa e o porquê de cada uma.',
                                                        '\n'.join(corpo), 'roteiros/', migalhas=[('Roteiros', 'roteiros/')]), encoding='utf-8')
    (raiz / 'dados' / 'roteiros' / 'paginas.txt').write_text('\n'.join(urls) + '\n', encoding='utf-8')
    # sitemap: junta já os endereços novos (o paginas_site.py volta a juntá-los a partir de paginas.txt)
    sm = raiz / 'sitemap.xml'
    if sm.exists():
        t = sm.read_text(encoding='utf-8'); t = re.sub(r'<url><loc>' + re.escape(SITE) + r'roteiros/[^<]*</loc></url>\n', '', t)
        t = t.replace('</urlset>', ''.join(f'<url><loc>{SITE}{x}</loc></url>\n' for x in urls) + '</urlset>')
        sm.write_text(t, encoding='utf-8')
    print(f'roteiros/: {len(dados["roteiros"])} roteiros, {sum(len(r["paragens"]) for r in dados["roteiros"])} paragens')


if __name__ == '__main__':
    main()
