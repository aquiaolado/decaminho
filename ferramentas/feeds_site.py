#!/usr/bin/env python3
"""Subscrever sem conta (24 nov 2026, estratégia de crescimento, bloco 10, propostas R4 a) e podcast da Rádio do caminho).

Gera ficheiros estáticos em feeds/ (nenhum guarda contactos; quem subscreve fica com o endereço no seu telemóvel):
  feeds/concelho/<concelho>.ics   feiras, mercados e festas do concelho, para o calendário do telemóvel. As feiras com regra
                                  (todos os sábados, 2.º domingo, último domingo de agosto…) vão como repetição (RRULE): o
                                  calendário continua certo sem refazer o ficheiro; as datas soltas vão uma a uma.
  feeds/concelho/<concelho>.xml   RSS com o que vale a pena ver no concelho (porquê parar) e as próximas feiras.
  feeds/tema/<tema>.xml           RSS por tema (castelos, mosteiros, antas…), com o porquê parar de cada sítio.
  feeds/podcast/<distrito>.xml    podcast da Rádio do caminho por distrito/região: as histórias gravadas com a voz Raquel
                                  (audio/Q*.mp3), com o texto e a fotografia. Abre em qualquer aplicação de podcasts.
  feeds/index.html                página que explica como subscrever (fica fora do Google: noindex).

    python3 ferramentas/feeds_site.py

Lê só ficheiros do site (locais.js, porque.js, concelhos.js, fim-de-semana/eventos.json, audio/). Correr de novo quando
mudarem (as RRULE não precisam de ser refeitas todas as semanas).
"""
import json, re, sys, html, datetime, shutil, pathlib
from collections import defaultdict
from email.utils import format_datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from paginas_site import raiz, slug, norm, ler, pagina, e, SITE  # noqa: E402

DISTRITOS = {'01': 'Aveiro', '02': 'Beja', '03': 'Braga', '04': 'Bragança', '05': 'Castelo Branco', '06': 'Coimbra', '07': 'Évora', '08': 'Faro',
             '09': 'Guarda', '10': 'Leiria', '11': 'Lisboa', '12': 'Portalegre', '13': 'Porto', '14': 'Santarém', '15': 'Setúbal', '16': 'Viana do Castelo',
             '17': 'Vila Real', '18': 'Viseu', '31': 'Madeira', '32': 'Madeira', '41': 'Açores', '42': 'Açores', '43': 'Açores', '44': 'Açores', '45': 'Açores',
             '46': 'Açores', '47': 'Açores', '48': 'Açores', '49': 'Açores'}
# temas: (slug, nome, expressão no tipo/nome)
TEMAS = [('castelos', 'Castelos e fortalezas', r'castelo|fortaleza|forte\b|cidadela|muralha|torre de menagem|atalaia'),
         ('mosteiros', 'Mosteiros e conventos', r'mosteiro|convento|abadia|cartuxa'),
         ('igrejas', 'Igrejas, sés e santuários', r'igreja|\bse\b|catedral|basilica|santuario|matriz|misericordia'),
         ('capelas', 'Capelas e ermidas', r'capela|ermida'),
         ('antas', 'Antas, menires e cromeleques', r'anta|dolmen|menir|cromeleque|mamoa|megalit'),
         ('romanos', 'Romanos: villas, pontes e cidades', r'roman|villa\b|villae|cidade de|ruinas de|termas|ponte romana|via romana|miliario'),
         ('castros', 'Castros e citânias', r'castro|citania|cividade|povoado fortificado'),
         ('pontes', 'Pontes e aquedutos', r'ponte|aqueduto'),
         ('palacios', 'Palácios, solares e paços', r'palacio|solar|paco\b|casa nobre|quinta'),
         ('pelourinhos', 'Pelourinhos e cruzeiros', r'pelourinho|cruzeiro|padrao'),
         ('moinhos', 'Moinhos, azenhas e ofícios', r'moinho|azenha|lagar|forno|fabrica|mina\b'),
         ('jardins', 'Jardins, matas e parques', r'jardim|mata\b|parque|tapada'),
         ('teatros', 'Teatros, cine-teatros e museus', r'teatro|museu|cine'),
         ('centros-historicos', 'Centros históricos e aldeias', r'centro historico|nucleo|aldeia|bairro|zona historica')]


def tema_de(m):
    t = norm((m['tipo'] or '') + ' ' + m['nome'])
    return [s for s, _, r in TEMAS if re.search(r, t)]


def xml(s):
    return html.escape(str(s or ''), quote=True)


def rss(titulo, ligacao, descricao, itens, podcast=None):
    agora = format_datetime(datetime.datetime.now(datetime.timezone.utc))
    ns = ' xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"' if podcast else ''
    cab = [f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"{ns} xmlns:atom="http://www.w3.org/2005/Atom"><channel>',
           f'<title>{xml(titulo)}</title><link>{xml(ligacao)}</link><description>{xml(descricao)}</description><language>pt-PT</language><lastBuildDate>{agora}</lastBuildDate>']
    if podcast:
        cab.append(f'<atom:link href="{xml(podcast["self"])}" rel="self" type="application/rss+xml"/><itunes:author>De Caminho</itunes:author><itunes:explicit>false</itunes:explicit>'
                   f'<itunes:category text="Society &amp; Culture"><itunes:category text="Places &amp; Travel"/></itunes:category><itunes:image href="{SITE}marca/icone-512.png"/>'
                   f'<image><url>{SITE}marca/icone-512.png</url><title>{xml(titulo)}</title><link>{xml(ligacao)}</link></image>')
    corpo = []
    for it in itens:
        x = [f'<item><title>{xml(it["t"])}</title><link>{xml(it["l"])}</link><guid isPermaLink="false">{xml(it["g"])}</guid><description>{xml(it["d"])}</description>']
        if it.get('data'): x.append(f'<pubDate>{it["data"]}</pubDate>')
        if it.get('mp3'): x.append(f'<enclosure url="{xml(it["mp3"])}" length="{it["len"]}" type="audio/mpeg"/>')
        if it.get('img') and podcast: x.append(f'<itunes:image href="{xml(it["img"])}"/>')
        x.append('</item>'); corpo.append(''.join(x))
    return '\n'.join(cab + corpo + ['</channel></rss>\n'])


DIAS_ICS = ['SU', 'MO', 'TU', 'WE', 'TH', 'FR', 'SA']


def ics_eventos(conc, E, hoje):
    linhas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//De Caminho//Feiras//PT', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
              f'X-WR-CALNAME:Feiras e festas · {conc} (De Caminho)', 'X-WR-TIMEZONE:Europe/Lisbon', 'REFRESH-INTERVAL;VALUE=DURATION:P7D']
    def fold(s):
        k, v = s.split(':', 1)
        if k != 'GEO': v = v.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
        s = k + ':' + v; out = []
        while len(s.encode()) > 70:
            i = 70
            while len(s[:i].encode()) > 70: i -= 1
            out.append(s[:i]); s = ' ' + s[i:]
        return '\r\n'.join(out + [s])
    stamp = hoje.strftime('%Y%m%dT000000Z'); n = 0
    for i, x in enumerate(E):
        nome, grupo, _, la, lo, dias, sem, meses, datas, conf, hor, local = x
        desc = ('Feira ou mercado' if grupo == 'f' else 'Festa') + (f'. {hor.rstrip(".")}' if hor else '') + '.' + ('' if conf else ' Data por confirmar: confirma antes de ir.') + ' Mais: https://decaminho.pt/fim-de-semana/'
        base = [f'SUMMARY:{nome}', f'LOCATION:{(local + ", ") if local else ""}{conc}', f'DESCRIPTION:{desc}', f'GEO:{la};{lo}', 'TRANSP:TRANSPARENT']
        uid = f'{slug(conc)}-{i}@decaminho.pt'
        if dias:  # regra que se repete
            byday = ','.join((f'{w}' if w != -1 else '-1') + DIAS_ICS[d] for d in dias for w in sem) if sem else ','.join(DIAS_ICS[d] for d in dias)
            rr = 'RRULE:FREQ=' + ('MONTHLY' if sem else 'WEEKLY') + f';BYDAY={byday}' + (f';BYMONTH={",".join(map(str, meses))}' if meses else '')
            # primeiro dia a partir de hoje que cumpre a regra
            d0 = hoje
            for k in range(400):
                dd = hoje + datetime.timedelta(days=k); wd = (dd.weekday() + 1) % 7
                if wd not in dias or (meses and dd.month not in meses): continue
                if sem:
                    s_ = (dd.day - 1) // 7 + 1; ult = (dd + datetime.timedelta(days=7)).month != dd.month
                    if s_ not in sem and not (ult and -1 in sem): continue
                d0 = dd; break
            linhas += ['BEGIN:VEVENT', f'UID:{uid}', f'DTSTAMP:{stamp}', f'DTSTART;VALUE=DATE:{d0:%Y%m%d}', f'DTEND;VALUE=DATE:{d0 + datetime.timedelta(days=1):%Y%m%d}', rr] + [fold(b) for b in base] + ['END:VEVENT']; n += 1
        for j, dt in enumerate(datas):
            d0 = datetime.date.fromisoformat(dt)
            linhas += ['BEGIN:VEVENT', f'UID:{uid}-{j}', f'DTSTAMP:{stamp}', f'DTSTART;VALUE=DATE:{d0:%Y%m%d}', f'DTEND;VALUE=DATE:{d0 + datetime.timedelta(days=1):%Y%m%d}'] + [fold(b) for b in base] + ['END:VEVENT']; n += 1
    linhas.append('END:VCALENDAR')
    return '\r\n'.join(linhas) + '\r\n', n


def main():
    R = ler('locais.js', 'd')
    P = ler('porque.js', None); PQ, PN = P.get('q', {}), P.get('n', {})
    C = ler('concelhos.js', None)['c']
    dist_de = {c[0]: DISTRITOS.get(str(c[1])[:2], '') for c in C}
    M = [{'nome': PN.get(r[8]) or r[0], 'lat': r[1], 'lon': r[2], 'tipo': r[3], 'conc': r[4], 'classif': r[5], 'img': r[6], 'qid': r[8]} for r in R]
    shutil.rmtree(raiz / 'feeds' / 'concelho', ignore_errors=True); shutil.rmtree(raiz / 'feeds' / 'tema', ignore_errors=True); shutil.rmtree(raiz / 'feeds' / 'podcast', ignore_errors=True)
    for d in ('concelho', 'tema', 'podcast'): (raiz / 'feeds' / d).mkdir(parents=True, exist_ok=True)
    ponto = lambda m: f'{SITE}#ponto={m["lat"]},{m["lon"]},' + re.sub(r'[^A-Za-z0-9._~-]', lambda c: ''.join(f'%{b:02X}' for b in c.group().encode()), m['nome'])
    foto = lambda m: 'https://commons.wikimedia.org/wiki/Special:FilePath/' + m['img'].replace(' ', '_') + '?width=800' if m['img'] else ''
    com_pq = [m for m in M if m['qid'] and m['qid'] in PQ]
    # --- concelhos: .ics e RSS ---
    try: EV = json.loads((raiz / 'fim-de-semana' / 'eventos.json').read_text(encoding='utf-8'))['e']
    except (OSError, ValueError): EV = []
    por_c = defaultdict(list)
    for x in EV: por_c[x[2]].append(x)
    hoje = datetime.date.today(); n_ics = n_rss = 0; lista_c = []
    concs = sorted({m['conc'] for m in M if m['conc']}, key=norm)
    pq_c = defaultdict(list)
    for m in com_pq: pq_c[m['conc']].append(m)
    for c in concs:
        s = slug(c); tem_ev = bool(por_c.get(c))
        if tem_ev:
            txt, n = ics_eventos(c, por_c[c], hoje)
            (raiz / 'feeds' / 'concelho' / f'{s}.ics').write_text(txt, encoding='utf-8'); n_ics += 1
        itens = []
        for x in sorted(por_c.get(c, []), key=lambda x: (x[8] or ['9'])[0])[:15]:
            quando = ', '.join(x[8][:3]) if x[8] else 'regular'
            itens.append({'t': f'{x[0]} ({quando})', 'l': f'{SITE}fim-de-semana/', 'g': f'ev-{s}-{norm(x[0])[:40]}', 'd': ('Feira ou mercado' if x[1] == 'f' else 'Festa') + (f', {x[10]}' if x[10] else '') + (f', {x[11]}' if x[11] else '') + '.'})
        for m in sorted(pq_c.get(c, []), key=lambda m: (not m['img'], m['nome']))[:40]:
            itens.append({'t': m['nome'], 'l': ponto(m), 'g': m['qid'], 'd': PQ[m['qid']]})
        if not itens: continue
        (raiz / 'feeds' / 'concelho' / f'{s}.xml').write_text(rss(f'{c} · De Caminho', f'{SITE}terras/{s}/', f'O que vale a pena ver em {c}, e as próximas feiras e festas.', itens), encoding='utf-8')
        n_rss += 1; lista_c.append((c, s, tem_ev))
    # --- temas ---
    lista_t = []
    for ts, tn, _ in TEMAS:
        L = sorted((m for m in com_pq if ts in tema_de(m)), key=lambda m: (-('mundial' in norm(m['classif'])) - ('monumento nacional' in norm(m['classif'])), not m['img'], m['nome']))
        if len(L) < 5: continue
        itens = [{'t': f'{m["nome"]} ({m["conc"]})', 'l': ponto(m), 'g': m['qid'], 'd': PQ[m['qid']]} for m in L[:150]]
        (raiz / 'feeds' / 'tema' / f'{ts}.xml').write_text(rss(f'{tn} · De Caminho', SITE, f'{tn} de Portugal: porque vale a pena parar em cada um.', itens), encoding='utf-8')
        lista_t.append((tn, ts, len(L)))
    # --- podcast por distrito ---
    pd = defaultdict(list); base_data = datetime.datetime(2026, 11, 1, 8, 0, tzinfo=datetime.timezone.utc)
    for m in com_pq:
        f = raiz / 'audio' / f'{m["qid"]}.mp3'
        if f.exists() and dist_de.get(m['conc']): pd[dist_de[m['conc']]].append((m, f.stat().st_size))
    lista_p = []
    for dn, L in sorted(pd.items(), key=lambda r: norm(r[0])):
        L.sort(key=lambda r: (-('mundial' in norm(r[0]['classif'])) - ('monumento nacional' in norm(r[0]['classif'])), r[0]['nome']))
        itens = [{'t': f'{m["nome"]}, {m["conc"]}', 'l': ponto(m), 'g': 'audio-' + m['qid'], 'd': PQ[m['qid']], 'mp3': f'{SITE}audio/{m["qid"]}.mp3', 'len': n, 'img': foto(m),
                  'data': format_datetime(base_data - datetime.timedelta(hours=i))} for i, (m, n) in enumerate(L)]
        ds = slug(dn); u = f'{SITE}feeds/podcast/{ds}.xml'
        (raiz / 'feeds' / 'podcast' / f'{ds}.xml').write_text(rss(f'Rádio do caminho · {dn}', f'{SITE}#radio', f'Porque vale a pena parar: as histórias do património de {dn}, em menos de um minuto cada, pela voz do De Caminho.', itens, {'self': u}), encoding='utf-8')
        lista_p.append((dn, ds, len(L)))
    # --- página ---
    corpo = ['<h2>Subscrever: calendário, RSS e podcast</h2>',
             '<p class="lead">Sem conta e sem dares o teu email: copias um endereço para o calendário, para o leitor de notícias ou para a aplicação de podcasts, e as novidades chegam sozinhas. Nós não ficamos a saber quem subscreveu.</p>',
             '<h3>Rádio do caminho, como podcast</h3><p>As histórias de cada sítio, em menos de um minuto, por distrito. Na aplicação de podcasts (Podcasts da Apple, Pocket Casts, AntennaPod…), escolhe «Adicionar por endereço» e cola a ligação.</p><ul>']
    corpo += [f'<li><a href="podcast/{s}.xml">{e(d)}</a> <span class="note">· {n} histórias</span></li>' for d, s, n in lista_p] + ['</ul>']
    corpo += ['<h3>Feiras, mercados e festas no teu calendário</h3><p>No telemóvel: toca na ligação do teu concelho e escolhe «Subscrever». No Google Calendar: «Outros calendários» › «A partir do URL» e cola a ligação. As feiras que se repetem ficam certas sem fazeres nada.</p>',
              '<p><label>Concelho <select id="fc"><option value="">Escolhe…</option>' + ''.join(f'<option value="{s}" data-ics="{1 if t else 0}">{e(c)}</option>' for c, s, t in lista_c) + '</select></label></p><p id="fo" class="note"></p>',
              '<h3>Por tema (RSS)</h3><ul>'] + [f'<li><a href="tema/{s}.xml">{e(t)}</a> <span class="note">· {n} sítios</span></li>' for t, s, n in lista_t] + ['</ul>',
              '<p class="note">Os ficheiros são estáticos: abri-los não guarda nada sobre ti. Contam só nas estatísticas gerais do alojamento (quantos pedidos houve).</p>',
              '<script>(function(){const s=document.getElementById("fc"),o=document.getElementById("fo");s.onchange=()=>{const v=s.value,op=s.selectedOptions[0];if(!v){o.innerHTML="";return;}'
              'const u="https://decaminho.pt/feeds/concelho/"+v;o.innerHTML=(op.dataset.ics==="1"?`<a class="btn" href="webcal://decaminho.pt/feeds/concelho/${v}.ics"><b>Subscrever no calendário</b></a> <a href="concelho/${v}.ics">ficheiro .ics</a> · `:"Ainda não temos feiras deste concelho. ")+`<a href="concelho/${v}.xml">RSS do concelho</a>`;};})();</script>']
    (raiz / 'feeds' / 'index.html').write_text(pagina('../', 'Subscrever: calendário, RSS e podcast', 'As feiras do teu concelho no calendário, o património por tema em RSS e a Rádio do caminho como podcast, sem conta.', '\n'.join(corpo), 'feeds/', indexar=False), encoding='utf-8')
    print(f'Feeds: {n_ics} calendários, {n_rss} RSS de concelho, {len(lista_t)} temas, {len(lista_p)} podcasts ({sum(r[2] for r in lista_p)} episódios).')


if __name__ == '__main__':
    main()
