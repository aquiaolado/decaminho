// De Caminho: menu comum a todas as páginas e perfis (17 nov 2026). Bloco 9 (24 nov 2026): século XX, fotografar, Quero ver e levar o caderno.
// Carregado por marca/lema.js, que todas as páginas já incluem. No PC, a entrada (index.html) ganha os perfis
// («Sou viajante, residente, professor…»), os cartões «Para ti» e «Tudo o que há»; o mapa só abre quando é preciso.
// O perfil fica neste aparelho (localStorage dc_perfil); não vai para nenhum servidor.
(function () {
  var me = document.currentScript && document.currentScript.src || '';
  var B = me.replace(/menu\.js(\?.*)?$/, '');           // raiz do site, com / no fim
  var naEntrada = !!document.getElementById('entrada');
  var H = function (h) { return naEntrada ? h : B + h; }; // ligações para a página principal (com #)

  var GRUPOS = [
    { id: 'descobrir', t: 'Descobrir', d: 'Tudo o que fizemos, à vista, sem precisar de mapa.', itens: [
      ['Explorar', 'explorar/', 'O que saiu da entrada, em cinco grupos: na estrada, por aqui, aprender a ver, jogar e para outros.'],
      ['Biblioteca', 'biblioteca/', 'Tudo o que há no site, em 12 prateleiras, com pesquisa.'],
      ['Ler um monumento', 'ler/', '92 esquemas interativos e o esquema do dia.'],
      ['Como era', 'comoera/', '14 esquemas: a casa, a mesa, um dia na vida, o mosteiro, o mapa no tempo…'],
      ['Palavras e santos', 'palavras/', '412 palavras e 60 cartas dos santos com fotos reais.'],
      ['Séries de monumentos', 'series/', 'Vilas medievais, castelos da raia, pontes, moinhos…'],
      ['O século XX no caminho', 'seculo-xx/', 'Da República ao 25 de Abril e à Expo 98: linha do tempo, séries, caminhos e passeios.'],
      ['Neste dia', 'neste-dia/', 'O que aconteceu hoje na História de Portugal, e onde foi.'],
      ['Lendas', 'lendas/', 'As lendas que se contam em cada terra, com a fonte.'],
      ['Ruas com história', 'ruas/', 'Quem viveu aqui, o que aconteceu, o que já não existe.'],
      ['A tua rua', 'rua/', 'Procura a tua rua: de onde vem o nome e o que tem de especial.'],
      ['A terra por baixo', 'terra/', 'Geossítios, grutas, fósseis, vulcões e o chão que pisas.'],
      ['Da terra', 'da-terra/', 'Doces, queijos, enchidos e vinhos de cada terra.'],
      ['Natureza e percursos', 'natureza/', 'Áreas protegidas, percursos, cascatas, árvores notáveis.'],
      ['Percursos pedestres', 'percurso/', 'Mais de mil trilhos com o traçado, o que há pelo caminho e GPS com voz.'],
      ['Passeios a pé na cidade', 'percurso/#cidade', 'Passeios prontos de 1 a 3 horas pelos centros históricos, com GPS e voz.'],
      ['Terras', 'terras/', 'Uma página por concelho, com o que lá há.'],
      ['Portugal em 100 paragens', 'paragens/', 'A história do país, do distrito ou da tua terra, por ordem do tempo.'],
      ['Viagem às raízes', 'raizes/', 'A terra da família: a igreja, os registos e o que ver perto. Também em francês e inglês.'] ] },
    { id: 'ir', t: 'Ir', d: 'Aqui o mapa aparece, porque é preciso.', itens: [
      ['O meu sábado', '#sabado', 'Quanto tempo tens e com quem vais: o dia fica pronto, da manhã ao pôr do sol.'],
      ['Agora perto de ti', '#agora', 'Só hoje, só agora: o pôr do sol, o que ainda está aberto, as feiras.'],
      ['Este fim de semana', 'fim-de-semana/', 'Feiras, mercados e festas perto de ti.'],
      ['A ida toda, de A a B', '#ir=ab', 'Paragens ao longo do caminho, com o desvio real.', 1],
      ['Na estrada, com GPS', '#ir=gps', 'Avisamos do que vem à frente, em voz alta se quiseres.', 1],
      ['Passear e ouvir', '#passear', 'Um toque e anda à vontade: ao passar perto de um sítio, a história aparece e é lida.', 1],
      ['Passeios a pé', '#ir=pe', '1 a 3 horas, em círculo, pelo centro histórico.', 1],
      ['O que ver entre A e B', 'caminhos/', 'Idas prontas entre as principais cidades.'],
      ['Temas por zona', 'zonas/', 'Castelos perto de Lisboa, antas perto de Évora, mosteiros perto do Porto…'],
      ['De comboio', 'estacoes/', 'O que ver a pé desde cada estação, a menos de 20 minutos.'],
      ['Estradas, saída a saída', 'estradas/', 'O que vale a pena em cada saída da A1, A2, A25…'],
      ['Caminhos a pé', 'caminhos-laicos/', 'Catorze caminhos laicos com passaporte: Liberdade, Geira, Linhas de Torres, Raia, Resistência…'],
      ['Surpreende-me', '#ir=surp', 'Castelos, igrejas, antas, ou ao acaso.', 1] ] },
    { id: 'jogar', t: 'Jogar', d: 'Em casa, à secretária, sem GPS.', itens: [
      ['Consegues?', 'consegues/', 'O jogo de perguntas: no carro, em casa, numa paragem, a dois telemóveis ou com um grupo.'],
      ['Jogos do dia', 'dia/', 'Onde é isto?, de concelho em concelho e o monumento do dia, a pé.'],
      ['Missões de vila', 'missoes/', 'Cinco a oito paragens a pé, uma história e um enigma em cada uma.'],
      ['Viagem de ensaio', '#jogar=ensaio', 'Ensaia a ida, compara maneiras de ir, ouve cada sítio.', 1],
      ['Visita de estudo, hora a hora', 'escolas/', 'Para professores: a visita montada em linha do tempo, com jogos, pausas e folhas para imprimir.'],
      ['Jogo para a turma', '#jogar=professor', 'Missões num monumento: jogo pronto, QR e ficha.'],
      ['Sou aluno', '#jogar=aluno', 'O jogo de um monumento antes de lá ir.'],
      ['Jogos curtos', '#jogar=brincar', 'Partes de um castelo, palavras, para que servia, santos.'],
      ['Que estilo é isto?', 'estilos/', 'Quatro perguntas com desenhos: românico, gótico, manuelino, barroco…'],
      ['Jogos dos esquemas', 'ler/#jogos', 'Onde está?, adivinha o estilo, linha do tempo.'],
      ['Quem é este santo?', 'palavras/#jogo', 'O jogo das cartas dos santos.'],
      ['Navegar a brincar', '#mapa', 'O mapa todo, livre, para explorar.', 1] ] },
    { id: 'meu', t: 'O teu caderno', d: 'Fica só neste aparelho.', itens: [
      ['O teu caderno', 'caderno/', 'Diário, mapa das tuas terras, selos e guardados, num só ecrã.'],
      ['Quero ver', 'caderno/#querover', 'Os sítios que guardaste para ir um dia; avisamos quando passares perto.'],
      ['Levar para outro aparelho', 'caderno/#clevar', 'Do telemóvel para o PC e ao contrário, por ligação ou QR, sem contas.'],
      ['O meu caminho', 'meu/', 'O teu diário, as tuas terras, favoritos, raros e selos escondidos.'],
      ['Mapa por descobrir', 'descobrir/', 'Os concelhos e freguesias que já conheces ganham cor.'],
      ['Passaporte e coleções', 'passaporte/', 'Selos de bronze, prata, ouro e platina; o que já viste.'],
      ['A minha visita', 'palavras/#minhas', 'Palavras, santos e esquemas guardados para levar.'],
      ['Álbum de fotos', 'palavras/#album', 'As tuas fotos, guardadas no aparelho.'],
      ['O teu ano', 'ano/', 'O resumo do teu ano no De Caminho, para guardar ou partilhar.'] ] },
    { id: 'mais', t: 'Mais', itens: [
      ['Calendário do caminho', 'calendario/', 'Os dias do património e as épocas, mês a mês.'],
      ['Guia em papel', 'guia/', 'As paragens de uma vila ou concelho, para imprimir.'],
      ['Fotografa o que falta', 'fotografar/', 'Sítios sem fotografia perto de ti: tira uma e publica-a com licença livre.'],
      ['Dia de cuidar o património', 'cuidar/', 'Fotografar, confirmar, contar e avisar, no teu concelho.'],
      ['Falta aqui um sítio', 'correcoes/?falta=1', 'Conheces um sítio que vale a pena parar e não está no mapa? Diz-nos.'],
      ['Subscrever: calendário, RSS e podcast', 'feeds/', 'As feiras da tua terra no calendário do telemóvel e a rádio do caminho como podcast.'],
      ['Contribuir com dados', 'contribuir/', 'Câmaras, juntas, museus, associações ou particulares.'],
      ['Sobre', 'sobre/', 'O que é o De Caminho e de onde vêm os dados.'],
      ['Contacto', 'contacto/', 'estamos@decaminho.pt'],
      ['Privacidade', 'privacidade/', 'Sem registo, sem anúncios; a posição fica no aparelho.'] ] }
  ];

  // perfis: título, texto, ação principal e quatro cartões «Para ti» (índices [grupo, item] ou ligações próprias)
  var PERFIS = [
    { id: 'viajante', n: 'Viajante', h: null, para: [['A ida toda, de A a B', '#ir=ab', 'Diz de onde partes e para onde vais.'], ['O que ver entre A e B', 'caminhos/', 'Idas prontas entre cidades.'], ['Da terra', 'da-terra/', 'Doces e produtos da terra por onde passas.'], ['Na estrada, com GPS', '#ir=gps', 'Avisamos do que vem à frente, em voz alta.']] },
    { id: 'residente', n: 'Residente', h: ['Nem vais reconhecer a tua cidade.', 'O que tens à porta e nunca reparaste: ruas com história, lendas, o que já não existe e o chão que pisas.', 'Escolher a minha terra', 'terras/'],
      para: [['Ruas com história', 'ruas/', 'Quem viveu aqui, o que aconteceu, o que já lá não está.'], ['Lendas da tua terra', 'lendas/', 'As histórias que se contam por aí.'], ['Passeio a pé de 2 horas', '#ir=pe', 'Em círculo, pelo centro, sem repetir o que já viste.'], ['A terra por baixo', 'terra/', 'Pedras, grutas e fósseis perto de ti.']] },
    { id: 'visitar', n: 'Vou visitar', h: ['Prepara a visita antes de lá chegar.', 'Escolhe o monumento ou a terra. Aprende a ler o que vais ver, ensaia a visita e leva a lista no telemóvel.', 'Preparar a visita', '#jogar=visitar'],
      para: [['Ler um monumento', 'ler/', '92 esquemas: igreja, castelo, quinta, praia…'], ['A minha visita', 'palavras/#minhas', 'Guarda palavras, santos e esquemas para levar.'], ['Passeio a pé pronto', '#ir=pe', 'Évora, Guimarães, Tomar e muitas mais.'], ['Séries de monumentos', 'series/', 'O kit da vila medieval, os castelos da raia…']] },
    { id: 'professor', n: 'Professor', h: ['Prepara uma visita de estudo em minutos.', 'Monumento, ano e conceitos: fazemos o jogo, uma ligação e um QR para a turma, e a ficha para imprimir.', 'Preparar a minha visita', '#jogar=professor'],
      para: [['Viagem de ensaio', '#jogar=ensaio', 'Percorre a ida na aula, etapa a etapa.'], ['Ler um monumento', 'ler/', 'Esquemas para projetar e explicar.'], ['Como era', 'comoera/', 'Como se vivia: casa, mesa, sociedade, mapa no tempo.'], ['Palavras do caminho', 'palavras/', '412 palavras com explicação simples.'], ['Jogos dos esquemas', 'ler/#jogos', 'Para a turma jogar em conjunto.']] },
    { id: 'aluno', n: 'Aluno', h: ['Joga com os monumentos.', 'Descobre onde está cada parte, adivinha o santo e junta selos no passaporte.', 'Começar a jogar', '#jogar=aluno'],
      para: [['Onde está?', 'ler/#jogos', 'Encontra a parte certa no esquema.'], ['Quem é este santo?', 'palavras/#jogo', '60 cartas com fotos reais.'], ['Passaporte e selos', 'passaporte/', 'Bronze, prata, ouro e platina.'], ['Viagem de ensaio', '#jogar=ensaio', 'A ida sem sair de casa.']] },
    { id: 'miudos', n: 'Com miúdos', h: ['Idas que não custam aos mais novos.', 'Paragens curtas, perguntas rápidas e histórias para ouvir no carro.', 'Jogar com eles', '#jogar=brincar'],
      para: [['Lendas para ouvir', 'lendas/', 'Mouras encantadas, tesouros e milagres.'], ['Quem é este santo?', 'palavras/#jogo', 'O jogo das cartas.'], ['A terra por baixo', 'terra/', 'Pegadas de dinossauros, grutas e vulcões.'], ['Coleções', 'passaporte/', 'Castelos, pontes, moinhos: junta-os todos.']] }
  ];

  var get = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var set = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var perfil = function () { var p = get('dc_perfil'); return PERFIS.filter(function (x) { return x.id === p; })[0] || PERFIS[0]; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var url = function (h) { return h.charAt(0) === '#' ? H(h) : B + h; };
  var aqui = location.pathname.replace(/index\.html$/, '');

  // ---------- estilos (usam as cores de cada página: --acc, --card, --line…) ----------
  var css = '.dcm{display:flex;flex-wrap:wrap;align-items:center;gap:2px;font-size:14px;flex:1 1 auto;justify-content:flex-end}' +
    '.dcm>details{position:relative}.dcm summary,.dcm>a{list-style:none;cursor:pointer;padding:7px 11px;border-radius:999px;color:var(--ink);text-decoration:none;font-weight:500;white-space:nowrap}' +
    '.dcm summary::-webkit-details-marker{display:none}.dcm summary::after{content:"";display:inline-block;margin-left:6px;width:6px;height:6px;border:solid currentColor;border-width:0 1.5px 1.5px 0;transform:translateY(-3px) rotate(45deg);opacity:.6}' +
    '.dcm summary:hover,.dcm>a:hover,.dcm details[open]>summary{background:var(--soft)}.dcm .cur>summary,.dcm>a.cur{color:var(--acc);font-weight:600}' +
    '.dcm .dd{position:absolute;right:0;top:calc(100% + 6px);z-index:4000;width:min(360px,92vw);background:var(--card);border:1px solid var(--line);border-radius:14px;box-shadow:0 10px 30px rgba(40,25,10,.18);padding:6px}' +
    '.dcm .dd a{display:block;padding:8px 10px;border-radius:10px;text-decoration:none;color:var(--ink)}.dcm .dd a:hover,.dcm .dd a:focus-visible{background:var(--soft)}' +
    '.dcm .dd b{display:block;font-size:14px;font-weight:600}.dcm .dd small{display:block;font-size:12.5px;color:var(--mut);line-height:1.35;margin-top:1px}' +
    '.dcm .dd a[aria-current] b{color:var(--acc)}' +
    '.dcm .sou{display:flex;align-items:center;gap:6px;margin-left:8px;color:var(--mut);font-size:13px}.dcm select{font:500 14px Inter,sans-serif;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 10px}' +
    '.dcm .dmap{margin-left:6px;border:1.5px solid var(--acc);color:var(--acc);font-weight:600}' +
    '.dcm .tudo{display:none}' +
    '.dcm .dtudo{max-height:75vh;overflow:auto}.dcm .dtudo .gt{font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--acc2,var(--acc));padding:10px 10px 2px}' +
    '@media (max-width:760px){.dcm>details:not(.tudo),.dcm>a:not(.dmap),.dcm .sou{display:none}.dcm .tudo{display:block}.dcm .tudo .dd{max-height:75vh;overflow:auto}.dcm .tudo .gt{font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--acc2,var(--acc));padding:10px 10px 2px}}' +
    // entrada no PC: perfis, «Para ti» e «Tudo o que há»
    '.eperf{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:18px 0 0}.eperf>span{font-size:13px;color:var(--mut);margin-right:4px}' +
    '.eperf button{font:500 14px Inter,sans-serif;min-height:38px;padding:0 15px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}' +
    '.eperf button[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:var(--on,#fff);font-weight:600}' +
    '.ephero{padding:40px 0 18px}.ephero h2{font:600 clamp(30px,4.2vw,48px)/1.1 Fraunces,serif;text-transform:none;letter-spacing:-.01em;margin:6px 0 14px;color:var(--ink)}.ephero p{font-size:17px;color:var(--mut);max-width:40em;margin-bottom:22px}' +
    '.ephero .k{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--acc2)}' +
    '.ephero .go{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;border-radius:999px;background:var(--acc);color:var(--on,#fff);text-decoration:none;font-weight:600;font-size:16px}' +
    '.egrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}' +
    '.ecd{display:flex;flex-direction:column;gap:4px;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--card);text-decoration:none;color:var(--ink);min-height:88px}' +
    '.ecd:hover{border-color:var(--acc)}.ecd b{font-size:15.5px}.ecd span{font-size:13.5px;color:var(--mut);line-height:1.4}.ecd i{font-style:normal;font-size:12px;color:var(--acc2)}' +
    '.epara .ecd{border:2px solid var(--acc)}.epara h3,.etudo h3{font:600 22px Fraunces,serif;text-transform:none;letter-spacing:normal;margin:0 0 12px;color:var(--ink)}' +
    '.epara{padding:8px 0 30px}.etudo section{margin:0 0 30px}.etudo .sd{font-size:14px;color:var(--mut);margin:-6px 0 12px}' +
    '@media (min-width:761px){#entrada .ehero.so-tel-hero{display:none}}' +
    '@media (max-width:760px){.eperf,.ephero,.epara,.etudo{display:none!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  // ---------- o menu ----------
  function item(x) {
    var u = url(x[1]), cur = x[1].charAt(0) !== '#' && aqui === (B + x[1]).replace(/^https?:\/\/[^/]+/, '').replace(/#.*$/, '') && !/#/.test(x[1]);
    return '<a href="' + esc(u) + '"' + (cur ? ' aria-current="page"' : '') + '><b>' + esc(x[0]) + '</b><small>' + esc(x[2]) + '</small></a>';
  }
  function menu() {
    // 25 nov 2026 (teste com personas): o mesmo menu em todo o site, igual à barra de baixo do telemóvel:
    // Início · Mapa · Explorar · Caderno, e «Tudo» com os grupos para quem quer ir direto a uma página
    var raiz = B.replace(/^https?:\/\/[^/]+/, ''), h = '';
    [['Início', H('#inicio'), ''], ['Mapa', H('#mapa'), ''], ['Explorar', B + 'explorar/', 'explorar/'], ['Caderno', B + 'caderno/', 'caderno/']].forEach(function (x) {
      var cur = x[2] && aqui.indexOf(raiz + x[2]) === 0;
      h += '<a class="dlk' + (cur ? ' cur' : '') + '" href="' + esc(x[1]) + '"' + (cur ? ' aria-current="page"' : '') + '>' + x[0] + '</a>';
    });
    h += '<details class="mg"><summary>Tudo</summary><div class="dd dtudo">' + GRUPOS.map(function (g) { return '<div class="gt">' + esc(g.t) + '</div>' + g.itens.map(item).join(''); }).join('') + '</div></details>';
    // telemóvel: um só «Menu» com tudo
    h += '<details class="tudo"><summary>Menu</summary><div class="dd">' + GRUPOS.map(function (g) { return '<div class="gt">' + esc(g.t) + '</div>' + g.itens.map(item).join(''); }).join('') + '</div></details>';
    return h;
  }
  function montar(nav) {
    if (!nav) return; nav.className = 'dcm'; nav.setAttribute('aria-label', 'Menu principal'); nav.innerHTML = menu();
    var ds = nav.querySelectorAll('details');
    ds.forEach(function (d) { d.addEventListener('toggle', function () { if (d.open) ds.forEach(function (o) { if (o !== d) o.open = false; }); }); });
    nav.addEventListener('click', function (e) { if (e.target.closest('.dd a')) ds.forEach(function (o) { o.open = false; }); });
  }
  document.addEventListener('click', function (e) { if (!e.target.closest('.dcm')) document.querySelectorAll('.dcm details[open]').forEach(function (d) { d.open = false; }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') document.querySelectorAll('.dcm details[open]').forEach(function (d) { d.open = false; d.querySelector('summary').focus(); }); });

  function escolher(id) {
    set('dc_perfil', id);
    document.querySelectorAll('.dcm select').forEach(function (s) { s.value = id; });
    if (naEntrada) { entrada(); var E = document.getElementById('entrada'); if (E) { E.hidden = false; E.scrollTop = 0; document.documentElement.style.overflow = 'hidden'; } }
    else location.href = B;
  }

  // ---------- entrada no PC ----------
  function cartao(x) { return '<a class="ecd" href="' + esc(url(x[1])) + '"><b>' + esc(x[0]) + '</b><span>' + esc(x[2]) + '</span>' + (x[3] ? '<i>Abre o mapa</i>' : '') + '</a>'; }
  function entrada() {
    var p = perfil(), el;
    if ((el = document.getElementById('eperf'))) el.innerHTML = '<span>Sou</span>' + PERFIS.map(function (x) { return '<button type="button" data-perfil="' + x.id + '" aria-pressed="' + (x.id === p.id) + '">' + esc(x.n) + '</button>'; }).join('');
    var heroV = document.querySelector('#entrada .ehero'), hp = document.getElementById('ephero');
    if (hp && heroV) {
      if (p.h) { hp.innerHTML = '<div class="k">' + esc(p.n) + '</div><h2>' + esc(p.h[0]) + '</h2><p>' + esc(p.h[1]) + '</p><a class="go" href="' + esc(url(p.h[3])) + '">' + esc(p.h[2]) + '</a>'; hp.hidden = false; heroV.classList.add('so-tel-hero'); }
      else { hp.hidden = true; heroV.classList.remove('so-tel-hero'); }
    }
    if ((el = document.getElementById('epara'))) el.innerHTML = '<h3>Para ti, ' + esc(p.n.toLowerCase()) + '</h3><div class="egrid">' + p.para.map(cartao).join('') + '</div>';
    if ((el = document.getElementById('etudo'))) el.innerHTML = GRUPOS.filter(function (g) { return g.id !== 'mais'; }).map(function (g) { return '<section id="e-' + g.id + '"><h3>' + esc(g.t) + '</h3><p class="sd">' + esc(g.d) + '</p><div class="egrid">' + g.itens.map(cartao).join('') + '</div></section>'; }).join('');
  }

  if (naEntrada) {
    // 25 nov 2026: a entrada tem a sua barra simples (Início, Mapa, Explorar, Caderno); o menu comum só onde ainda não há .enav
    var en = document.querySelector('#entrada .etop nav'); if (en && !en.classList.contains('enav')) montar(en);
    entrada();
    document.getElementById('entrada').addEventListener('click', function (e) { var b = e.target.closest('[data-perfil]'); if (b) escolher(b.dataset.perfil); });
    // no mapa: «Início» volta à entrada
    var ini = document.getElementById('inib'); if (ini) ini.onclick = function () { location.hash = '#inicio'; };
  } else {
    montar(document.querySelector('body > header nav'));
    revista();
    barra();
  }

  // ---------- barra em baixo no telemóvel (25 nov 2026): Início, Mapa, Explorar, Caderno, igual em todas as páginas ----------
  function barra() {
    if (document.querySelector('.dcbar') || document.body.dataset.semBarra != null) return;
    var I = { inicio: '<path d="M3.5 11 12 4l8.5 7M5.5 9.5V20h13V9.5M10 20v-5.5h4V20"/>', mapa: '<path d="M3.5 6.5 9 4l6 2.5L20.5 4v13.5L15 20l-6-2.5-5.5 2.5zM9 4v13.5M15 6.5V20"/>',
      explorar: '<circle cx="12" cy="12" r="8.5"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>', caderno: '<path d="M6 3.5h11.5a1 1 0 0 1 1 1v15a1 1 0 0 1-1 1H6a1.5 1.5 0 0 1-1.5-1.5v-14A1.5 1.5 0 0 1 6 3.5zM8.5 3.5v17M11.5 8h4.5M11.5 11h4.5"/>' };
    var raiz = B.replace(/^https?:\/\/[^/]+/, '');
    var L = [['inicio', 'Início', B + '#inicio'], ['mapa', 'Mapa', B + '#mapa'], ['explorar', 'Explorar', B + 'explorar/'], ['caderno', 'Caderno', B + 'caderno/']];
    var nav = document.createElement('nav'); nav.className = 'dcbar'; nav.setAttribute('aria-label', 'Navegação');
    nav.innerHTML = L.map(function (x) {
      var cur = (x[0] === 'explorar' || x[0] === 'caderno') && aqui.indexOf(raiz + x[0] + '/') === 0;
      return '<a href="' + x[2] + '"' + (cur ? ' aria-current="page"' : '') + '><svg viewBox="0 0 24 24" aria-hidden="true">' + I[x[0]] + '</svg>' + x[1] + '</a>';
    }).join('');
    var st = document.createElement('style');
    st.textContent = '.dcbar{display:none}@media (max-width:760px){.dcbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:1500;background:color-mix(in srgb,var(--card) 94%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-top:1px solid var(--line);padding:6px 4px calc(6px + env(safe-area-inset-bottom))}' +
      '.dcbar a{flex:1;display:flex;flex-direction:column;align-items:center;gap:3px;color:var(--mut);font:600 11.5px Inter,sans-serif;text-decoration:none;padding:4px 2px;border-radius:0}.dcbar a[aria-current]{color:var(--acc2);background:none}' +
      '.dcbar svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.dcm .dmap{display:none!important}body{padding-bottom:calc(70px + env(safe-area-inset-bottom))}}';
    document.head.appendChild(st); document.body.appendChild(nav);
  }

  // ---------- estilo «Revista» nas páginas (18 nov 2026) ----------
  // Uma fotografia grande no topo de cada secção (Wikimedia Commons, licenças livres) e as listas de ligações em cartões.
  function revista() {
    var seg = aqui.replace(B.replace(/^https?:\/\/[^/]+/, ''), '').split('/').filter(Boolean);
    var FAIXA = {"ruas": "Castelo de Guimaraes (9).jpg", "terra": "Jazidas com pegadas de dinossáurios terópodes sitas em Vale de Meios e Algar dos Potes 25.jpg", "natureza": "Soajo - Espigueiros.JPG", "percurso": "Almourol 034.jpg", "missoes": "CastillodeMarvao.jpg", "paragens": "P1080406 Ruinas Conimbriga (Condeixa-a-Nova).jpg", "caminho-da-liberdade": "Largo do Carmo - fontana.jpg", "caminhos-laicos": "Almourol 034.jpg", "caminho-da-resistencia": "Largo do Carmo - fontana.jpg", "caminho-das-linhas-de-torres": "Longroiva 02 by-dpc.jpg", "caminho-da-raia": "CastillodeMarvao.jpg", "caminhos": "Alcobaça October 2021-1.jpg", "estradas": "Longroiva 02 by-dpc.jpg", "calendario": "Cromeleque dos Almendres1341.JPG", "raizes": "Igreja Senhor da Cruz Barcelos.jpg", "guia": "Sé Évora.JPG", "series": "CastillodeMarvao.jpg", "lendas": "Almourol 034.jpg", "da-terra": "Obidos April 2009-4b.jpg", "palavras": "1502 legte König Manuel I. den Grundstein für das Hieronymus Kloster in Lissabon. 06.jpg", "terras": "TaviraCastle-CCBY.jpg", "dia": "Evora-RomanTemple.jpg", "passaporte": "Castelo de Guimaraes (9).jpg", "meu": "Coimbra BW 2018-10-06 10-09-56.jpg", "estilos": "Sé Évora.JPG", "sobre": "Casa do Capítulo, Convento de Cristo 81.jpg", "contribuir": "Moinho da Pipa - Barrancos - Portugal (153252008).jpg", "ano": "Sintra - Palacio da Pena (20332995770).jpg", "cuidar": "Pelourinho de Ruivães (1).jpg"};
    var main = document.querySelector('main'); if (!main) return;
    if (seg.length === 1 && FAIXA[seg[0]] && !main.querySelector('.pfaixa')) {
      var f = document.createElement('figure'); f.className = 'pfaixa'; f.setAttribute('aria-hidden', 'true');
      var im = new Image(); im.alt = ''; im.decoding = 'async';
      im.src = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(FAIXA[seg[0]]) + '?width=1600';
      im.onerror = function () { f.remove(); };
      f.appendChild(im); main.insertBefore(f, main.firstChild);
    }
    main.querySelectorAll('ul').forEach(function (u) {
      var lis = u.children; if (lis.length < 2) return;
      for (var i = 0; i < lis.length; i++) { var li = lis[i], a = li.querySelectorAll('a');
        if (li.tagName !== 'LI' || a.length !== 1 || li.firstElementChild !== a[0] || li.textContent.length > 90) return; }
      u.classList.add('lgrade');
    });
  }
  window.DCMENU = { grupos: GRUPOS, perfis: PERFIS, perfil: perfil, escolher: escolher };
})();
