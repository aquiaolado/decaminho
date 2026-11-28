#!/usr/bin/env python3
"""Páginas por tema para o menu comum (17 nov 2026, «tudo à vista» no PC).

Gera, a partir dos ficheiros do site (que vêm da base comum; não lê nada de fora):
  lendas/index.html      todas as lendas, por concelho, com a fonte            (lendas.js)
  ruas/index.html        ruas com história, por cidade                        (ruas.js)
  da-terra/index.html    doçaria e produtos da terra, por tipo, e onde há     (produtos.js)
  terra/index.html       «A terra por baixo»: séries, geoparques, geossítios e o chão que pisas (extras.js, chao.js)
  natureza/index.html    áreas protegidas, percursos, cascatas, árvores notáveis, miradouros… (extras.js)
Cada página tem um filtro que procura em tudo (no aparelho, sem pedir nada a ninguém).
«Ver no mapa» abre a página principal em #ponto=lat,lon,nome.
Correr depois de mudar um destes ficheiros:   python3 ferramentas/paginas_temas.py
"""
import json, pathlib, re, sys
from collections import defaultdict
from urllib.parse import quote

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from paginas_site import pagina, e, norm, slug, raiz  # noqa: E402

P = '../'


def dados(js):
    s = (raiz / js).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


# concelhos com página em terras/: chave sem acentos e com espaços ("lagoa algarve") -> (nome, endereço)
TERRAS = {}
for f in (raiz / 'terras').glob('*/index.html'):
    m = re.search(r'<title>O que (?:ver|visitar) em (.+?) · De Caminho', f.read_text(encoding='utf-8'))
    if m:
        TERRAS[f.parent.name.replace('-', ' ')] = (m.group(1).replace('&#x27;', "'"), f.parent.name)


def terra(nome_ou_chave):
    k = re.sub(r'[^a-z0-9]+', ' ', norm(nome_ou_chave)).strip()
    return TERRAS.get(k)


def mapa(lat, lon, nome):
    return f'{P}#ponto={lat:.5f},{lon:.5f},{quote(nome)}'


ESTILO = '''<style>
main{max-width:980px}
.filtro{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 0;margin:8px 0 4px}
.filtro input{width:100%;font:inherit;font-size:16px;padding:11px 16px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.idx{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
.idx a{font-size:13.5px;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:4px 11px;background:var(--card);color:var(--ink)}
.resumo{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:14px 0}
.resumo div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 12px;text-align:center;font-size:14px;color:var(--mut)}
.resumo b{display:block;font:600 26px/1.1 Fraunces,serif;color:var(--acc)}
section.g{margin-top:26px;scroll-margin-top:70px}
section.g>h3,details.g>summary{font:600 22px/1.25 Fraunces,serif;color:var(--ink);margin:0 0 10px}
details.g{margin-top:18px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 16px}
details.g>summary{cursor:pointer;margin:0}details.g>summary small{font:400 14px Inter,sans-serif;color:var(--mut)}
.it{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:10px 0}
details .it{border:0;border-top:1px solid var(--line);border-radius:0;padding:10px 0;margin:0}
.it h4{font:600 17px/1.3 Inter,sans-serif;margin:0 0 4px}
.it p{margin:0 0 6px;font-size:15px}
.it .m{font-size:13px;color:var(--mut)}
.it .m a{color:var(--acc)}
.tg{display:inline-block;font-size:12px;font-weight:600;color:var(--acc);background:var(--soft);border-radius:999px;padding:1px 8px;margin:0 4px 4px 0}
.lst{columns:2 280px;column-gap:24px;margin:8px 0 0;padding:0;list-style:none}
.lst li{break-inside:avoid;padding:5px 0;border-bottom:1px solid var(--line);font-size:14.5px}
.lst li small{color:var(--mut)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;margin:10px 0}
.cards a{display:block;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;text-decoration:none;color:var(--ink)}
.cards a:hover{border-color:var(--acc)}.cards b{display:block}.cards small{color:var(--mut)}
.g h3 a.note{font:400 14px Inter,sans-serif;margin-left:6px}
.vazio{display:none;color:var(--mut);margin:20px 0}
</style>'''

# filtro: esconde os elementos [data-f] que não têm o texto; abre os <details> com resultados
FILTRO = '''<script>
(function(){var i=document.getElementById('fq');if(!i)return;
var n=function(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();};
var its=[].slice.call(document.querySelectorAll('[data-f]'));its.forEach(function(x){var g=x.closest('.g'),h=g&&g.querySelector('h3');x._t=n((h?h.textContent+' ':'')+x.textContent);});  // 27 nov 2026: a terra do grupo também conta («barcelos» não dava nada)
var gs=[].slice.call(document.querySelectorAll('.g'));
i.addEventListener('input',function(){var q=n(i.value.trim()),tot=0;
[].forEach.call(document.querySelectorAll('.idx'),function(x){x.style.display=q?'none':'';});
its.forEach(function(x){var ok=!q||x._t.indexOf(q)>=0;x.hidden=!ok;if(ok)tot++;});
gs.forEach(function(g){var v=g.querySelector('[data-f]:not([hidden])');g.hidden=!v;if(g.tagName==='DETAILS'){if(q&&v){g._o=g._o==null?g.open:g._o;g.open=true;}else if(!q&&g._o!=null){g.open=g._o;g._o=null;}}});
document.getElementById('fv').style.display=tot?'none':'block';});var u=new URLSearchParams(location.search).get('q');if(u){i.value=u;i.dispatchEvent(new Event('input'));}})();
</script>'''


def filtro(ph):
    return f'<div class="filtro"><input id="fq" type="search" placeholder="{e(ph)}" aria-label="{e(ph)}" autocomplete="off"></div><p class="vazio" id="fv">Nada encontrado. Experimenta outra palavra.</p>'


def escrever(pasta, titulo, desc, corpo):
    d = raiz / pasta
    d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(pagina(P, titulo, desc, ESTILO + corpo + FILTRO, pasta + '/'), encoding='utf-8')
    print(pasta + '/', round(len(corpo) / 1024), 'KB')


# ---------- lendas ----------
def lendas():
    L = dados('lendas.js')
    por = defaultdict(set)
    for k, ids in L['f'].items():
        conc = k.split('|')[-1]
        for i in ids:
            por[conc].add(i)
    usados = set().union(*por.values()) if por else set()
    grupos = []
    for conc, ids in por.items():
        t = terra(conc)
        nome = t[0] if t else conc.title()
        grupos.append((norm(nome), nome, t, sorted(ids)))
    grupos.sort()
    sem = [i for i in range(len(L['l'])) if i not in usados]
    corpo = [f'<h2>Lendas</h2><p class="lead">{len(L["l"])} lendas que se contam pelas terras de Portugal: mouras encantadas, tesouros escondidos, milagres e santos. Cada uma traz a fonte de onde a tirámos.</p>',
             '<p class="note">No mapa, a lenda aparece na ficha do monumento ou da terra, e no caminho contamo-la em voz alta.</p>',
             filtro('Procurar uma lenda, uma terra, uma palavra…'),
             '<div class="idx">' + ''.join(f'<a href="#{slug(n)}">{e(n)}</a>' for _, n, _, _ in grupos) + '</div>']
    def item(i):
        x = L['l'][i]
        f = f'<a href="{e(x["u"])}" rel="noopener">{e(x["f"])}</a>' if x.get('u') else e(x.get('f'))
        txt = ''.join(f'<p>{e(p)}</p>' for p in x['x'].split('\n\n')) if x.get('x') else f'<p>{e(x["r"])}</p>'  # texto completo (21 nov 2026)
        return f'<div class="it lg" data-f><h4>{e(x["t"])}</h4>{txt}<div class="m">Fonte: {f}</div></div>'
    for _, nome, t, ids in grupos:
        lig = f' <a class="note" href="{P}terras/{t[1]}/">o que ver em {e(nome)}</a>' if t else ''
        corpo.append(f'<section class="g" id="{slug(nome)}"><h3>{e(nome)}{lig}</h3>' + ''.join(item(i) for i in ids) + '</section>')
    if sem:
        corpo.append('<section class="g" id="outras"><h3>Outras lendas</h3>' + ''.join(item(i) for i in sem) + '</section>')
    # 27 nov 2026 (arrumação antes do teste): a página tinha 231 ecrãs no telemóvel. Cada lenda mostra só o começo
    # e abre com «Ler a lenda toda»; quem procura uma palavra vê as lendas abertas.
    corpo.append('<style>.it.lg>p{display:none}.it.lg>p:first-of-type{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}'
                 '.it.lg.ab>p{display:block}.it.lg .m{display:none}.it.lg.ab .m{display:block}'
                 '.lgb{font:600 14px Inter,sans-serif;color:var(--acc);background:none;border:0;padding:6px 0;cursor:pointer;min-height:40px}</style>'
                 '<script>(function(){document.querySelectorAll(".it.lg").forEach(function(it){var b=document.createElement("button");b.type="button";b.className="lgb";'
                 'b.textContent="Ler a lenda toda";b.setAttribute("aria-expanded","false");b.onclick=function(){var a=it.classList.toggle("ab");b.textContent=a?"Fechar":"Ler a lenda toda";b.setAttribute("aria-expanded",a)};it.appendChild(b);});'
                 'var q=document.getElementById("fq");if(q)q.addEventListener("input",function(){var v=q.value.trim().length>2;document.querySelectorAll(".it.lg").forEach(function(it){it.classList.toggle("ab",v);var b=it.querySelector(".lgb");if(b){b.textContent=v?"Fechar":"Ler a lenda toda";b.setAttribute("aria-expanded",v)}})});})();</script>')
    escrever('lendas', 'Lendas de Portugal, terra a terra', f'{len(L["l"])} lendas portuguesas por concelho, com a fonte: mouras encantadas, tesouros, milagres.', ''.join(corpo))


# ---------- ruas com história ----------
TIPOS_RUA = {'ja-nao-existe': 'O que já não existe', 'nome': 'O nome', 'viveu': 'Quem viveu aqui', 'aconteceu': 'Aqui aconteceu',
             'oficio': 'Ofícios', 'lenda': 'Lenda', 'filme': 'Filmes', 'livro': 'Livros'}


def ruas():
    R = dados('ruas.js')
    try: LIGA = json.load(open(raiz / 'dados' / 'ruas' / 'historia_paginas.json', encoding='utf-8'))  # ruas_pais_site.py (26 nov 2026)
    except (OSError, ValueError): LIGA = {}
    por = defaultdict(list)
    for r in R['r']:
        por[r[1]].append(r)
    corpo = [f'<nav class="rtabs" aria-label="Ruas"><a href="../rua/">A tua rua</a><a href="../ruas/" aria-current="page">Com história</a><a href="../rua/mais/">A rua mais…</a><a href="../rua/estudo/">O estudo</a></nav><h2>Ruas com história</h2><p class="lead">{len(R["r"])} ruas e largos em {len(R["c"])} cidades: quem viveu aqui, o que aconteceu, o que já não existe e de onde vem o nome.</p>',
             '<p class="note">A pé, com o GPS ligado, avisamos-te quando entras numa destas ruas. E qualquer rua do país, mesmo sem história escrita, tem cartão em <a href="../rua/">A tua rua</a>.</p>',
             filtro('Procurar uma rua, uma pessoa, um acontecimento…'),
             '<div class="idx">' + ''.join(f'<a href="#{slug(c)}">{e(c)} ({len(por[i])})</a>' for i, c in sorted(enumerate(R['c']), key=lambda x: norm(x[1]))) + '</div>']
    for i, c in sorted(enumerate(R['c']), key=lambda x: norm(x[1])):
        its = []
        for r in sorted(por[i], key=lambda r: norm(r[0])):
            tg = ''.join(f'<span class="tg">{e(TIPOS_RUA[t])}</span>' for t in (r[4] or '').split() if t in TIPOS_RUA)
            pt = None
            try:
                pt = r[5][0][0]
            except (IndexError, TypeError):
                pass
            mp = f' · <a href="{e(mapa(pt[0], pt[1], r[0]))}">Ver no mapa</a>' if pt else ''
            sl = LIGA.get(f'{r[1]}|{r[0]}')
            h4 = f'<a href="{sl}/">{e(r[0])}</a>' if sl else e(r[0])
            its.append(f'<div class="it" data-f><h4>{h4}</h4>{tg}<p>{e(r[3])}</p><div class="m">{e(c)}{mp}</div></div>')
        # 26 nov 2026: 22 cidades e milhares de ruas, cada cidade fecha-se (abre ao tocar ou ao procurar)
        corpo.append(f'<details class="g" id="{slug(c)}"><summary>{e(c)} <small>{len(its)}</small></summary>' + ''.join(its) + '</details>')
    corpo.append('<script>(function(){function ab(){var d=document.getElementById(decodeURIComponent(location.hash.slice(1)));'
                 'if(d&&d.tagName==="DETAILS")d.open=true;}addEventListener("hashchange",ab);ab();})();</script>')
    corpo.append('<p class="note">Textos próprios (CC BY 4.0), alguns escritos a partir da Wikidata (CC0); traçados das ruas © colaboradores do OpenStreetMap (ODbL).</p>')
    escrever('ruas', 'Ruas com história', f'{len(R["r"])} ruas com história nas capitais de distrito e nas ilhas: quem lhes deu o nome, o que aconteceu, o que já não existe.', ''.join(corpo))


# ---------- da terra ----------
def da_terra():
    D = dados('produtos.js')
    onde = defaultdict(list)
    for t, ids in D['t'].items():
        for i in ids:
            onde[i].append(t)
    por = defaultdict(list)
    for i, p in enumerate(D['p']):
        por[p[1]].append(i)
    selos = sum(1 for p in D['p'] if p[2])
    corpo = [f'<h2>Da terra</h2><p class="lead">{len(D["p"])} doces e produtos da terra, de onde são e o que os faz especiais. {selos} têm selo europeu (DOP, IGP ou ETG).</p>',
             f'<div class="resumo"><div><b>{len(D["p"])}</b>produtos</div><div><b>{selos}</b>com selo europeu</div><div><b>{len(D["o"])}</b>sítios onde provar ou comprar</div><div><b>{len(D["t"])}</b>terras</div></div>',
             f'<p class="note">Os sítios onde provar e comprar estão no mapa; na ida, mostramos «Prove no caminho». Tens um produto da tua terra que falta? <a href="{P}contribuir/">Diz-nos</a>.</p>',
             filtro('Procurar um doce, um queijo, uma terra…'),
             '<div class="idx">' + ''.join(f'<a href="#{k}">{e(v)} ({len(por[k])})</a>' for k, v in D['c'].items() if por[k]) + '</div>']
    for k, v in D['c'].items():
        if not por[k]:
            continue
        its = []
        for i in sorted(por[k], key=lambda i: norm(D['p'][i][0])):
            p = D['p'][i]
            sel = f'<span class="tg">{e(p[2])}</span>' if p[2] else ''
            ts = []
            for t in sorted(onde[i], key=norm):
                tt = terra(t)
                ts.append(f'<a href="{P}terras/{tt[1]}/">{e(t)}</a>' if tt else e(t))
            reg = f' · <a href="{e(p[4])}" rel="noopener">registo</a>' if len(p) > 4 and p[4] else ''
            its.append(f'<div class="it" data-f><h4>{e(p[0])} {sel}</h4><p>{e(p[3])}</p><div class="m">{", ".join(ts)}{reg}</div></div>')
        corpo.append(f'<details class="g" id="{k}"{" open" if k == "doce" else ""}><summary>{e(v)} <small>{len(its)}</small></summary>' + ''.join(its) + '</details>')
    corpo.append('<p class="note">Textos próprios (CC BY 4.0); selos do registo europeu eAmbrosia; sítios © colaboradores do OpenStreetMap (ODbL).</p>')
    escrever('da-terra', 'Doçaria e produtos da terra', f'{len(D["p"])} doces e produtos tradicionais portugueses por terra, com os selos DOP, IGP e ETG.', ''.join(corpo))


# ---------- extras: natureza e a terra por baixo ----------
def lista(E, tipo, mostrar_desc=True):
    t = E['t'].index(tipo)
    xs = [x for x in E['d'] if x[3] == t and 30 < x[1] < 43 and -32 < x[2] < -6]  # fora de Portugal = coordenadas erradas
    xs.sort(key=lambda x: norm(x[0]))
    li = []
    for x in xs:
        d = x[6] if mostrar_desc and len(x) > 6 and x[6] else ''
        u = x[7] if len(x) > 7 and x[7] else ''
        # percursos (18 nov 2026): o nome abre a ficha do percurso no próprio site, com o traçado
        if u.startswith('percurso/'):
            li.append(f'<li data-f><a href="{P}{e(u)}">{e(x[0])}</a>' + (f' <small>{e(d)}</small>' if d else '') + '</li>')
            continue
        extra = (f' <small>{e(d)}</small>' if d else '') + (f' · <a href="{e(u)}" rel="noopener">fonte</a>' if u else '')
        li.append(f'<li data-f><a href="{e(mapa(x[1], x[2], x[0]))}">{e(x[0])}</a>{extra}</li>')
    return xs, '<ul class="lst">' + ''.join(li) + '</ul>'


def terra_por_baixo():
    E, C = dados('extras.js'), dados('chao.js')
    series = [('pegadas-dinossaurios', 'Pegadas de dinossauros'), ('fosseis', 'Fósseis'), ('grutas', 'Grutas'), ('vulcoes', 'Vulcões'),
              ('glaciares', 'Glaciares'), ('monumentos-naturais', 'Monumentos naturais'), ('geomonumentos-lisboa', 'Geomonumentos de Lisboa')]
    series = [(s, n) for s, n in series if (raiz / 'series' / s).exists()]
    geo, geo_ul = lista(E, 'geossitio')
    gp, gp_ul = lista(E, 'geoparque')
    corpo = ['<h2>A terra por baixo</h2><p class="lead">Debaixo das igrejas e dos castelos há outra história, de milhões de anos: rochas, grutas, fósseis, pegadas de dinossauros e vulcões.</p>',
             f'<div class="resumo"><div><b>{len(geo)}</b>geossítios</div><div><b>{len(gp)}</b>geoparques</div><div><b>{len(series)}</b>séries</div><div><b>{len(C["g"])}</b>tipos de chão</div></div>',
             filtro('Procurar um geossítio, uma gruta, uma rocha…'),
             '<section class="g"><h3>Séries «A terra por baixo»</h3><div class="cards">' + ''.join(f'<a data-f href="{P}series/{s}/"><b>{e(n)}</b><small>Ver a série</small></a>' for s, n in series) + '</div></section>',
             f'<section class="g"><h3>Geoparques</h3>{gp_ul}</section>',
             '<section class="g"><h3>O chão que pisas</h3><p class="note">No mapa e no caminho dizemos-te em que rocha estás; estas são as terras de Portugal, pela pedra.</p>']
    for k in C['k']:
        g = C['g'].get(k)
        if g:
            corpo.append(f'<div class="it" data-f><h4>{e(g[0])}</h4><p>{e(g[1])}</p>' + (f'<p class="m">{e(g[2])}</p>' if len(g) > 2 and isinstance(g[2], str) else '') + '</div>')
    corpo.append('</section>')
    corpo.append(f'<details class="g"><summary>Geossítios <small>{len(geo)}</small></summary>{geo_ul}</details>')
    corpo.append('<p class="note">Geossítios: inventário do LNEG; geoparques: Wikidata (CC0); chão: Carta Litológica do Atlas do Ambiente (APA), textos próprios (CC BY 4.0).</p>')
    escrever('terra', 'A terra por baixo', 'Geossítios, geoparques, grutas, fósseis, pegadas de dinossauros e vulcões de Portugal, e o chão que pisas.', ''.join(corpo))


def natureza():
    E = dados('extras.js')
    tipos = [('area_protegida', 'Áreas protegidas', True), ('percurso', 'Percursos pedestres', True), ('cascata', 'Cascatas', False),
             ('arvore_notavel', 'Árvores notáveis', False), ('miradouro', 'Miradouros', False), ('praia_fluvial', 'Praias fluviais', False),
             ('jardim', 'Jardins', False)]
    partes, resumo = [], []
    for k, n, desc in tipos:
        xs, ul = lista(E, k, desc)
        resumo.append(f'<div><b>{len(xs)}</b>{e(n.lower())}</div>')
        partes.append(f'<details class="g" id="{k}"{" open" if k == "area_protegida" else ""}><summary>{e(n)} <small>{len(xs)}</small></summary>{ul}</details>')
    corpo = ['<h2>Natureza e percursos</h2><p class="lead">O que vale a pena ver lá fora: parques e reservas, percursos marcados, cascatas, árvores com história, miradouros e praias de rio.</p>',
             '<div class="resumo">' + ''.join(resumo) + '</div>',
             '<p class="note">Toca num nome para o ver no mapa; nos percursos, abre a ficha com o traçado, o que há pelo caminho e o modo «Fazer este percurso». Na ida, mostramos a natureza que fica no caminho.</p>',
             '<p><a class="btn sec" href="../paisagem/">Paisagem e plantas: o que vês em cada região, árvores autóctones e o que está em flor</a></p>',
             filtro('Procurar um parque, um percurso, uma cascata…')] + partes
    corpo.append('<p class="note">OpenStreetMap (ODbL); ICNF e Turismo de Portugal (CC BY 4.0); Wikidata (CC0).</p>')
    escrever('natureza', 'Natureza e percursos', 'Áreas protegidas, percursos pedestres, cascatas, árvores notáveis, miradouros e praias fluviais de Portugal.', ''.join(corpo))


if __name__ == '__main__':
    lendas()
    ruas()
    da_terra()
    terra_por_baixo()
    natureza()
