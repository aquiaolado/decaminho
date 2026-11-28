#!/usr/bin/env python3
"""«Paisagem e plantas» (28 nov 2026, programa «natureza dos livros»): a página paisagem/ e o que a Companhia diz da vegetação.

Lê da base comum (repositório asfeiras):
  comum/vegetacao_regioes.json   13 regiões e 10 habitats («A Vegetação de Portugal», Imprensa Nacional 2021)
  comum/arvores_autoctones.json  82 árvores autóctones (guia do ICNF, 2020)
  comum/floracao.json            (se existir) o que está em flor em cada mês e região (iNaturalist, contagens)
  comum/lugares_botanica.json    (se existir) sítios de interesse botânico (Imprensa Nacional)
e grava paisagem/index.html e paisagem.js (região de cada concelho e frase da paisagem, para a Companhia e as montras).
Uso: python3 ferramentas/paisagem_site.py ../asfeiras   e depois python3 ferramentas/versao_locais.py
"""
import json, pathlib, sys, datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from paginas_temas import ESTILO, FILTRO, filtro, terra, mapa  # noqa: E402
from paginas_site import pagina, e, norm, raiz  # noqa: E402

P = '../'
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
NREG_FLOR = {'norte': 'Norte', 'centro': 'Centro', 'sul': 'Sul', 'acores': 'Açores', 'madeira': 'Madeira'}

MAIS_ESTILO = '''<style>
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.chips span,.chips a{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:3px 10px;background:var(--bg);color:var(--ink);text-decoration:none}
.fonte{font-size:12.5px;color:var(--mut)}.meses{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.meses button{font:inherit;font-size:14px;border:1px solid var(--line);border-radius:999px;padding:5px 12px;background:var(--card);color:var(--ink);cursor:pointer}
.meses button[aria-pressed=true]{background:var(--acc);color:#fff;border-color:var(--acc)}
.flor{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}.flor div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px;font-size:14px}
.flor img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px;background:var(--line)}.flor i{color:var(--mut);font-size:12.5px}
</style>'''


def ler(asf, nome):
    f = asf / 'comum' / nome
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None


def chips(xs):
    return '<div class="chips">' + ''.join(f'<span>{e(x)}</span>' for x in xs) + '</div>'


def main():
    asf = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras').resolve()
    V = ler(asf, 'vegetacao_regioes.json')
    A = ler(asf, 'arvores_autoctones.json')
    F = ler(asf, 'floracao.json')
    B = ler(asf, 'lugares_botanica.json')
    nomes_arv = {a['cientifico']: a['comum'].split(',')[0] for a in A['arvores']}

    # paisagem.js: para a Companhia (frase ao mudar de região) e para quem precisar da região de um concelho
    regs = V['regioes']
    js = {'r': [[r['id'], r['nome'], r['frase']] for r in regs], 'c': {c: i for i, r in enumerate(regs) for c in r['concelhos']}}
    if F:  # o que está em flor: por região de floração e mês, as 8 espécies mais vistas a florir (nome comum)
        js['f'] = F.get('site', {})
    (raiz / 'paisagem.js').write_text(
        '// «O que vês na paisagem»: a vegetação de cada região (A Vegetação de Portugal, Imprensa Nacional 2021; textos próprios CC BY 4.0). '
        'Gerado por ferramentas/paisagem_site.py a partir de asfeiras comum/vegetacao_regioes.json: não editar à mão.\n'
        'const PAISAGEM = ' + json.dumps(js, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')

    (raiz / 'dados' / 'montras').mkdir(parents=True, exist_ok=True)  # para as montras (ferramentas/montras_site.py)
    (raiz / 'dados' / 'montras' / 'paisagem.json').write_text(json.dumps({'regioes': [{k: r[k] for k in ('id', 'nome', 'texto', 'paisagens', 'quando', 'concelhos')} for r in regs]},
                                                                         ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    corpo = ['<h2>Paisagem e plantas</h2><p class="lead">O que vês da janela e no caminho: a vegetação de cada região, os habitats, '
             'as árvores que são mesmo nossas' + (', o que está em flor em cada mês' if F else '') + (' e os sítios onde as plantas valem a viagem' if B else '') + '.</p>']
    idx = [('regioes', 'Regiões'), ('habitats', 'Habitats'), ('arvores', 'Árvores autóctones')]
    if F and F.get('calendario'): idx.insert(0, ('calendario', 'Quando floresce?'))
    if F: idx.insert(0, ('flor', 'Em flor este mês'))
    if B: idx.insert(1 if F else 0, ('sitios', 'Sítios botânicos'))
    corpo.append('<div class="idx">' + ''.join(f'<a href="#{i}">{e(n)}</a>' for i, n in idx) + '</div>')
    corpo.append(filtro('Procurar uma terra, uma árvore, uma planta…'))

    if F:
        mes = datetime.date.today().month
        corpo.append('<section class="g" id="flor"><h3>Em flor este mês</h3><p class="note">As plantas mais vezes vistas a florir em Portugal neste mês, '
                     'pelas observações de naturalistas no iNaturalist. Escolhe o mês e a região.</p>'
                     '<div class="meses" id="fm">' + ''.join(f'<button data-m="{i + 1}" aria-pressed="{"true" if i + 1 == mes else "false"}">{m[:3]}</button>' for i, m in enumerate(MESES)) + '</div>'
                     '<div class="meses" id="fr">' + ''.join(f'<button data-r="{k}" aria-pressed="{"true" if k == "centro" else "false"}">{n}</button>' for k, n in NREG_FLOR.items()) + '</div>'
                     '<div class="flor" id="fl"></div><p class="fonte">Fotografias e observações: iNaturalist (cada foto com o seu autor e licença CC). Nomes comuns: Guia da Flora de Portugal Continental (Imprensa Nacional) quando existem.</p>'
                     '<script>window.FLOR=' + json.dumps(F['pagina'], ensure_ascii=False, separators=(',', ':')) + ';</script>'
                     '<script>(function(){var m=' + str(mes) + ',r="centro",el=document.getElementById("fl"),E=window.FLOR;'
                     'function d(){var L=(E.m[r]||{})[m]||[];el.innerHTML=L.map(function(i){var s=E.e[i];return "<div data-f>"+(s[3]?"<img loading=lazy alt=\\"\\" src=\\""+s[3]+"\\">":"")+"<b>"+s[0]+"</b><br><i>"+s[1]+"</i>"+(s[2]?"<br><small>"+s[2]+"</small>":"")+(s[4]?"<br><small class=fonte>"+s[4]+"</small>":"")+"</div>";}).join("")||"<p class=note>Sem dados para este mês.</p>";}'
                     'function b(id,k,f){[].forEach.call(document.querySelectorAll("#"+id+" button"),function(x){x.onclick=function(){[].forEach.call(document.querySelectorAll("#"+id+" button"),function(y){y.setAttribute("aria-pressed","false");});x.setAttribute("aria-pressed","true");f(x.dataset[k]);d();};});}'
                     'b("fm","m",function(v){m=+v;});b("fr","r",function(v){r=v;});d();})();</script></section>')

    if B:
        li = []
        for s_ in sorted(B['lugares'], key=lambda x: norm(x['nome'])):
            ep = (' · melhor em ' + ', '.join(MESES[m - 1] for m in s_['epoca'])) if s_.get('epoca') else ''
            nome = f'<a href="{mapa(s_["lat"], s_["lon"], s_["nome"])}">{e(s_["nome"])}</a>' if s_.get('lat') else e(s_['nome'])
            pl = [p['comum'] or p['cientifico'] for p in s_.get('plantas', [])]
            li.append(f'<div class="it" data-f><b>🌿 {nome}</b> <small class="note">{e(", ".join(s_.get("concelhos", [])))}{e(ep)}</small>'
                      f'<p style="margin:6px 0">{e(s_.get("paisagem", ""))}</p>' + (chips(pl[:12]) if pl else '') +
                      (f'<p class="note" style="margin:4px 0">{e(s_["epoca_porque"])}</p>' if s_.get('epoca_porque') else '') +
                      (f'<p class="note" style="margin:4px 0">Acesso: {e(s_["acesso"])}</p>' if s_.get('acesso') else '') +
                      f'<p class="fonte">{e(s_["fonte"])}' + (f' · ponto no mapa: {e(s_["coord_ref"])} (aproximado)' if s_.get('coord_ref') else '') + '</p></div>')
        corpo.append(f'<section class="g" id="sitios"><h3>Sítios de interesse botânico <small class="note">{len(li)}</small></h3>'
                     '<p class="note">Os 50 lugares que os botânicos da coleção «Botânica em Português» escolheram pela flora que guardam. '
                     'O ponto no mapa é o de uma aldeia, serra ou praia de referência, não o contorno do sítio.</p>' + ''.join(li) + '</section>')

    if F and F.get('calendario'):
        corpo.append(f'<section class="g" id="calendario"><h3>Quando floresce? <small class="note">{len(F["calendario"])} plantas</small></h3>'
                     '<p class="note">Escreve o nome de uma planta (ou usa a pesquisa de cima) para saber em que meses é vista a florir em Portugal.</p>'
                     '<div id="cal" class="note">A carregar…</div><script>(function(){var M=["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"],el=document.getElementById("cal"),q=document.getElementById("fq"),D=null;'
                     'function n(s){return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase();}'
                     'function d(){if(!D)return;var v=n(q.value.trim());if(v.length<3){el.textContent="Escreve pelo menos 3 letras na pesquisa de cima.";return;}'
                     'var L=D.filter(function(r){return n(r[0]+" "+r[1]).indexOf(v)>=0;}).slice(0,40);'
                     'el.innerHTML=L.map(function(r){return "<div class=it><b>"+r[0]+"</b> <i>"+r[1]+"</i><br>"+M.map(function(m,i){return r[2].indexOf(i+1)>=0?"<b style=\\"color:var(--acc)\\">"+m+"</b>":"<span style=\\"opacity:.35\\">"+m+"</span>";}).join(" ")+(r[3]?"<br><small>"+r[3]+"</small>":"")+"</div>";}).join("")||"Nenhuma planta com esse nome.";}'
                     'fetch("flores.json").then(function(r){return r.json();}).then(function(j){D=j;d();});if(q)q.addEventListener("input",d);})();</script>'
                     '<p class="fonte">Meses: observações «a florir» no iNaturalist. Nomes e habitat: Guia da Flora e Guia de Bolso da Flora de Portugal Continental (Imprensa Nacional).</p></section>')

    li = []
    for r in regs:
        cs = []
        for c in r['concelhos']:
            t = terra(c)
            cs.append(f'<a href="{P}terras/{t[1]}/">{e(c)}</a>' if t else f'<span>{e(c)}</span>')
        arv = [nomes_arv.get(a, a) for a in r['arvores']]
        li.append(f'<details class="g" id="r-{r["id"]}" data-f><summary>{e(r["nome"])} <small>{len(r["concelhos"])} concelhos</small></summary>'
                  f'<p><b>{e(r["frase"])}</b></p><p>{e(r["texto"])}</p><p class="note">O que se vê: {e(", ".join(r["paisagens"]))}.</p>'
                  f'<p class="note">Árvores da região: {e(", ".join(arv))}.</p><p class="note">Quando: {e(r["quando"])}</p>'
                  f'<div class="chips">{"".join(cs)}</div><p class="fonte">Fonte: {e(r["fonte"])}.</p></details>')
    corpo.append('<section class="g" id="regioes"><h3>O que vês na paisagem, região a região</h3><p class="note">A vegetação muda com a chuva, o frio e a rocha. '
                 'Cada concelho está na região que mais se lhe parece; os limites reais não seguem os concelhos.</p>' + ''.join(li) + '</section>')

    li = [f'<div class="it" data-f><b>{e(h["nome"])}</b><p style="margin:6px 0"><b>{e(h["frase"])}</b></p><p style="margin:6px 0">{e(h["texto"])}</p>'
          f'<p class="fonte">Fonte: {e(h["fonte"])}.</p></div>' for h in V['habitats']]
    corpo.append('<section class="g" id="habitats"><h3>Habitats: o que é aquilo?</h3>' + ''.join(li) + '</section>')

    li = []
    for a in sorted(A['arvores'], key=lambda x: norm(x['comum'])):
        nt = f' · <a href="{P}natureza/#arvore_notavel">{a["notaveis"]} árvore{"s" if a["notaveis"] > 1 else ""} notáve{"is" if a["notaveis"] > 1 else "l"}</a>' if a['notaveis'] else ''
        li.append(f'<div class="it" data-f><b>{e(a["comum"].capitalize())}</b> <i class="note">{e(a["cientifico"])}</i>'
                  + (f'<small class="note"> · folha {e(a["folha"])} · até {a["altura_max_m"]} m{nt}</small>' if a.get('altura_max_m') else f'<small class="note"> · {e(a.get("porte", ""))}{nt}</small>') +
                  f'<p style="margin:6px 0">{e(a["onde"])} {e(a["curiosidade"])}</p></div>')
    exo = ', '.join(sorted(A['exoticas'].values()))
    corpo.append(f'<section class="g" id="arvores"><h3>Árvores autóctones <small class="note">{len(li)}</small></h3>'
                 '<p class="note">As árvores que nasceram cá sem ajuda. Muitas das árvores dos jardins e das árvores notáveis vieram de fora: '
                 f'{e(exo)}.</p>' + ''.join(li) + f'<p class="fonte">Fonte: {e(A["arvores"][0]["fonte"])}; A Vegetação de Portugal (Imprensa Nacional, 2021). Textos próprios (CC BY 4.0).</p></section>')

    d = raiz / 'paisagem'
    d.mkdir(exist_ok=True)
    if F and F.get('calendario'):
        (d / 'flores.json').write_text(json.dumps(F['calendario'], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (d / 'index.html').write_text(pagina(P, 'Paisagem e plantas', 'A vegetação de cada região de Portugal, os habitats, as árvores autóctones e o que está em flor em cada mês.',
                                         ESTILO + MAIS_ESTILO + ''.join(corpo) + FILTRO, 'paisagem/'), encoding='utf-8')
    print('paisagem/', round(len(''.join(corpo)) / 1024), 'KB; paisagem.js', len(js['c']), 'concelhos')


if __name__ == '__main__':
    main()
