#!/usr/bin/env python3
"""Página «O século XX no caminho» (22 nov 2026): seculo-xx/index.html.

Junta numa página o programa do séc. XX: a linha do tempo (acontecimentos «Aqui aconteceu» marcados com
epoca = sec-xx em comum/historias_lugar.json), as séries da família «seculo-xx» (comum/series.json), os caminhos a pé
do século (ferramentas/caminhos_laicos.json) e os passeios temáticos (ferramentas/passeios_temas.json).
Serve na viagem (cada acontecimento abre no mapa e é contado ao passar) e em casa (ler, ouvir, seguir a linha do tempo).
Uso: python3 ferramentas/seculo_xx_site.py ../asfeiras
"""
import json, os, sys, html

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
from caminhos_laicos import CAB, ROD  # noqa: E402

e = lambda s: html.escape(str(s), quote=True)
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
CAMINHOS = ['republica', 'refugiados', 'terra', 'abril-a-sul', 'liberdade', 'resistencia', 'mineiros', 'luz']
CSS = """.tl{list-style:none;padding:0;margin:18px 0;border-left:3px solid var(--acc);}
.tl li{position:relative;padding:0 0 18px 18px}.tl li:before{content:"";position:absolute;left:-9px;top:4px;width:15px;height:15px;border-radius:50%;background:var(--card);border:3px solid var(--acc)}
.tl .d{font:600 14px/1.2 Fraunces,serif;color:var(--acc)}.tl h3{margin:2px 0 4px;font-size:18px}.tl p{margin:4px 0}
.tl .dec{font:600 22px Fraunces,serif;color:var(--mut);padding:6px 0 10px 18px}.tl .dec:before{display:none}
.cols{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}.col{display:block;border:1px solid var(--line);border-radius:14px;padding:14px;background:var(--card);color:var(--ink);text-decoration:none}.col b{font:600 17px Fraunces,serif;display:block;margin-bottom:4px}.col small{display:block;color:var(--mut);font-size:13px}
.ouvir{font:inherit;font-size:13px;border:0;border-radius:999px;padding:4px 10px;background:var(--soft);color:var(--acc);cursor:pointer}"""


def data_txt(d):
    if len(d) == 10:
        return f'{int(d[8:10])} de {MESES[int(d[5:7]) - 1]} de {d[:4]}'
    return d[:4]


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asf = sys.argv[1]
    H = [h for h in json.load(open(os.path.join(asf, 'comum', 'historias_lugar.json'), encoding='utf-8'))['historias']
         if h.get('epoca') == 'sec-xx' and h.get('estado') == 'escrito']
    H.sort(key=lambda h: (h['data'] + '-99-99')[:10])
    S = [s for s in json.load(open(os.path.join(asf, 'comum', 'series.json'), encoding='utf-8'))['series'] if s.get('familia') == 'seculo-xx' and s['membros']]
    C = {c['id']: c for c in json.load(open(os.path.join(RAIZ, 'ferramentas', 'caminhos_laicos.json'), encoding='utf-8'))['caminhos']}
    C['liberdade'] = {'id': 'liberdade', 'url': 'caminho-da-liberdade', 'nome': 'Caminho da Liberdade', 'tema': 'A coluna de Salgueiro Maia, a pé', 'etapas': [0] * 5}
    pt = os.path.join(RAIZ, 'ferramentas', 'passeios_temas.json')
    P = json.load(open(pt, encoding='utf-8'))['passeios'] if os.path.exists(pt) else []

    corpo = [f'''<h2>O século XX no caminho</h2>
<p class="lead">Da queda da monarquia ao 25 de Abril e à Expo 98: o século que fez o Portugal de hoje está em todo o lado, nas barragens, nas escolas primárias, nos bairros, nos cine-teatros, nas prisões que se abriram e nas ruas onde se fez a revolução. Aqui tens a linha do tempo, as séries para seguir pelo país, os caminhos a pé e os passeios na cidade.</p>
<div class="card"><p><b>Na viagem e em casa.</b> Quando passas perto de um destes sítios, o mapa conta-te o que lá aconteceu. Em casa, segue a linha do tempo, ouve as histórias e abre cada sítio no mapa; os caminhos também se fazem em casa, somando os km que andas no teu bairro.</p></div>
<h3>Caminhos a pé</h3><div class="cols">''']
    for cid in CAMINHOS:
        c = C.get(cid)
        if not c: continue
        n = len(c.get('etapas') or [])
        corpo.append(f'<a class="col" href="../{e(c["url"])}/"><b>{e(c["nome"])}</b><small>{e(c.get("tema", ""))}</small><small>{n} etapa{"s" if n != 1 else ""}</small></a>')
    corpo.append('</div>')
    if P:
        corpo.append('<h3>Passeios na cidade</h3><div class="cols">')
        for p in P:
            corpo.append(f'<a class="col" href="../percurso/#pe-{e(p["id"])}"><b>{e(p["n"])}</b><small>{len(p["s"])} paragens · cerca de {p["dur"] // 60 if p["dur"] >= 60 else p["dur"]} {"h" if p["dur"] >= 60 else "min"}</small><small>{e(p["desc"][:110].rsplit(" ", 1)[0])}…</small></a>')
        corpo.append('</div>')
    corpo.append('<h3>Séries para seguir pelo país</h3><div class="cols">')
    for s in S:
        sid = s['id'].replace('serie-', '')
        corpo.append(f'<a class="col" href="../series/{e(sid)}/"><b>{e(s["titulo"])}</b><small>{len(s["membros"])} {e(s["varios"] if len(s["membros"]) != 1 else s["um"])}</small></a>')
    corpo.append('</div>')
    corpo.append(f'<h3>Linha do tempo</h3><p class="note">{len(H)} acontecimentos, com o sítio onde aconteceram.</p><ol class="tl">')
    dec = None
    for i, h in enumerate(H):
        d = int(h['data'][:4]) // 10 * 10
        if d != dec:
            dec = d; corpo.append(f'<li class="dec">{d} a {d + 9}</li>')
        corpo.append(f'<li><span class="d">{e(data_txt(h["data"]))}</span><h3>{e(h["titulo"])}</h3><p>{e(h["texto"])}</p>'
                     f'<p><a href="../#ver={h["lat"]},{h["lon"]}">Ver no mapa</a> · <button class="ouvir" data-i="{i}" type="button">Ouvir</button></p></li>')
    corpo.append('</ol>')
    corpo.append('<p class="note">Textos do De Caminho (CC BY 4.0), com factos gerais e conhecidos. Viste um erro? Escreve-nos pela página <a href="../contacto/">contacto</a>.</p>')
    js = ('const T=' + json.dumps([h['titulo'] + '. ' + data_txt(h['data']) + '. ' + h['texto'] for h in H], ensure_ascii=False) + ';\n'
          "document.querySelectorAll('.ouvir').forEach(b=>b.addEventListener('click',()=>{if(!('speechSynthesis' in window))return;"
          "speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(T[+b.dataset.i]);u.lang='pt-PT';speechSynthesis.speak(u);}));")
    pag = [CAB.format(titulo='O século XX no caminho', desc=f'Da República ao 25 de Abril e à Expo 98: linha do tempo com {len(H)} acontecimentos, {len(S)} séries, caminhos a pé e passeios na cidade.', url='seculo-xx', css=CSS, extra=''),
           '\n'.join(corpo), ROD, '<script>' + js + '</script>\n<script src="../marca/lema.js"></script>\n</body>\n</html>\n']
    os.makedirs(os.path.join(RAIZ, 'seculo-xx'), exist_ok=True)
    open(os.path.join(RAIZ, 'seculo-xx', 'index.html'), 'w', encoding='utf-8').write('\n'.join(pag))
    print(f'seculo-xx/index.html: {len(H)} acontecimentos, {len(S)} séries, {len(P)} passeios')


if __name__ == '__main__':
    main()
