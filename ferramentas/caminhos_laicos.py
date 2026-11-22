#!/usr/bin/env python3
"""Caminhos laicos (20 nov 2026): gera as páginas de cada caminho, a lista comum e a página de todos os caminhos.

Fonte: ferramentas/caminhos_laicos.json (textos, carimbos, etapas). O motor está em caminhos-laicos/caminho.js.
Saídas:
  <url>/index.html                 uma página por caminho (ex.: caminho-da-geira/)
  caminhos-laicos/lista.js         resumo de todos os caminhos (também o da Liberdade, feito à mão), para o
                                   passaporte e para a página de todos os caminhos
  caminhos-laicos/index.html       todos os caminhos, a coleção (níveis e duplos) e o dia certo de cada um
Uso: python3 ferramentas/caminhos_laicos.py   (sem rede; resolve os carimbos pelas fichas de locais.js)
"""
import json, os, re, sys, unicodedata, html

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def norm(s): return unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
def slug(s): return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')[:80] or 'local'
e = lambda s: html.escape(str(s), quote=True)
def curto(s):  # igual a paginas_site.py, que dá os endereços das fichas
    s = str(s or '')
    if len(s) <= 70: return s
    c = re.search(r',| incluindo| compreendendo| constituído', s)
    return s[:c.start()] if c and 15 < c.start() < 70 else re.sub(r'\s+\S*$', '', s[:67]) + '…'

# O Caminho da Liberdade tem página própria (caminho-da-liberdade/); aqui só o resumo para a coleção.
LIBERDADE = {"id": "liberdade", "url": "caminho-da-liberdade", "nome": "Caminho da Liberdade", "de": "Santarém",
             "para": "Largo do Carmo", "km": 86, "etapas": 5, "tema": "A coluna de Salgueiro Maia, a pé",
             "dia": "25 de Abril", "foto": "Largo do Carmo - fontana.jpg",
             "carimbos": ["santarem", "valada", "azambuja", "vfx", "sacavem", "carmo"], "minimo": 4}
# Duplos: dois caminhos que se tocam ou continuam a mesma história
DUPLOS = [["liberdade", "resistencia", "Duplo da Liberdade", "O 25 de Abril e as prisões que ele abriu."],
          ["liberdade", "linhas-de-torres", "Duplo do Tejo", "Os dois caminhos encontram-se em Alhandra."],
          ["linhas-de-torres", "raia", "Duplo de 1810", "Almeida e as Linhas: o mesmo ano da invasão francesa."],
          # séc. XX (22 nov 2026, ferramentas/caminhos_seculo_xx.py)
          ["republica", "liberdade", "Duplo das duas revoluções", "1910 e 1974: as duas acabam na Baixa de Lisboa."],
          ["refugiados", "resistencia", "Duplo de fugir e resistir", "Os que fugiram da guerra e os que ficaram a lutar."],
          ["terra", "abril-a-sul", "Duplo do Alentejo de Abril", "A terra e a canção: Baleizão e Grândola."],
          ["luz", "geira", "Duplo das aldeias debaixo de água", "A Luz e Vilarinho da Furna, cobertas pelas barragens."]]


def coords_locais():
    src = open(os.path.join(RAIZ, 'locais.js'), encoding='utf-8').read()
    raw = json.JSONDecoder().raw_decode(src[src.index('{'):])[0]
    pags = set(os.listdir(os.path.join(RAIZ, 'locais')))
    out = {}
    for r in raw['d']:
        s = slug(curto(r[0])) + '-' + slug(r[4] or '')
        if s in pags and s not in out:
            out[s] = (r[1], r[2])
    return out, pags


CSS = """#mapa{height:360px;border-radius:16px;border:1px solid var(--line);margin:16px 0;background:var(--soft)}
.etapa h3{margin-top:0}.etapa.nova{outline:3px solid var(--acc);outline-offset:2px}
.meta{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:14px;color:var(--mut);margin-bottom:10px}.meta b{color:var(--ink);font-weight:600}
.carimbos{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:12px 0}
.carimbo{border:2px dashed var(--line);border-radius:14px;padding:12px;text-align:center;font-size:14px;background:var(--card)}
.carimbo .sel{font:600 15px/1.2 Fraunces,serif;display:block;margin-bottom:6px}
.carimbo.ok{border:2px solid var(--acc);color:var(--acc)}.carimbo.palavra{border-color:var(--acc2);color:var(--acc2)}
main button{font:inherit;font-size:13px;border:0;border-radius:999px;padding:6px 12px;margin-top:6px;background:var(--acc);color:var(--on);cursor:pointer}
main button.sec{background:var(--soft);color:var(--acc)}
main input{font:inherit;padding:8px 12px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--ink);width:100%;max-width:320px}
#cert{max-width:100%;border-radius:12px;border:1px solid var(--line);margin-top:12px;display:none}
.estado{min-height:1.4em}.barra{height:10px;border-radius:99px;background:var(--soft);overflow:hidden;margin:10px 0}.barra i{display:block;height:100%;background:var(--acc);width:0}
#casa-km{max-width:120px}"""

CAB = """<!doctype html>
<html lang="pt-PT">
<head>
<meta name="robots" content="noindex">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1f">
<title>{titulo} · De Caminho</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://decaminho.pt/{url}/">
<meta property="og:title" content="{titulo}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:site_name" content="De Caminho"><meta property="og:url" content="https://decaminho.pt/{url}/">
<link rel="icon" href="../marca/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../marca/icone-180.png">
<link href="../fontes/fontes.css" rel="stylesheet">
<link rel="stylesheet" href="../paginas.css">
{extra}<style>
{css}
</style>
</head>
<body>
<header>
  <a class="brand" href="../">
    <img src="../marca/simbolo.svg" width="34" height="34" alt="">
    <div><h1>De Caminho</h1><small>Aproveita cada ida.</small></div>
  </a>
  <nav><a class="casa" href="../">Mapa</a><a href="../caminhos-laicos/">Caminhos a pé</a><a href="../passaporte/">Passaporte</a><a href="../sobre/">Sobre</a></nav>
</header>
<main>
"""
ROD = """</main>
<footer>Dados: Património Cultural, I.P. (Ulysses, SIPA), Wikidata (CC0), Wikipédia. Mapa e traçado © colaboradores do OpenStreetMap (ODbL), percurso pelo serviço FOSSGIS. Textos próprios, CC BY 4.0. · <a href="../privacidade/">Privacidade</a></footer>
"""


def pagina(c, coords, pags):
    car = []
    for cid, nome, onde, raio in c['carimbos']:
        if isinstance(onde, list):
            lat, lon = onde
        else:
            if onde not in coords:
                sys.exit(f'{c["id"]}: carimbo {cid} sem ficha {onde}')
            lat, lon = coords[onde]
        car.append([cid, nome, round(lat, 5), round(lon, 5), raio])
    et = []
    for x in c['etapas']:
        loc = [l for l in x.get('loc', []) if l[0] in pags]
        falta = [l[0] for l in x.get('loc', []) if l[0] not in pags]
        if falta: print('  aviso, sem ficha:', c['id'], falta)
        et.append({k: x[k] for k in ('n', 'km', 'p', 'dorme', 'volta', 'h', 'olha') if k in x} | {'loc': loc})
    K = {'id': c['id'], 'nome': c['nome'], 'de': c['de'], 'para': c['para'], 'cor': c.get('cor'), 'cor2': c.get('cor2'),
         'lema': c.get('lema'), 'minimo': c['minimo'], 'carimbos': car, 'etapas': et}
    km = sum(x['km'] for x in c['etapas'])
    p = [CAB.format(titulo=e(c['nome']), desc=e(f"De {c['de']} a {c['para']} a pé, cerca de {km} km em {len(et)} etapas. {c['tema']}. Com passaporte, carimbos e certificado."),
                    url=c['url'], css=CSS, extra='<link rel="stylesheet" href="../lib/leaflet/leaflet.css">\n')]
    p.append(f'<p class="note" style="margin-bottom:4px"><a href="../caminhos-laicos/">Caminhos laicos</a> · {e(c["tema"])}</p>')
    p.append(f'<h2>{e(c["nome"])}</h2>\n<p class="lead">{e(c["lead"])}</p>')
    p.append(f'<div class="card"><p><b>Como funciona.</b> {e(c["como"])} Carimba o passaporte em cada paragem e, no fim, recebe o certificado. Podes fazê-lo aos bocados, em dias diferentes e por qualquer ordem.</p><p><b>O dia certo:</b> {e(c["dia"])}</p></div>')
    p.append(f'<div id="mapa" role="img" aria-label="Mapa do {e(c["nome"])}"></div>\n<p class="note">Traçado aproximado, a pé, calculado no teu navegador com dados © OpenStreetMap (FOSSGIS), só entre os pontos do caminho. As distâncias ainda vão ser confirmadas a pé.</p>')
    n = len(car); pc, pf = car[0][1].split(',')[0], car[-1][1].split(',')[0]
    p.append(f'''<h3 id="passaporte">O teu passaporte</h3>
<p>Em cada carimbo, carrega em «Carimbar aqui»: o telemóvel vê onde estás e compara com o sítio do carimbo <b>no próprio aparelho</b>. A tua posição não é enviada para lado nenhum. Sem GPS, podes carimbar «de palavra»: fica de outra cor e conta na mesma, porque este é um certificado de honra.</p>
<div class="carimbos" id="carimbos"></div>
<p class="estado note" id="estado" aria-live="polite"></p>
<div class="card">
  <p><b>Certificado.</b> Precisas da partida ({e(pc)}), da chegada ({e(pf)}) e de pelo menos {c["minimo"]} dos {n} carimbos. Ou de somar os {km} km em casa (ver abaixo).</p>
  <label for="nome" class="note">O teu nome, como queres que apareça (fica só neste aparelho)</label><br>
  <input id="nome" maxlength="60" autocomplete="name">
  <p style="margin-top:10px"><button id="fazer">Ver o meu certificado</button> <button class="sec" id="guardar" hidden>Guardar imagem</button> <button class="sec" id="apagar">Apagar carimbos</button></p>
  <canvas id="cert" width="1200" height="850" aria-label="Certificado do {e(c["nome"])}"></canvas>
</div>
<h3>As etapas</h3>
<div id="etapas"></div>
<h3 id="casa">Fazer em casa</h3>
<div class="card"><p>Não podes ir já? Anda no teu bairro, no parque ou na passadeira e soma aqui os km de cada dia: avanças no mapa do caminho e, ao acabar cada etapa, abre-se a história dela para leres ou ouvires. Com os {km} km somados, recebes o certificado «feito em casa».</p>
<div class="barra"><i id="casa-barra"></i></div><p id="casa-txt" class="note" aria-live="polite"></p>
<label for="casa-km" class="note">Km que andei hoje</label><br><input id="casa-km" inputmode="decimal" placeholder="ex.: 4,5"> <button id="casa-somar">Somar</button>
<ul id="casa-lista" class="note"></ul></div>
<h3>Antes de ir</h3>
<ul>{"".join(f"<li>{e(a)}</li>" for a in c.get("antes", []))}</ul>
<p class="note">Também te pode interessar: {" · ".join(f'<a href="../{u}">{e(t)}</a>' for u, t in c.get("liga", []))} · <a href="../caminhos-laicos/">todos os caminhos a pé</a>.</p>''')
    p.append(ROD)
    p.append('<script src="../lib/leaflet/leaflet.js"></script>\n<script src="../voz.js"></script>\n<script>window.CAMINHO=' + json.dumps(K, ensure_ascii=False, separators=(',', ':')) + ';</script>\n<script src="../caminhos-laicos/caminho.js"></script>\n<script src="../marca/lema.js"></script>\n</body>\n</html>\n')
    d = os.path.join(RAIZ, c['url']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write('\n'.join(p))
    return {'id': c['id'], 'url': c['url'], 'nome': c['nome'], 'de': c['de'], 'para': c['para'], 'km': km, 'etapas': len(et),
            'tema': c['tema'], 'dia': c['dia'], 'foto': c.get('foto', ''), 'carimbos': [x[0] for x in car], 'minimo': c['minimo']}


HUB_JS = r"""
(function(){'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let EST={};try{EST=JSON.parse(localStorage.getItem('dc_caminhos')||'{}')||{};}catch(e){}
const L=window.CAMINHOS_LAICOS,feitos=L.filter(c=>window.caminhoFeito(c,EST));
$('lista').innerHTML=L.map(c=>{const s=EST[c.id]||{},n=c.carimbos.filter(k=>(s.c||{})[k]).length,f=window.caminhoFeito(c,EST),casa=(s.casa||[]).reduce((a,x)=>a+(+x.km||0),0);
 return `<a class="col" href="../${c.url}/"><b>${esc(c.nome)}</b><small>${esc(c.de)} → ${esc(c.para)} · ${c.km} km, ${c.etapas} etapas</small><small>${esc(c.tema)}</small>${f?'<small><b>Feito ✓</b></small>':(n||casa?`<small>${n} de ${c.carimbos.length} carimbos${casa?' · '+Math.round(casa*10)/10+' km em casa':''}</small>`:'')}</a>`;}).join('');
const NIV=[[1,'Bronze','um caminho'],[2,'Prata','dois caminhos'],[4,'Ouro','quatro caminhos'],[L.length,'Caminhante de Portugal','todos os caminhos']];
$('niveis').innerHTML=NIV.map(([n,t,d])=>`<div class="carimbo${feitos.length>=n?' ok':''}"><span class="sel">${t}</span>${d}${feitos.length>=n?'<br>✓':''}</div>`).join('')+
 window.CAMINHOS_DUPLOS.map(([a,b,t,d])=>{const ok=feitos.some(c=>c.id===a)&&feitos.some(c=>c.id===b);return `<div class="carimbo${ok?' ok':''}"><span class="sel">${esc(t)}</span>${esc(d)}${ok?'<br>✓':''}</div>`;}).join('');
$('nfeitos').textContent=feitos.length?('Já fizeste '+feitos.length+' de '+L.length+' caminhos.'):'Ainda não acabaste nenhum caminho. Cada um conta, feito a pé ou em casa.';
$('dias').innerHTML=L.map(c=>`<li><a href="../${c.url}/">${esc(c.nome)}</a>: ${esc(c.dia)}</li>`).join('');
const b=$('ver');if(b)b.onclick=()=>{
 if(!feitos.length){$('nfeitos').textContent='Acaba primeiro um caminho para teres o certificado da coleção.';return;}
 const cv=$('cert'),g=cv.getContext('2d'),W=cv.width,H=cv.height,nv=NIV.filter(x=>feitos.length>=x[0]).pop();
 g.fillStyle='#f4efe4';g.fillRect(0,0,W,H);g.strokeStyle='#7a2e1f';g.lineWidth=6;g.strokeRect(30,30,W-60,H-60);
 g.fillStyle='#7a2e1f';g.textAlign='center';g.font='600 30px Inter,sans-serif';g.fillText('DE CAMINHO · CAMINHOS LAICOS',W/2,120);
 g.font='600 70px Fraunces,serif';g.fillText(nv[1],W/2,220);g.fillStyle='#23201b';g.font='30px Inter,sans-serif';
 g.fillText(feitos.length+' de '+L.length+' caminhos feitos',W/2,280);
 feitos.forEach((c,i)=>{g.font='26px Inter,sans-serif';g.fillText(c.nome+' · '+c.km+' km',W/2,360+i*40);});
 g.fillStyle='#665e52';g.font='22px Inter,sans-serif';g.fillText('Certificado de honra · decaminho.pt · guardado só no teu aparelho',W/2,H-80);
 cv.style.display='block';$('guardar').hidden=false;};
const gb=$('guardar');if(gb)gb.onclick=()=>{const a=document.createElement('a');a.download='caminhos-laicos.png';a.href=$('cert').toDataURL('image/png');document.body.appendChild(a);a.click();a.remove();};
})();
"""


def main():
    dados = json.load(open(os.path.join(RAIZ, 'ferramentas', 'caminhos_laicos.json'), encoding='utf-8'))
    coords, pags = coords_locais()
    lista = [LIBERDADE] + [pagina(c, coords, pags) for c in dados['caminhos']]
    for x in lista: print(' ', x['url'], x['km'], 'km')
    d = os.path.join(RAIZ, 'caminhos-laicos')
    js = ('// Caminhos laicos: resumo de todos os caminhos. Gerado por ferramentas/caminhos_laicos.py: não editar à mão.\n'
          'window.CAMINHOS_LAICOS=' + json.dumps(lista, ensure_ascii=False, separators=(',', ':')) + ';\n'
          'window.CAMINHOS_DUPLOS=' + json.dumps(DUPLOS, ensure_ascii=False, separators=(',', ':')) + ';\n'
          '// feito = partida, chegada e o mínimo de carimbos; ou os km todos somados em casa\n'
          'window.caminhoFeito=function(c,est){const s=(est||{})[c.id]||{},k=s.c||{},n=c.carimbos.filter(x=>k[x]).length;'
          'const casa=(s.casa||[]).reduce((a,x)=>a+(+x.km||0),0);return !!(k[c.carimbos[0]]&&k[c.carimbos[c.carimbos.length-1]]&&n>=c.minimo)||casa>=c.km;};\n')
    open(os.path.join(d, 'lista.js'), 'w', encoding='utf-8').write(js)
    km = sum(x['km'] for x in lista)
    h = [CAB.format(titulo='Caminhos a pé', desc=f'Caminhos laicos a pé por Portugal: {len(lista)} caminhos, {km} km, com passaporte, carimbos e certificado.', url='caminhos-laicos', css=CSS + '\n.cols{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.col{display:block;border:1px solid var(--line);border-radius:14px;padding:14px;background:var(--card);color:var(--ink);text-decoration:none}.col b{font:600 18px Fraunces,serif;display:block;margin-bottom:4px}.col small{display:block;color:var(--mut);font-size:13px}', extra='')]
    h.append(f'''<h2>Caminhos a pé</h2>
<p class="lead">Como os caminhos de Santiago e de Fátima, mas laicos: {len(lista)} caminhos com um destino que tem sentido, uma história contada etapa a etapa, etapas de um dia e um passaporte com carimbos. Ao todo são cerca de {km} km.</p>
<div class="card"><p><b>Como funciona.</b> Cada caminho tem carimbos que o telemóvel verifica no próprio aparelho (a tua posição não sai dele) e um certificado no fim. Podes fazê-los aos bocados, por qualquer ordem, ou em casa, somando os km que andas no teu bairro. Tudo fica guardado só neste aparelho; podes levá-lo para outro com a cópia do <a href="../passaporte/">passaporte</a>.</p></div>
<p class="note">Os caminhos da República, dos Refugiados, da Terra, de Abril a Sul, da Liberdade e da Resistência fazem parte de <a href="../seculo-xx/">O século XX no caminho</a>, com a linha do tempo, as séries e os passeios na cidade.</p>
<div class="cols" id="lista"></div>
<h3>A tua coleção</h3>
<p id="nfeitos" class="note"></p>
<div class="carimbos" id="niveis"></div>
<p><button id="ver">Ver o certificado da coleção</button> <button class="sec" id="guardar" hidden>Guardar imagem</button></p>
<canvas id="cert" width="1200" height="850" aria-label="Certificado da coleção de caminhos"></canvas>
<h3>O dia certo de cada caminho</h3>
<ul id="dias"></ul>
<p class="note">Inspirado em caminhos de outros países: o passaporte da Muralha de Adriano (Inglaterra), os carimbos por patamares da Harzer Wandernadel (Alemanha), o «Dual Pilgrim» de Santiago e Kumano, a marcha anual do Chemin de la Liberté (Pirenéus) e os desafios virtuais para fazer em casa.</p>''')
    h.append(ROD)
    h.append('<script src="lista.js"></script>\n<script>' + HUB_JS + '</script>\n<script src="../marca/lema.js"></script>\n</body>\n</html>\n')
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write('\n'.join(h))


if __name__ == '__main__':
    main()
