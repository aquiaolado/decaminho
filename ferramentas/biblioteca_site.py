#!/usr/bin/env python3
"""Página «Biblioteca» (24 nov 2026, entrada nova aprovada pelo Paulo): tudo o que há no De Caminho, arrumado em 12 prateleiras
pelo que a pessoa quer fazer (relatorios/mapa-do-site.md, asfeiras docs/decaminho/mapa-do-site.md). Nada fica esquecido:
cada funcionalidade tem aqui o seu lugar. Ao acrescentar uma coisa nova ao site, acrescenta-se aqui também.

Uso: python3 ferramentas/biblioteca_site.py   (grava biblioteca/index.html)
"""
import html, pathlib, re, unicodedata

raiz = pathlib.Path(__file__).resolve().parent.parent
e = html.escape

# (id, título, para quê, [(nome, ligação a partir da raiz do site, o que é)])
ESTANTES = [
    ('ir', 'Ir', 'Vou de A para B ou vou passear.', [
        ('A ida toda, de A a B', '#ir=ab', 'As paragens ao longo do caminho, com o desvio real pela estrada.'),
        ('Na estrada, com GPS', '#ir=gps', 'Avisamos do que vem à frente, em voz alta se quiseres.'),
        ('Companhia de viagem', '#ir=gps', 'Uma coisa de cada vez pelo caminho, com silêncios pelo meio.'),
        ('Rádio do caminho', '#radio', 'As histórias gravadas, umas atrás das outras.'),
        ('O que ver entre A e B', 'caminhos/', 'Idas prontas entre as principais cidades.'),
        ('Roteiros de um dia', 'roteiros/', 'Sítios que os guias de viagem juntam no mesmo dia, pela ordem certa.'),
        ('De comboio', 'estacoes/', 'O que ver a pé desde cada estação de comboio.'),
        ('Estradas, saída a saída', 'estradas/', 'O que vale a pena em cada saída das autoestradas.'),
        ('Caminhos a pé', 'caminhos-laicos/', 'Catorze caminhos com passaporte, carimbos e certificado.'),
        ('Passeios a pé, terra a terra', 'a-pe/', 'Passeios prontos de 1, 2 e 3 horas em cada cidade e vila.'),
        ('Passeios a pé na cidade', 'percurso/#cidade', 'De 1 a 3 horas pelos centros históricos, com GPS e voz.'),
        ('Percursos pedestres', 'percurso/', 'Trilhos com o traçado, o que há pelo caminho e voz, mesmo sem rede.'),
        ('Surpreende-me', '#ir=surp', 'Castelos, igrejas, antas, ou ao acaso.'),
    ]),
    ('perto', 'Perto de ti, agora', 'Estou aqui: o que há?', [
        ('O que há perto de mim', '#ir=pe', 'O que vale estes minutos, a partir de onde estás.'),
        ('Agora perto de ti', '#agora', 'O pôr do sol, o que ainda está aberto, as feiras de hoje.'),
        ('O meu sábado', '#sabado', 'Quanto tempo tens e com quem vais: o dia fica pronto.'),
        ('Este fim de semana', 'fim-de-semana/', 'Feiras, mercados e festas por concelho.'),
        ('Calendário do caminho', 'calendario/', 'Os dias do património e as épocas, mês a mês.'),
        ('Tradições do ano', 'tradicoes/', 'Do Entrudo ao Natal: o que se fazia em cada terra, quando, e onde ainda se faz.'),
    ]),
    ('terras', 'Terras', 'Quero ver uma terra.', [
        ('Terras', 'terras/', 'Os 308 concelhos e as 3 259 freguesias, cada um com a sua montra.'),
        ('Portugal em 100 paragens', 'paragens/', 'A história do país, do distrito ou da tua terra, por ordem do tempo.'),
        ('Viagem às raízes', 'raizes/', 'A terra da família: a igreja, os registos e o que ver perto.'),
        ('Ruas: com história', 'ruas/', 'Quem viveu aqui, o que aconteceu, o que já não existe.'),
        ('Ruas: a tua rua', 'rua/', 'Todas as ruas do país: de onde vem o nome, a rua mais… e o estudo.'),
    ]),
    ('perceber', 'Perceber o que vês', 'O que é aquilo?', [
        ('Ler um monumento', 'ler/', 'Esquemas a cores para ler uma igreja, um castelo, uma ponte…'),
        ('Palavras e santos', 'palavras/', 'As palavras que ajudam a ler os monumentos e as cartas dos santos.'),
        ('Que estilo é isto?', 'estilos/', 'Quatro perguntas com desenhos: românico, gótico, manuelino, barroco…'),
        ('Como era', 'comoera/', 'Como se vivia: a casa, a mesa, um dia na vida, a viagem.'),
        ('Séries de monumentos', 'series/', 'Vilas medievais, castelos da raia, pelourinhos, pontes, moinhos.'),
    ]),
    ('historias', 'Histórias', 'Conta-me.', [
        ('Lendas', 'lendas/', 'As lendas de cada terra, com a fonte.'),
        ('O século XX no caminho', 'seculo-xx/', 'Da República ao 25 de Abril e à Expo 98.'),
        ('Rádio do caminho', '#radio', 'As histórias dos monumentos, contadas em voz alta.'),
    ]),
    ('natureza', 'Natureza e chão', 'Ar livre.', [
        ('Natureza e percursos', 'natureza/', 'Áreas protegidas, cascatas, árvores notáveis, miradouros, praias fluviais.'),
        ('Paisagem e plantas', 'paisagem/', 'O que vês na paisagem em cada região, os habitats, as árvores autóctones e o que está em flor.'),
        ('A terra por baixo', 'terra/', 'Geossítios, grutas, fósseis, vulcões e o chão que pisas.'),
        ('Percursos pedestres', 'percurso/', 'Mais de mil trilhos com o traçado.'),
    ]),
    ('mesa', 'Mesa e terra', 'O que se come e compra aqui.', [
        ('Da terra', 'da-terra/', 'Doces, queijos, enchidos e vinhos de cada terra, com os selos.'),
    ]),
    ('jogar', 'Jogar', 'Apetece-me descobrir.', [
        ('Consegues?', 'consegues/', 'O jogo de perguntas: em casa, no carro, numa paragem, a dois ou em grupo.'),
        ('Jogos do dia', 'dia/', 'Onde é isto?, de concelho em concelho e o monumento do dia.'),
        ('Neste dia', 'neste-dia/', 'O que aconteceu hoje na História de Portugal, a tua terra no tempo e o jogo «Antes ou depois?».'),
        ('Missões de vila', 'missoes/', 'Cinco a oito paragens a pé e um enigma em cada uma.'),
        ('Viagem de ensaio', '#jogar=ensaio', 'Ensaia a ida em casa, sem GPS.'),
        ('Jogos curtos', '#jogar=brincar', 'Partes de um castelo, palavras, para que servia, santos.'),
        ('Jogos dos esquemas', 'ler/#jogos', 'Onde está?, adivinha o estilo, linha do tempo.'),
        ('Quem é este santo?', 'palavras/#jogo', 'O jogo das cartas dos santos.'),
        ('O mapa todo, livre', '#mapa', 'Para explorar à vontade.'),
    ]),
    ('outros', 'Preparar para outros', 'Vou levar alguém.', [
        ('Visita de estudo, hora a hora', 'escolas/', 'Para professores: a visita montada, as folhas para imprimir e o QR para os alunos.'),
        ('Prepara a minha visita', '#jogar=professor', 'Para professores: jogo pronto, QR e ficha para imprimir.'),
        ('Sou aluno', '#jogar=aluno', 'O jogo de um monumento antes de lá ir.'),
        ('Guia em papel', 'guia/', 'As paragens de uma vila ou concelho, para imprimir.'),
        ('Viagem de ensaio', '#jogar=ensaio', 'Percorrer a ida na aula ou com a família.'),
    ]),
    ('caderno', 'O teu caderno', 'O que já fiz. Fica só neste aparelho.', [
        ('O teu caderno', 'caderno/', 'Diário, mapa das tuas terras, selos e guardados, num só ecrã.'),
        ('Diário completo', 'meu/', 'Dentro do caderno: o diário, as tuas terras, favoritos, raros e selos escondidos.'),
        ('Mapa dos teus concelhos', 'descobrir/', 'Dentro do caderno: os concelhos e freguesias que já conheces ganham cor.'),
        ('Coleções e selos', 'passaporte/', 'Dentro do caderno: selos de bronze, prata, ouro e platina.'),
        ('A minha visita', 'palavras/#minhas', 'Palavras, santos e esquemas guardados para levar.'),
        ('Álbum de fotos', 'palavras/#album', 'As tuas fotos, guardadas no aparelho.'),
        ('O teu ano', 'ano/', 'O resumo do teu ano, para guardar ou partilhar.'),
    ]),
    ('ajudar', 'Dar de volta', 'Quero ajudar.', [
        ('Fotografa o que falta', 'fotografar/', 'Sítios sem fotografia perto de ti, para o Wikimedia Commons.'),
        ('Dia de cuidar o património', 'cuidar/', 'Fotografar, confirmar, contar e avisar, no teu concelho.'),
        ('Contribuir com dados', 'contribuir/', 'Câmaras, juntas, museus, associações ou particulares.'),
    ]),
    ('sobre', 'Sobre o site', 'O que faz e o que não faz.', [
        ('Sobre', 'sobre/', 'O que é o De Caminho e de onde vêm os dados.'),
        ('Privacidade', 'privacidade/', 'Sem contas nem anúncios; a tua posição fica no aparelho.'),
        ('Contacto', 'contacto/', 'estamos@decaminho.pt'),
    ]),
]


def main():
    sobre = (raiz / 'sobre' / 'index.html').read_text(encoding='utf-8')
    cab = sobre[:sobre.index('<main>')]
    cab = re.sub(r'<title>[^<]*</title>', '<title>Biblioteca · De Caminho</title>', cab)
    desc = 'Tudo o que há no De Caminho, arrumado pelo que queres fazer: ir, ver o que há perto, terras, histórias, natureza, jogar, preparar para outros e o teu caderno.'
    cab = re.sub(r'(name="description" content=")[^"]*', r'\g<1>' + desc, cab)
    cab = re.sub(r'(property="og:description" content=")[^"]*', r'\g<1>' + desc, cab)
    cab = re.sub(r'(property="og:title" content=")[^"]*', r'\g<1>Biblioteca', cab)
    cab = cab.replace('https://decaminho.pt/sobre/', 'https://decaminho.pt/biblioteca/')
    cab = cab.replace(' aria-current="page">Sobre', '>Sobre')
    pe = sobre[sobre.index('</main>'):]
    css = ('<style>.bib-busca{display:flex;gap:8px;margin:14px 0 6px}.bib-busca input{flex:1;font:inherit;padding:11px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink)}'
           '.bib-idx{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:14px 0 8px}'
           '.bib-idx a{display:block;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);text-decoration:none;min-height:44px;box-sizing:border-box}'
           '.bib-idx a b{display:block}.bib-idx a small{color:var(--mut)}'
           '.bib-est{margin-top:26px;scroll-margin-top:12px}.bib-est h3{margin:0}.bib-est>p{margin:2px 0 8px;color:var(--mut)}'
           '.bib-est ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px}'
           '.bib-est li a{display:block;color:var(--ink);text-decoration:none}.bib-est li a::after{content:"";position:absolute;inset:0}'
           '.bib-est li:hover{border-color:var(--acc)}.bib-est li small{display:block;color:var(--mut);margin-top:3px;font:400 13.5px/1.4 Inter,sans-serif}'
           '.bib-nada{color:var(--mut)}</style>')
    o = [cab.replace('</head>', css + '\n</head>'), '<main>', '<h1 class="pt">Biblioteca</h1>',
         '<p class="lead">Tudo o que há no De Caminho, arrumado pelo que queres fazer. A entrada mostra pouco; aqui está tudo.</p>',
         '<form class="bib-busca" role="search" onsubmit="return false"><label for="bibq" class="sr" style="position:absolute;left:-9999px">Procurar na biblioteca</label>'
         '<input id="bibq" type="search" placeholder="Procurar: lendas, castelos, jogos, a tua terra…" autocomplete="off"></form>',
         '<nav class="bib-idx" aria-label="Prateleiras">' + ''.join(f'<a href="#{i}"><b>{e(t)}</b><small>{e(d)}</small></a>' for i, t, d, _ in ESTANTES) + '</nav>']
    for i, t, d, itens in ESTANTES:
        o.append(f'<section class="bib-est" id="{i}"><h3>{e(t)}</h3><p>{e(d)}</p><ul>' +
                 ''.join(f'<li><a href="../{h}"><b>{e(n)}</b><small>{e(x)}</small></a></li>' for n, h, x in itens) + '</ul></section>')
    # 25 nov 2026 (teste com personas): sinónimos («escola» → visita de estudo), todas as palavras em qualquer ordem
    # e, sem resultados, procura a palavra nos sítios e terras (../#q=)
    o.append('<p class="bib-nada" id="bibnada" hidden>Não há nenhuma página com essa palavra. <a id="bibmapa" href="../#mapa">Procurar nos sítios e nas terras</a>.</p>')
    o.append('<script>(function(){var q=document.getElementById("bibq"),n=document.getElementById("bibnada"),am=document.getElementById("bibmapa");'
             'function s(t){return (t||"").normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase();}'
             'var SIN={escola:"estudo",escolas:"estudo",professor:"estudo",professores:"estudo",alunos:"estudo",turma:"estudo",comboio:"a pe desde cada estacao",estacao:"estacao",criancas:"jogar",crianca:"jogar",miudos:"jogar",familia:"jogar",filhos:"jogar",doces:"doces",comer:"mesa e terra",comida:"mesa e terra",gastronomia:"mesa e terra",trilhos:"percursos",caminhadas:"percursos",caminhar:"percursos",ouvir:"voz",audio:"voz",imprimir:"papel",carro:"estrada",conduzir:"estrada",feiras:"feiras",festas:"feiras",avos:"raizes",genealogia:"raizes",registos:"raizes",antepassados:"raizes",emigrante:"raizes",emigrantes:"raizes",racines:"raizes",roots:"raizes"};'
             'q.addEventListener("input",function(){var v=s(q.value.trim()),tot=0;var w=v.split(/\\s+/).filter(function(x){return x&&!/^(de|da|do|das|dos|e|o|a|em|para)$/.test(x);}).map(function(x){return SIN[x]||x;});'
             'document.querySelectorAll(".bib-est").forEach(function(sec){var k=0;'
             'sec.querySelectorAll("li").forEach(function(li){var t=s(li.textContent+" "+sec.querySelector("h3").textContent);var ok=!w.length||w.every(function(x){return t.indexOf(x)>=0;});li.hidden=!ok;if(ok)k++;});'
             'sec.hidden=!k;tot+=k;});n.hidden=tot>0;am.href="../#q="+encodeURIComponent(q.value.trim());});})();</script>')
    o.append(pe)
    (raiz / 'biblioteca').mkdir(exist_ok=True)
    (raiz / 'biblioteca' / 'index.html').write_text('\n'.join(o), encoding='utf-8')
    print('biblioteca/index.html:', sum(len(x[3]) for x in ESTANTES), 'entradas em', len(ESTANTES), 'prateleiras')


if __name__ == '__main__':
    main()
