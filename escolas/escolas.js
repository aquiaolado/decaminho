// Visita de estudo, hora a hora (24 nov 2026, estratégia de crescimento, bloco 7; maqueta aprovada pelo Paulo).
// O professor diz onde, quanto tempo e com que ano; a página monta a visita em linha do tempo (ver → jogo curto → ver →
// pausa → desafio final, nunca mais de 20 min seguidos a ouvir), com importância em 3 níveis, cortes automáticos do «Extra»,
// e as folhas: plano A4, folha do grupo, antes e depois, texto para os pais. Tudo calculado no aparelho; o estado vai
// inteiro na ligação (#v=…), sem contas. Usa RAW (locais.js) e PORQUE (porque.js).
(function(){
  const $ = id => document.getElementById(id);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const nn = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const rad = x => x * Math.PI / 180;
  const dist = (a, b, c, d) => { const x = rad(c - a), y = rad(d - b), h = Math.sin(x/2)**2 + Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2; return 12742000 * Math.asin(Math.sqrt(h)); };
  const M = RAW.d.map((r, i) => ({i, nome: r[0], lat: r[1], lon: r[2], tipo: r[3] || '', conc: r[4] || '', classif: r[5] || '', img: r[6] || '', qid: r[8] || '', sipa: r[13] || '', freg: r[11] || ''}));
  const curto = s => { if(s.length <= 60) return s; const c = s.search(/,| incluindo| compreendendo| constituído| designadamente/); return c > 12 && c < 70 ? s.slice(0, c) : s.slice(0, 57).replace(/\s+\S*$/, '') + '…'; };
  const nomeV = m => (PORQUE.n && m.qid && PORQUE.n[m.qid]) || curto(m.nome.replace(/\s*\(.*?\)\s*/g, ' ').trim());
  const pq = m => (m.qid && PORQUE.q[m.qid]) || (PORQUE.c && PORQUE.c[m.lat + ',' + m.lon]) || '';
  const grp = m => { const c = nn(m.classif); return /mundial|monumento nacional/.test(c) ? 3 : /interesse publico/.test(c) ? 2 : /municipal|valor/.test(c) ? 1.2 : 0.6; };
  const txt = m => nn(m.tipo + ' ' + m.nome);
  const cod = m => /^Q\d+$/.test(m.qid) ? m.qid : (/^\d+$/.test(m.sipa) ? 'S' + m.sipa : 'i' + m.i);

  // ideias-chave por ano e disciplina (Aprendizagens Essenciais da DGE, resumidas) e o que nos sítios as serve
  const IDEIAS = [
    {id:'local', t:'O passado do meio local', anos:[1,2,3,4], d:['em'], re:/./, q:'O que nos conta {s} sobre como se vivia aqui antigamente?'},
    {id:'patr', t:'Monumentos e património da nossa terra', anos:[2,3,4], d:['em','ev'], re:/igreja|castelo|pelourinho|ponte|capela|fonte|chafariz|casa|solar|cruzeiro/, q:'Porque é que {s} é património e deve ser cuidado?'},
    {id:'simb', t:'Os símbolos da terra (pelourinho, brasões, câmara)', anos:[3,4,5], d:['em','hgp'], re:/pelourinho|camara|pacos do concelho|brasao|tribunal|cadeia/, q:'Como se sabia que esta terra era uma vila com poder próprio?'},
    {id:'romanos', t:'Os romanos na Península Ibérica', anos:[5,7], d:['hgp','h'], re:/roman|villa|via |marco miliario|ponte romana|termas|forum|templo|cividade|citania|castro/, q:'Que marcas deixaram os romanos em {s}?'},
    {id:'reino', t:'A formação do reino de Portugal', anos:[5], d:['hgp'], re:/castelo|torre|muralha|romanic|se\b|mosteiro|guimaraes|sao mamede/, q:'Que papel teve {s} na formação de Portugal?'},
    {id:'castelo', t:'O castelo e a defesa', anos:[3,4,5,7], d:['em','hgp','h'], re:/castelo|torre|muralha|fortaleza|forte\b|cerca|alcacova|porta da vila/, q:'Como se defendia {s} de um ataque?'},
    {id:'vila', t:'A vida numa vila medieval', anos:[4,5,7], d:['em','hgp','h'], re:/pelourinho|rua|largo|muralha|casa|igreja matriz|misericordia|judiaria|cerca/, q:'Como seria um dia de feira nesta vila, há 700 anos?'},
    {id:'fe', t:'A religião na Idade Média: igrejas e mosteiros', anos:[5,7], d:['hgp','h','ev'], re:/mosteiro|convento|igreja|se\b|capela|ermida|romanic|gotic/, q:'Porque é que a igreja e o mosteiro eram o centro da vida das pessoas?'},
    {id:'desc', t:'Os Descobrimentos e o manuelino', anos:[5,8], d:['hgp','h','ev'], re:/manuelin|jeronimos|belem|padrao|torre de belem|navega|descobr|feitoria/, q:'Onde se vê, em {s}, o tempo dos Descobrimentos?'},
    {id:'barroco', t:'O Portugal do século XVIII: barroco e ouro do Brasil', anos:[6,8], d:['hgp','h','ev'], re:/barroc|palacio|solar|\btalha|azulejo|mafra|pombalin|chafariz|aqueduto/, q:'O que mostra {s} sobre a riqueza do século XVIII?'},
    {id:'xix', t:'O liberalismo e o século XIX', anos:[6,8], d:['hgp','h'], re:/teatro|estacao|mercado|liceu|cemiterio|fabrica|coreto|jardim publico|palacete/, q:'O que mudou na vida das pessoas no século XIX, olhando para {s}?'},
    {id:'xx', t:'A República, o Estado Novo e o 25 de Abril', anos:[6,9], d:['hgp','h'], re:/republica|estado novo|escola primaria|bairro|monumento aos mortos|25 de abril|liberdade/, q:'Que memória do século XX guarda {s}?'},
    {id:'pre', t:'A Pré-história: antas, menires e gravuras', anos:[5,7], d:['hgp','h'], re:/anta|dolmen|menir|cromeleque|gravura|arte rupestre|mamoa|castro|necropole/, q:'Para que serviria {s}, há milhares de anos?'},
    {id:'arte', t:'Arcos, colunas e portais: ler a arquitetura', anos:[5,6,7,8,9,10], d:['ev','h'], re:/igreja|se\b|mosteiro|convento|portal|capela|palacio/, q:'Que formas se repetem em {s} e o que nos dizem da época?'},
    {id:'desenho', t:'Desenho de observação', anos:[1,2,3,4,5,6,7,8,9,10], d:['ev'], re:/./, q:'Que pormenor de {s} escolhes para desenhar, e porquê?'},
    {id:'pais', t:'A paisagem e a ocupação do território', anos:[3,4,5,7,10], d:['em','hgp','g'], re:/miradouro|castelo|ponte|moinho|aqueduto|levada|salinas|porto/, q:'Porque é que as pessoas escolheram este sítio para viver?'},
    {id:'lendas', t:'Lendas e tradições da terra', anos:[1,2,3,4,5,6], d:['pt','em'], re:/./, q:'Que história se conta sobre {s}?'}
  ];
  const VER = [
    [/castelo|fortaleza|forte\b/, ['A torre de menagem, a mais alta', 'As ameias no alto das muralhas', 'A porta e como se defendia']],
    [/muralha|cerca|porta da vila/, ['As ameias e o caminho de ronda', 'Uma porta da vila', 'As torres ao longo do muro']],
    [/se\b|catedral|mosteiro|convento/, ['A fachada e o portal principal', 'As torres e os sinos', 'Uma janela grande (rosácea ou janelas altas)']],
    [/igreja|matriz|santuario|misericordia/, ['O portal: o que está esculpido à volta', 'A torre sineira', 'As janelas e para onde está virada a porta']],
    [/capela|ermida/, ['A porta e o que está por cima dela', 'O sino ou a sineira', 'O adro à volta']],
    [/pelourinho/, ['Os degraus da base', 'A coluna', 'O remate no topo (esfera, gaiola, brasão)']],
    [/cruzeiro|cruz\b/, ['A cruz e o que está esculpido nela', 'A coluna', 'Onde está e porquê (cruzamento, adro)']],
    [/ponte/, ['Os arcos: quantos e de que forma', 'Os talhamares, que cortam a água', 'O piso e a largura: quem passava aqui']],
    [/aqueduto/, ['Os arcos e a altura', 'Para onde ia a água', 'As pedras e como encaixam']],
    [/fonte|chafariz/, ['Por onde sai a água', 'Os brasões ou datas', 'O tanque e para que servia']],
    [/anta|dolmen|mamoa/, ['As pedras de pé (esteios)', 'A laje de cima (chapéu)', 'Para onde está virada a entrada']],
    [/menir|cromeleque/, ['A forma e a altura das pedras', 'Gravuras ou marcas na pedra', 'Para onde estão alinhadas']],
    [/castro|citania|cividade|villa|ruinas|roman/, ['As bases das casas: redondas ou quadradas?', 'As ruas ou caminhos entre elas', 'Onde ficava a defesa']],
    [/palacio|paco|solar|casa|palacete/, ['O brasão na fachada', 'As janelas e as varandas', 'As chaminés e os telhados']],
    [/torre/, ['A altura e as janelas estreitas', 'A porta, muitas vezes alta', 'O remate no topo']],
    [/moinho/, ['A forma do moinho', 'As velas ou a roda', 'Porque está neste sítio (vento ou água)']],
    [/teatro|estacao|mercado|edificio/, ['A fachada e a data', 'Os materiais: ferro, vidro, azulejo', 'Para que servia e se ainda serve']]
  ];
  const verDe = m => { const t = txt(m); for(const [r, v] of VER) if(r.test(t)) return v.slice(); return ['O que te parece mais antigo', 'De que materiais é feito', 'Uma data, um brasão ou uma inscrição']; };
  const minDe = m => { const t = txt(m); return /castelo|mosteiro|convento|se\b|catedral|palacio|castro|citania|ruinas|muralha/.test(t) ? 15 : /igreja|matriz|ponte|aqueduto|santuario|anta|dolmen/.test(t) ? 10 : /capela|pelourinho|cruzeiro|fonte|chafariz|alminhas|padrao|marco|menir/.test(t) ? 5 : 8; };
  const frases = s => { const R = []; for(const x of String(s || '').split(/(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÀÇ«])/)){ if(R.length && /\b(D|S|Sto|Sta|Sr|Dr|N|St|séc|sécs|n\.º)\.$/.test(R[R.length - 1])) R[R.length - 1] += ' ' + x; else if(x.trim()) R.push(x.trim()); } return R; };
  const comArtigo = s => /^(castelo|mosteiro|convento|pal[aá]cio|pa[cç]o|pelourinho|aqueduto|santu[aá]rio|templo|forte|solar|largo|centro)\b/i.test(s) ? 'o ' + s : /^(igreja|s[eé]\b|torre|ponte|capela|muralha|vila|cidade|casa|fonte|anta|citânia|cidadela|rua|praça|ermida)/i.test(s) ? 'a ' + s : /^(ru[ií]nas|muralhas|termas)/i.test(s) ? 'as ' + s : s;
  const JOGOS = [
    {n:'Jogo: caça ao pormenor', min:8, como: m => 'Cada grupo encontra em ' + nomeV(m) + ' as três coisas da folha e desenha uma.', regra:'Ganha quem as encontrar e souber dizer para que servia cada uma.'},
    {n:'Jogo: «Quem sou eu?»', min:5, como: m => 'Um aluno faz de alguém ligado a este sítio (' + nomeV(m) + '); os colegas fazem 5 perguntas de sim ou não.', regra:'Só valem perguntas sobre o que ouviram agora.'},
    {n:'Jogo: contar com os passos', min:6, como: () => 'Medir em passos o largo ou a fachada e comparar com o pátio da escola.', regra:'Cada grupo escreve o número e quem deu os passos.'},
    {n:'Jogo: para onde está virada a porta?', min:4, como: () => 'Com o Sol ou uma bússola, descobrir para onde está virada a porta e porquê.', regra:'Dica: as igrejas antigas viram-se quase sempre para nascente.'},
    {n:'Jogo: desenha o que vês em 3 minutos', min:5, como: m => 'Cada aluno desenha uma parte de ' + nomeV(m) + ' em 3 minutos; o grupo junta os desenhos.', regra:'Não vale apagar.'},
    {n:'Jogo: três perguntas rápidas', min:5, como: () => 'O professor faz três perguntas sobre o que acabaram de ver; os grupos respondem num papel.', regra:'Um ponto por resposta certa.'}
  ];

  // ---- passo 1 ----
  const CLASSICAS = ['Castelo de Guimarães', 'Mosteiro da Batalha', 'Ruínas de Conímbriga', 'Mosteiro dos Jerónimos', 'Óbidos', 'Convento de Cristo', 'Palácio Nacional de Mafra', 'Évora', 'Sintra', 'Castelo de Santa Maria da Feira'];
  const CONCS = [...new Set(M.map(m => m.conc).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'pt'));
  $('sug').innerHTML = CLASSICAS.concat(CONCS).map(x => `<option value="${esc(x)}">`).join('');
  let centro = null, todas = false;
  function procurar(q){
    const k = nn(q).trim(); if(!k) return null;
    const conc = CONCS.find(c => nn(c) === k);
    const exato = M.filter(m => nn(m.nome) === k || nn(nomeV(m)) === k).sort((a, b) => grp(b) - grp(a))[0];
    if(exato) return {m: exato, t: nomeV(exato)};
    if(conc){ const m = M.filter(x => x.conc === conc).sort((a, b) => (grp(b) + (pq(b) ? .5 : 0)) - (grp(a) + (pq(a) ? .5 : 0)))[0]; return m ? {m, t: conc} : null; }
    const p = k.split(/\s+/); const m = M.filter(x => p.every(w => nn(x.nome + ' ' + x.conc).includes(w))).sort((a, b) => grp(b) - grp(a))[0];
    return m ? {m, t: nomeV(m)} : null;
  }
  function candidatos(c, raio){
    raio = raio || 900;
    const DENTRO = /tumulo|lapide|retabulo|pintura|orgao|sepultura|jacente|cadeiral|azulejos d[ao] interior|jardim botanico|centro cultural|museu/;
    const O = M.filter(m => Math.abs(m.lat - c.lat) < raio / 75000 && Math.abs(m.lon - c.lon) < raio / 56000 && dist(c.lat, c.lon, m.lat, m.lon) <= raio && (m === c || !DENTRO.test(txt(m))))
      .map(m => ({m, sc: grp(m) + (pq(m) ? .6 : 0) - dist(c.lat, c.lon, m.lat, m.lon) / 900 + (m === c ? 5 : 0)}))
      .sort((a, b) => b.sc - a.sc).map(x => x.m);
    const C = []; for(const m of O){ if(C.length >= 10) break; if(C.some(x => dist(x.lat, x.lon, m.lat, m.lon) < 60)) continue; C.push(m); } // o mesmo sítio duas vezes (Jerónimos e Mosteiro de Belém)
    if(!C.includes(c)) C.unshift(c);
    if(C.length < 4 && raio < 1600) return candidatos(c, 1600); // poucos sítios perto (Conímbriga): alarga a 20 min a pé
    // ordem do passeio: o vizinho mais perto, a partir do sítio principal
    const R = [c], resto = C.filter(m => m !== c);
    while(resto.length){ const u = R[R.length - 1]; resto.sort((a, b) => dist(u.lat, u.lon, a.lat, a.lon) - dist(u.lat, u.lon, b.lat, b.lon)); R.push(resto.shift()); }
    return R;
  }
  let SEL = new Set();
  function ideiasPara(){
    const ano = +$('q-ano').value, disc = $('q-disc').value, S = centro ? candidatos(centro.m) : [];
    const geral = i => i.re.source === '.';
    return IDEIAS.map(i => ({i, n: (geral(i) ? 0 : S.filter(m => i.re.test(txt(m))).length + (centro && i.re.test(txt(centro.m)) ? 4 : 0) + (centro && i.re.test(nn(centro.m.nome + ' ' + centro.t).replace(/^(mosteiro|igreja|castelo) /, '')) ? 4 : 0)) + (i.anos.includes(ano) ? 3 : 0) + (i.d.includes(disc) ? 2 : 0) - (geral(i) ? 1 : 0)}))
      .filter(x => geral(x.i) ? x.i.d.includes(disc) : (x.i.anos.includes(ano) || x.i.d.includes(disc))).sort((a, b) => b.n - a.n).map(x => x.i);
  }
  function pintaIdeias(reset){
    const L = ideiasPara();
    // 25 nov 2026: primeiro as ideias que o próprio sítio mostra (antes a Batalha, gótica, saía com «barroco»)
    if(reset){ const doSitio = centro ? L.filter(i => i.re.source !== '.' && i.re.test(nn(centro.m.nome + " " + centro.t))) : [];
      SEL = new Set(doSitio.slice(0, 2).concat(L.filter(i => !doSitio.includes(i))).slice(0, 3).map(i => i.id)); }
    const ver = todas ? L : L.slice(0, 5).concat(L.filter(i => SEL.has(i.id) && L.indexOf(i) >= 5));
    $('ideias').innerHTML = ver.map(i => `<button type="button" class="chip" data-i="${i.id}" aria-pressed="${SEL.has(i.id)}">${esc(i.t)}</button>`).join('');
    $('mais-ideias').hidden = todas || L.length <= 5;
    $('ideias-m').textContent = centro ? 'Sugeridas pelo programa do ' + $('q-ano').selectedOptions[0].textContent + ' para ' + centro.t + '. Não é preciso mexer.' : 'Escolhe primeiro o sítio: as ideias vêm do programa desse ano e do que lá há.';
  }
  $('ideias').onclick = e => { const b = e.target.closest('[data-i]'); if(!b) return; const id = b.dataset.i;
    if(SEL.has(id)) SEL.delete(id); else { if(SEL.size >= 4) return; SEL.add(id); } b.setAttribute('aria-pressed', SEL.has(id)); };
  $('mais-ideias').onclick = () => { todas = true; pintaIdeias(false); };
  function escolheSitio(){ centro = procurar($('q-sitio').value);
    $('q-ok').textContent = centro ? 'Vamos a ' + centro.t + ': ' + candidatos(centro.m).length + ' sítios vistos de fora a pé, perto uns dos outros.' : ($('q-sitio').value.trim() ? 'Não encontrei. Escreve o nome do monumento ou do concelho.' : '');
    pintaIdeias(true); }
  $('q-sitio').onchange = escolheSitio;
  $('q-ano').onchange = $('q-disc').onchange = () => pintaIdeias(true);

  // ---- passo 2: montar ----
  const toMin = t => { const [a, b] = String(t || '10:00').split(':').map(Number); return a * 60 + (b || 0); };
  const hhmm = m => String(Math.floor(m / 60)).padStart(2, '0') + 'h' + String(m % 60).padStart(2, '0');
  const IMP = {3:'★★★ Imprescindível', 2:'★★ Se houver tempo', 1:'★ Extra'}, KIND = {ver:'Ver', jogo:'Jogo', pausa:'Pausa'};
  let plan = [], tem = 150, extra = 0;
  function pergunta(){ const i = ideiasPara().find(x => SEL.has(x.id)) || IDEIAS[0]; return i.q.replace(/(em |de |sobre )?\{s\}/, (x, p) => { const n = centro ? comArtigo(centro.t) : 'este sítio'; return p ? (p === 'em ' ? n.replace(/^o /, 'no ').replace(/^a /, 'na ').replace(/^as /, 'nas ').replace(/^(?!n[oa]s? )/, 'em ') : p === 'de ' ? n.replace(/^o /, 'do ').replace(/^a /, 'da ').replace(/^as /, 'das ').replace(/^(?!d[oa]s? )/, 'de ') : 'sobre ' + n) : n; }).replace(/^(\S+ \S+ )(o|a|as) /, '$1$2 ').replace(/^./, c => c.toUpperCase()); }
  function montar(sobre){
    if(!centro) escolheSitio(); if(!centro){ $('q-sitio').focus(); return false; }
    tem = Math.max(30, toMin($('q-fim').value) - toMin($('q-ini').value));
    const S = candidatos(centro.m), mob = $('q-mob').value === '1', I = IDEIAS.filter(i => SEL.has(i.id));
    const ord = S.slice().sort((a, b) => (grp(b) + (pq(b) ? .5 : 0)) - (grp(a) + (pq(a) ? .5 : 0)));
    const nivel = m => m === centro.m ? 3 : ord.indexOf(m) < 3 ? 3 : ord.indexOf(m) < 6 ? 2 : 1;
    plan = [{id:'c', k:'ver', imp:3, min:5, walk:0, n:'Chegada: a pergunta da visita', ver:[$('q-bus').value ? 'Junto ao autocarro (' + $('q-bus').value + ')' : 'Junto ao autocarro, antes de começar'], dizer:['«' + pergunta() + ' No fim, cada grupo vai responder em três frases.»']}];
    let ant = null, seguido = 5, jn = 0, pausa = tem < 90, gasto = 5;
    for(const m of S){
      const w = ant ? Math.max(1, Math.ceil(dist(ant.lat, ant.lon, m.lat, m.lon) * 1.35 / 42)) : 2;
      const id = I.find(i => i.re.source !== '.' && i.re.test(txt(m)));
      let imp = nivel(m); if(id && imp === 1) imp = 2; if(!id && I.length && imp === 2 && m !== centro.m) imp = 1;
      const v = verDe(m); if(mob && /castelo|muralha|castro|citania|miradouro|torre/.test(txt(m))) v.push('Confirmar o acesso: pode haver escadas ou piso irregular');
      const f = frases(pq(m)).slice(0, 3); if(!f.length) f.push(nomeV(m) + ': ' + m.classif.toLowerCase() + '.');
      const min = minDe(m);
      if(!pausa && gasto + w + min > tem * .45){ plan.push({id:'l', k:'pausa', imp:3, min:15, walk:0, n:'Lanche e casa de banho', ver:['Procurar sombra ou abrigo perto (confirmar no local)'], dizer:[]}); gasto += 15; pausa = true; seguido = 0; }
      if(ant && seguido + min > 20){ const J = JOGOS[jn++ % JOGOS.length]; plan.push({id:'j' + jn, k:'jogo', imp:3, min:J.min, walk:0, n:J.n, ver:[J.como(centro.m)], dizer:[J.regra]}); gasto += J.min; seguido = 0; } // 25 nov 2026: o jogo fala do sítio principal (o anterior podia ficar de fora)
      plan.push({id:'s' + cod(m), k:'ver', imp, min, walk:w, n:nomeV(m) + ', por fora', ver:v, dizer:f, m, ideia: id ? id.t : ''});
      gasto += w + min; seguido += min; ant = m;
    }
    plan.push({id:'f', k:'jogo', imp:3, min:10, walk:3, n:'Desafio final, de volta ao autocarro', ver:['Cada grupo responde à pergunta da chegada em 3 frases e escolhe a sua foto do dia'], dizer:['Os outros grupos votam a melhor explicação.']});
    cortar(); if(sobre) aplicar(sobre);
    return true;
  }
  const total = () => plan.filter(p => !p.off).reduce((s, p) => s + p.min + p.walk, 0);
  function cortar(){ for(const lvl of [1, 2]) for(let i = plan.length - 1; i >= 0 && total() > tem; i--) if(plan[i].imp === lvl && !plan[i].off && plan[i].k !== 'pausa') plan[i].off = true; }
  function ritmo(){ let run = 0, max = 0; for(const p of plan){ if(p.off) continue; if(p.k === 'ver'){ run += p.min; max = Math.max(max, run); } else run = 0; } return max; }
  function pinta(){
    let t = toMin($('q-ini').value), h = '';
    plan.forEach((p, i) => {
      if(p.walk && !p.off){ h += `<div class="it walk"><div></div><div class="r"></div><div class="c">a pé, ${p.walk} min (ritmo de turma)</div></div>`; t += p.walk; }
      h += `<div class="it ${p.k}${p.off ? ' off' : ''}"><div class="h">${p.off ? 'fora' : hhmm(t)}</div><div class="r"></div><div class="c"><div class="box">
        <div class="top"><span><span class="kind">${KIND[p.k]} · ${p.min} min</span><br><strong>${esc(p.n)}</strong>${p.ideia ? `<br><span class="m">${esc(p.ideia)}</span>` : ''}</span>
        ${p.k === 'pausa' ? '' : `<button type="button" class="imp i${p.imp}" data-a="imp" data-x="${i}" title="Mudar importância">${IMP[p.imp]}</button>`}</div>
        ${p.off ? '<p class="m" style="margin:6px 0 0">Ficou de fora para caber no tempo. Toca em «Voltar a pôr» se quiseres.</p>' : `<div class="det">
          ${p.ver.length ? `<div><div class="lab">${p.k === 'ver' ? 'O que ver' : 'Como se faz'}</div><ul>${p.ver.map(v => `<li>${esc(v)}</li>`).join('')}</ul></div>` : ''}
          ${p.dizer.length ? `<div><div class="lab">${p.k === 'ver' ? 'O que dizer' : 'Regra'}</div><ul>${p.dizer.map(v => `<li>${esc(v)}</li>`).join('')}</ul></div>` : ''}</div>`}
        <div class="ctrls">${p.off ? `<button type="button" data-a="on" data-x="${i}">Voltar a pôr</button>` : `<button type="button" data-a="menos" data-x="${i}">− 5 min</button><button type="button" data-a="mais" data-x="${i}">+ 5 min</button>${p.imp < 3 || p.k === 'pausa' ? `<button type="button" data-a="off" data-x="${i}">Tirar</button>` : ''}${p.k === 'ver' ? `<button type="button" data-a="ouvir" data-x="${i}">▶ Ouvir</button>` : ''}`}</div>
      </div></div></div>`;
      if(!p.off) t += p.min;
    });
    $('tl').innerHTML = h;
    const u = total(), r = ritmo(), seg = k => plan.filter(p => !p.off && p.k === k).reduce((s, p) => s + p.min, 0), walk = plan.filter(p => !p.off).reduce((s, p) => s + p.walk, 0), sc = Math.max(u, tem);
    $('b-usado').textContent = u; $('b-tem').textContent = tem;
    $('meter').innerHTML = [['ver', 'var(--ver)'], ['jogo', 'var(--jogo)'], ['pausa', 'var(--pausa)']].map(([k, c]) => `<i style="width:${seg(k) / sc * 100}%;background:${c}" title="${KIND[k]}"></i>`).join('') + `<i style="width:${walk / sc * 100}%;background:#0003" title="A pé"></i>`;
    $('b-ritmo').textContent = `Ver ${seg('ver')} · Jogos ${seg('jogo')} · Pausa ${seg('pausa')} · A pé ${walk}`;
    const offN = plan.filter(p => p.off).length; let msg = '';
    if(u > tem) msg += `<div class="alert">Passa ${u - tem} min do tempo. Tira uma paragem «Se houver tempo» ou encurta outra.</div>`;
    if(r > 20) msg += `<div class="alert">Há ${r} min seguidos a ver e a ouvir. Põe um jogo curto ou uma pausa pelo meio para não perder a turma.</div>`;
    if(!msg) msg = `<div class="okmsg">Cabe no tempo, com ${tem - u} min de folga${offN ? `; ${offN} ${offN > 1 ? 'coisas ficaram' : 'coisa ficou'} de fora` : ''}. Nunca mais de 20 min seguidos a ouvir.</div>`;
    $('b-msg').innerHTML = msg; guardar();
  }
  $('tl').onclick = e => { const b = e.target.closest('[data-a]'); if(!b) return; const p = plan[+b.dataset.x], a = b.dataset.a;
    if(a === 'imp') p.imp = p.imp === 1 ? 3 : p.imp - 1;
    if(a === 'menos') p.min = Math.max(3, p.min - 5); if(a === 'mais') p.min += 5;
    if(a === 'off') p.off = true; if(a === 'on') p.off = false;
    if(a === 'ouvir'){ falar(p.n + '. ' + p.dizer.join(' ')); return; }
    p.mexido = 1; pinta(); };
  function falar(t){ const s = window.speechSynthesis; if(!s) return; s.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'pt-PT'; const v = s.getVoices().find(v => /pt-PT|pt_PT/.test(v.lang)); if(v) u.voice = v; s.speak(u); }
  $('add-jogo').onclick = () => $('rep').classList.toggle('on');
  $('rep').innerHTML = JOGOS.map((r, i) => `<button type="button" class="chip" data-r="${i}">${esc(r.n)} · ${r.min} min</button>`).join('');
  function juntaJogo(i){ const J = JOGOS[i], m = (plan.filter(p => p.m).pop() || {}).m || centro.m; plan.splice(plan.length - 1, 0, {id:'x' + (++extra) + '.' + i, k:'jogo', imp:2, min:J.min, walk:0, n:J.n, ver:[J.como(m)], dizer:[J.regra]}); }
  $('rep').onclick = e => { const b = e.target.closest('[data-r]'); if(!b) return; juntaJogo(+b.dataset.r); $('rep').classList.remove('on'); pinta(); };

  // ---- estado na ligação (#v=), sem contas ----
  function estado(){ return {s:$('q-sitio').value, b:$('q-bus').value, i:$('q-ini').value, f:$('q-fim').value, a:$('q-ano').value, d:$('q-disc').value, n:$('q-n').value, mob:$('q-mob').value, id:[...SEL],
    x:plan.filter(p => /^x/.test(p.id)).map(p => +p.id.split('.')[1]), o:plan.filter(p => p.mexido).map(p => [p.id, p.imp, p.min, p.off ? 1 : 0])}; }
  function guardar(){ try{ history.replaceState(null, '', '#v=' + encodeURIComponent(JSON.stringify(estado()))); }catch(e){} }
  function aplicar(E){ (E.x || []).forEach(juntaJogo); const O = new Map((E.o || []).map(r => [r[0], r]));
    plan.forEach(p => { const r = O.get(p.id); if(r){ p.imp = r[1]; p.min = r[2]; p.off = !!r[3]; p.mexido = 1; } }); }
  function lerLigacao(){ const h = location.hash.match(/^#v=(.+)$/); if(!h) return null; try{ return JSON.parse(decodeURIComponent(h[1])); }catch(e){ return null; } }

  // ---- passo 3: as folhas ----
  function saidas(){
    let t = toMin($('q-ini').value); const L = [];
    plan.forEach(p => { if(p.off) return; t += p.walk; L.push({h:hhmm(t), p}); t += p.min; });
    const jogos = L.filter(x => x.p.k === 'jogo'), ideias = IDEIAS.filter(i => SEL.has(i.id)).map(i => i.t), ano = $('q-ano').selectedOptions[0].textContent, onde = centro.t;
    const sitios = L.filter(x => x.p.m), principal = sitios[0] ? sitios[0].p : null;
    $('out').innerHTML = `
    <div class="sheet"><h4>Plano do professor</h4><p class="m">${esc(onde)} · ${esc(ano)}, ${esc($('q-disc').selectedOptions[0].textContent)} · ${esc($('q-n').value)} alunos · ${esc($('q-ini').value)}–${esc($('q-fim').value)}</p>
      <p><b>Ideias-chave:</b> ${esc(ideias.join('; ') || '—')}</p><p><b>Pergunta do dia:</b> ${esc(pergunta())}</p>
      <ol>${L.map(x => `<li><b>${x.h}</b> ${esc(x.p.n)}${x.p.k === 'ver' && x.p.m ? ` <span class="m">(${IMP[x.p.imp].split(' ')[0]})</span>` : ''}</li>`).join('')}</ol>
      <p class="m">Autocarro: ${esc($('q-bus').value || 'a combinar')}. Confirme no local casas de banho, sombra ou abrigo, e o acesso${$('q-mob').value === '1' ? ' para o aluno com mobilidade reduzida' : ''}. Se forem entrar nalgum sítio, confirme a marcação de grupos no site oficial.</p></div>
    <div class="sheet"><h4>Folha do grupo</h4><p class="m">Nomes: ______________________________</p>
      <p><b>A pergunta do dia:</b> ${esc(pergunta())}</p>
      ${principal ? `<p><b>Encontra em ${esc(principal.m ? nomeV(principal.m) : '')}:</b></p><ol>${principal.ver.slice(0, 3).map(v => `<li>${esc(v)} ☐</li>`).join('')}</ol>` : ''}
      <p><b>Os jogos:</b></p><ol>${jogos.map(x => `<li>${esc(x.p.n.replace('Jogo: ', ''))}: ${esc(x.p.ver[0] || '')}</li>`).join('')}</ol>
      <p><b>Desenha aqui uma parte e escreve o nome:</b></p><div style="height:90px;border:1px dashed #0003;border-radius:6px"></div>
      <p style="margin-top:10px"><b>A nossa resposta, em 3 frases:</b><br>1. ____________________<br>2. ____________________<br>3. ____________________</p></div>
    <div class="sheet"><h4>Antes de ir (10 min na sala)</h4><ol><li>Mostrar no mapa onde fica ${esc(onde)} e o caminho do autocarro.</li><li>Ouvir a história curta de ${esc(principal && principal.m ? nomeV(principal.m) : onde)} (2 min, no De Caminho).</li><li>Lançar a pergunta do dia e formar os grupos.</li></ol>
      <h4 style="margin-top:12px">Depois (na sala)</h4><ol><li>Cada grupo apresenta a resposta em 3 frases.</li><li>Postal da visita com a foto escolhida.</li><li>Ficha de síntese: as ${ideias.length || 2} ideias-chave com um exemplo visto na visita.</li></ol></div>
    <div class="sheet"><h4>Texto para os pais</h4><p>No dia __ de ______, a turma do ${esc(ano)} vai a ${esc(onde)}, das ${esc($('q-ini').value)} às ${esc($('q-fim').value)}. A visita é feita a pé, no exterior dos monumentos, e liga-se ao que estamos a estudar${ideias.length ? ': ' + esc(ideias.slice(0, 2).join(' e ').toLowerCase()) : ''}. Os alunos devem levar lanche, água, calçado confortável e roupa para a chuva.</p></div>`;
    $('url').value = location.href;
  }
  $('levar').onclick = () => { const b = $('levarb'); b.hidden = !b.hidden; if(!b.hidden){ $('url').value = location.href; $('qr').innerHTML = ''; if(window.QRCode) new QRCode($('qr'), {text: location.href, width: 180, height: 180, correctLevel: QRCode.CorrectLevel.L}); } };
  $('url').onfocus = e => e.target.select();

  function go(s){
    if(s > 1 && !plan.length && !montar()) s = 1;
    [1, 2, 3].forEach(n => { $('p' + n).hidden = n !== s; $('s' + n).setAttribute('aria-current', n === s); });
    if(s === 2) pinta(); if(s === 3){ guardar(); saidas(); }
    if(centro) $('tit').textContent = centro.t + ' com o ' + $('q-ano').selectedOptions[0].textContent;
    window.scrollTo(0, 0);
  }
  document.querySelector('.steps').onclick = e => { const b = e.target.closest('[data-s]'); if(b) go(+b.dataset.s); };
  $('montar').onclick = () => { if(montar()){ try{ navigator.sendBeacon && location.protocol === 'https:' && navigator.sendBeacon('../contar.php?e=escola'); }catch(e){} go(2); } };
  $('ir3').onclick = () => go(3);

  const E = lerLigacao();
  if(E){ $('q-sitio').value = E.s || ''; $('q-bus').value = E.b || ''; $('q-ini').value = E.i || '10:00'; $('q-fim').value = E.f || '12:30'; $('q-ano').value = E.a || '5'; $('q-disc').value = E.d || 'hgp'; $('q-n').value = E.n || 24; $('q-mob').value = E.mob || '0';
    centro = procurar(E.s); SEL = new Set(E.id || []); pintaIdeias(false); if(montar(E)) go(2); else go(1); }
  else { const q = new URLSearchParams(location.search).get('sitio'); if(q){ $('q-sitio').value = q; escolheSitio(); } else pintaIdeias(false); go(1); }
})();
