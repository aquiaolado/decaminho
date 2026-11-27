// «Consegues?» — o jogo de perguntas do De Caminho (26 nov 2026, pedido do Paulo; proposta em relatorios/jogo-perguntas-proposta.md).
// O nome vem do latim «consequi»: seguir com, seguir juntos até alcançar.
// Regras do Paulo para os jogos: sem esforço, com pistas, nada que castigue, curtos, sair «com boa onda».
// Regras deste jogo: rondas de 5 perguntas sobre sítios reais; ninguém perde pontos (sementes 1 a 3); cada um ao seu nível
// na mesma ronda; dificuldade que se ajusta (alvo: acertar mais ou menos 3 em 4); em grupo, juntos contra o caminho por defeito;
// sem fé nem devoção (o património da Igreja entra como património). A posição nunca sai do telemóvel.
// Modos: casa, carro (voz, rádio, ouvir a resposta), paragem («Desafio deste sítio»), pergunta do dia, dois telemóveis
// (código partilhado, sem rede) e salas ao vivo (sala.php: casal, turmas, guias, grupos).
(function(){
'use strict';
const B = CONSEGUES, C = B.c, L = B.l;
const PQ = (typeof PORQUE !== 'undefined' && PORQUE.q) || {};
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const rad = x => x * Math.PI / 180;
const dist = (a, b, c, d) => { const x = rad(c - a), y = rad(d - b), h = Math.sin(x/2)**2 + Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2; return 12742 * Math.asin(Math.sqrt(h)); };
const rumo = (a, b, c, d) => { const y = Math.sin(rad(d-b))*Math.cos(rad(c)), x = Math.cos(rad(a))*Math.sin(rad(c)) - Math.sin(rad(a))*Math.cos(rad(c))*Math.cos(rad(d-b)); return (Math.atan2(y, x)*180/Math.PI + 360) % 360; };
const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
const kmTxt = d => d < 1 ? Math.round(d*1000) + ' m' : Math.round(d) + ' km';

// ---------- sorte com semente (a mesma semente dá as mesmas perguntas em todos os telemóveis) ----------
function mulberry(a){ return function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hashStr(s){ let h = 2166136261; for(let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
const pick = (R, a) => a[Math.floor(R() * a.length)];
function baralhar(R, a){ a = a.slice(); for(let i = a.length - 1; i > 0; i--){ const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const hoje = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0'); };

// ---------- constantes ----------
const RUMOS = [
  ['Pedras', 'como se construiu', '#7a2e1f', 'M4 20h16M6 20V9l6-5 6 5v11M10 20v-5h4v5'],
  ['Gente', 'quem fez, quem viveu', '#b4532a', 'M12 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM5 20c0-4 3-6 7-6s7 2 7 6'],
  ['Tempo', 'quando foi', '#a8701f', 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2'],
  ['Lendas e tradições', 'lendas, festas, costumes', '#5b4a8a', 'M5 19c3-1 4-4 4-8a3 3 0 0 1 6 0c0 4 1 7 4 8M9 11h6'],
  ['Terra', 'paisagem e sabores', '#2f6b3f', 'M3 19l6-9 4 5 3-3 5 7zM16 7a2 2 0 1 0 0-4 2 2 0 0 0 0 4'],
  ['Palavras', 'nomes, ruas, palavras antigas', '#2b5f7a', 'M5 5h14v10H9l-4 4zM8 9h8M8 12h5']
];
const NIVEIS = [['Miúdo', '6 a 9 anos', 2, .22], ['Explorador', '10 a 14 anos', 3, .42], ['Viajante', 'adultos', 3, .58], ['Sabichão', 'quem quer desafio', 4, .78]];
const EPOCAS = [['Antes de Portugal', -5000, 1142], ['Idade Média', 1143, 1499], ['Descobrimentos e Império', 1500, 1799], ['Século XIX', 1800, 1909], ['Século XX e hoje', 1910, 2100]];
const GRAUS = [[0, 'Caminhante'], [60, 'Viajante'], [200, 'Cronista'], [500, 'Guardião'], [1200, 'Sábio da estrada']];
const BOM = ['Isso mesmo!', 'Consegues, pois!', 'Boa!', 'Certíssimo.', 'Em cheio!'];
const QUASE = ['Quase! Era', 'Não foi desta: era', 'Esta era difícil. Era', 'Ficas a saber: era'];
const ROMANOS = ['', 'I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI'];
const seculoDe = a => a <= 0 ? 0 : Math.min(21, Math.floor((a - 1) / 100) + 1);
const seculoTxt = s => s <= 0 ? 'Antes de Cristo' : 'Século ' + ROMANOS[s];

// ---------- o que fica no telemóvel ----------
const KEY = 'dc_consegues';
let P = (() => { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch(e){ return null; } })() || {};
P = Object.assign({sem: 0, jog: [{n: 'Eu', nv: 2, r: .58}], di: {}, pt: 0, car: [], err: [], dia: {}, rondas: 0, viagens: 0, noites: 0, voz: 0, vozAviso: 0, juntos: 1}, P);
const guardar = () => { try { localStorage.setItem(KEY, JSON.stringify(P)); } catch(e){} };
const grau = () => GRAUS.filter(g => P.sem >= g[0]).pop()[1];

// ---------- ajudas aos geradores ----------
const lugar = i => L[i];
const nomeL = i => L[i][0];
const concL = i => C[L[i][1]][0];
const doD = d => { const n = B.d[d]; return n === 'Açores' ? 'dos Açores' : n === 'Madeira' ? 'da Madeira' : 'do distrito ' + (n === 'Porto' ? 'do Porto' : n === 'Guarda' ? 'da Guarda' : 'de ' + n); };
const distritoDe = ci => ci >= 0 ? C[ci][1] : -1;
const temNome = (texto, nome) => norm(texto).includes(norm(nome));
function poolLocais(ctx){
  if(ctx._pool) return ctx._pool;
  let a;
  if(ctx.perto && ctx.perto.length) a = ctx.perto.slice();
  else {
    const fmin = [4, 3, 2, 1][ctx.nv] || 2, ep = ctx.ep >= 0 ? EPOCAS[ctx.ep] : null;
    a = [];
    for(let i = 0; i < L.length; i++){
      const l = L[i];
      if(l[5] < fmin) continue;
      if(ctx.ci >= 0 && l[1] !== ctx.ci) continue;
      if(ctx.di >= 0 && C[l[1]][1] !== ctx.di) continue;
      if(ep && !(l[3] && l[3] >= ep[1] && l[3] <= ep[2])) continue;
      a.push(i);
    }
    if(a.length < 12 && (ctx.ci >= 0 || ep)){ // terra pequena ou época vazia: alarga ao distrito
      const di = ctx.ci >= 0 ? C[ctx.ci][1] : ctx.di;
      for(let i = 0; i < L.length; i++) if(L[i][5] >= 2 && (di < 0 || C[L[i][1]][1] === di) && !a.includes(i)) a.push(i);
    }
  }
  return ctx._pool = a;
}
const concDentro = ctx => { if(ctx._cd) return ctx._cd; if(ctx.perto && ctx.perto.length) return ctx._cd = [...new Set(ctx.perto.map(i => L[i][1]))]; const r = []; C.forEach((c, i) => { if((ctx.ci < 0 || i === ctx.ci) && (ctx.di < 0 || c[1] === ctx.di)) r.push(i); }); return ctx._cd = r; };
function concErradas(R, ci, n, dificil){
  const c = C[ci];
  let cand = C.map((x, i) => i).filter(i => i !== ci);
  if(dificil){
    const mesmo = cand.filter(i => C[i][1] === c[1]);
    cand = mesmo.length >= n ? mesmo : cand.sort((a, b) => dist(c[2], c[3], C[a][2], C[a][3]) - dist(c[2], c[3], C[b][2], C[b][3])).slice(0, 12);
  } else cand = cand.filter(i => C[i][1] !== c[1]);
  return baralhar(R, cand).slice(0, n).map(i => C[i][0]);
}
function erradasDe(R, lista, certa, n, chave){
  const vistos = new Set([norm(chave ? chave(certa) : certa)]), r = [];
  for(const x of baralhar(R, lista)){ const k = norm(chave ? chave(x) : x); if(vistos.has(k)) continue; vistos.add(k); r.push(x); if(r.length >= n) break; }
  return r;
}
const tirarAno = (txt, ano) => String(txt).replace(new RegExp('\\b' + Math.abs(ano) + '\\b', 'g'), '…');
const porDentro = (txt, ci) => String(txt).replace(/…/g, ci >= 0 ? C[ci][0] : '…');
const explicar = i => PQ[L[i][8]] || '';
const posL = (q, i) => { q.lat = L[i][6]; q.lon = L[i][7]; q.ci = L[i][1]; q.li = i; return q; };

// ---------- os geradores de perguntas ----------
// Cada um devolve {t: tipo, ru: rumo, dif: 0..1, txt, cor (certa), err (erradas), exp (explicação)} ou null.
// Tipos: escolhe, ad (antes ou depois), perto (número), onde (mapa), vl (verdade ou lenda), diz, conta, olha.
const G = {
  seculo(R, ctx){
    const pool = poolLocais(ctx).filter(i => L[i][3]); if(!pool.length) return null;
    const i = pick(R, pool), l = L[i], s = seculoDe(l[3]);
    const viz = ctx.nv >= 3 ? [-1, 1, -2, 2] : [-2, 2, -4, 3, 4];
    const err = baralhar(R, viz).map(d => s + d).filter(x => x >= 1 && x <= 21 && x !== s).slice(0, 3).map(seculoTxt);
    const exp = (l[4] ? `${l[0]} é de ${l[3]}.` : `${l[0]} é do ${seculoTxt(s).toLowerCase()}.`) + ' ' + explicar(i);
    return posL({t: 'escolhe', ru: 0, dif: .32 + (6 - l[5]) * .07, txt: `De que século é «${l[0]}»?`, sujeito: l[0], cor: seculoTxt(s), err, exp, k: 'sec' + i}, i);
  },
  maisAntigo(R, ctx){
    const pool = poolLocais(ctx).filter(i => L[i][3] && L[i][4]); if(pool.length < 4) return null;
    const a = pick(R, pool), gapMin = [200, 100, 50, 15][ctx.nv];
    const outros = pool.filter(j => j !== a && Math.abs(L[j][3] - L[a][3]) >= gapMin); if(!outros.length) return null;
    const b = pick(R, outros), velho = L[a][3] < L[b][3] ? a : b, novo = velho === a ? b : a, gap = Math.abs(L[a][3] - L[b][3]);
    return posL({t: 'ad', ru: 2, dif: Math.max(.15, .8 - gap / 400), txt: 'Qual é o mais antigo?', cor: L[velho][0], err: [L[novo][0]],
      exp: `${L[velho][0]} é de ${L[velho][3]}; ${L[novo][0]} é de ${L[novo][3]}. ${explicar(velho)}`, k: 'ma' + a + '-' + b}, velho);
  },
  antesDepois(R, ctx){
    const ep = ctx.ep >= 0 ? EPOCAS[ctx.ep] : null;
    const pool = ep ? B.e.filter(e => e[0] >= ep[1] && e[0] <= ep[2]) : B.e;
    if(pool.length < 4) return null;
    const a = pick(R, pool), gapMin = [120, 50, 20, 4][ctx.nv];
    let b = null; for(let t = 0; t < 30 && !b; t++){ const c = pick(R, pool); if(c !== a && Math.abs(c[0] - a[0]) >= gapMin) b = c; }
    if(!b) return null;
    const [p, s] = a[0] < b[0] ? [a, b] : [b, a];
    return {t: 'ad', ru: 2, dif: Math.max(.15, .85 - Math.abs(a[0] - b[0]) / 250), txt: 'O que aconteceu primeiro?', cor: tirarAno(p[1], p[0]), err: [tirarAno(s[1], s[0])],
      exp: `Primeiro, em ${p[0]}: ${p[1]} Depois, em ${s[0]}: ${s[1]}`, k: 'ad' + B.e.indexOf(a) + '-' + B.e.indexOf(b)};
  },
  anoPerto(R, ctx){
    if(ctx.nv < 1) return null;
    const ep = ctx.ep >= 0 ? EPOCAS[ctx.ep] : null;
    const pool = B.e.filter(e => e[0] > 0 && String(e[1]).includes(String(e[0])) && (!ep || (e[0] >= ep[1] && e[0] <= ep[2])));
    if(!pool.length) return null;
    const e = pick(R, pool), tol = [40, 25, 12, 5][ctx.nv];
    return {t: 'perto', ru: 2, dif: .55 + ctx.nv * .05, txt: `Em que ano? «${tirarAno(e[1], e[0])}»`, num: e[0], min: Math.max(1, e[0] - 300), max: Math.min(2026, e[0] + 300), tol, un: '',
      exp: `Foi em ${e[0]}. ${e[1]}`, k: 'ap' + B.e.indexOf(e)};
  },
  ondeFica(R, ctx){
    const pool = poolLocais(ctx).filter(i => ctx.nv === 0 || !temNome(L[i][0], concL(i))); if(!pool.length) return null;
    const i = pick(R, pool), dif = ctx.nv >= 2;
    return posL({t: 'escolhe', ru: 4, dif: .25 + (6 - L[i][5]) * .07 + (dif ? .15 : 0), txt: `Onde fica «${L[i][0]}»?`, sujeito: L[i][0], cor: concL(i), err: concErradas(R, L[i][1], 3, dif),
      exp: `${L[i][0]} fica no concelho de ${concL(i)}, distrito de ${B.d[C[L[i][1]][1]]}. ${explicar(i)}`, k: 'of' + i}, i);
  },
  mapa(R, ctx){
    const pool = poolLocais(ctx).filter(i => L[i][5] >= (ctx.nv ? 3 : 4) && L[i][7] > -10); if(!pool.length) return null;
    const i = pick(R, pool);
    return posL({t: 'onde', ru: 4, dif: .45 + (6 - L[i][5]) * .06, txt: `Toca no mapa onde fica «${L[i][0]}».`, tol: [90, 60, 35, 15][ctx.nv],
      exp: `${L[i][0]} fica em ${concL(i)}. ${explicar(i)}`, k: 'mp' + i}, i);
  },
  ouve(R, ctx){
    const dentro = new Set(poolLocais(ctx));
    let pool = B.o.filter(o => dentro.has(o[0])); if(pool.length < 2 && !(ctx.perto && ctx.perto.length)) pool = B.o;
    if(!pool.length) return null;
    const o = pick(R, pool), i = o[0], ti = L[i][2];
    const parecidos = B.o.map(x => x[0]).filter(j => j !== i && (L[j][2] === ti || R() < .3));
    const err = erradasDe(R, parecidos.map(j => L[j][0]), L[i][0], 3);
    return posL({t: 'escolhe', ru: L[i][3] && L[i][3] < 1500 ? 0 : 1, dif: .4 + (6 - L[i][5]) * .05, txt: `Ouve e adivinha: «${o[1]}» De que sítio se fala?`, ouvir: o[1], cor: L[i][0], err,
      exp: explicar(i) || o[1], k: 'ou' + i}, i);
  },
  lendaOnde(R, ctx){
    const cd = new Set(concDentro(ctx)); let pool = B.n.filter(n => cd.has(n[2])); if(!pool.length && ctx.ci < 0 && ctx.di < 0) pool = B.n;
    if(!pool.length) return null;
    const n = pick(R, pool);
    return {t: 'escolhe', ru: 3, dif: .45, txt: `De que terra é a lenda «${n[0]}»?`, cor: C[n[2]][0], err: concErradas(R, n[2], 3, ctx.nv >= 2), exp: porDentro(n[1], n[2]), ci: n[2], k: 'ln' + B.n.indexOf(n)};
  },
  verdade(R, ctx){
    const cd = new Set(concDentro(ctx)), livre = ctx.ci < 0 && ctx.di < 0 && !(ctx.perto && ctx.perto.length);
    if(R() < .5){
      let pool = B.n.filter(n => cd.has(n[2])); if(!pool.length && livre) pool = B.n; if(!pool.length) return null;
      const n = pick(R, pool);
      let f = porDentro(n[1], n[2]).replace(/^(Conta-se|Contava-se|Diz-se|Dizia-se|Diz a lenda|Conta a lenda|Reza a lenda|A tradição diz)( que)?,?\s*/i, '');
      f = f.charAt(0).toUpperCase() + f.slice(1);
      return {t: 'vl', ru: 3, dif: .3, txt: `Verdade ou lenda? «${f}»`, ops: ['Aconteceu mesmo', 'É lenda'], ok: 1, exp: `É uma lenda de ${C[n[2]][0]}: «${n[0]}».`, ci: n[2], k: 'vl' + B.n.indexOf(n)};
    }
    let pool = B.h.filter(h => h[3] > 0 && cd.has(h[2])); if(!pool.length && livre) pool = B.h.filter(h => h[3] > 0); if(!pool.length) return null;
    const h = pick(R, pool);
    return {t: 'vl', ru: 1, dif: .35, txt: `Verdade ou lenda? «${porDentro(h[1], h[2])}»`, ops: ['Aconteceu mesmo', 'É lenda'], ok: 0, exp: `Aconteceu mesmo, em ${h[3]}: «${h[0]}».`, ci: h[2], k: 'vh' + B.h.indexOf(h)};
  },
  historiaOnde(R, ctx){
    const cd = new Set(concDentro(ctx)); let pool = B.h.filter(h => cd.has(h[2]) && h[1].includes('…')); if(!pool.length && ctx.ci < 0 && ctx.di < 0) pool = B.h.filter(h => h[1].includes('…'));
    if(!pool.length) return null;
    const h = pick(R, pool), natal = /^Terra natal/i.test(h[0]);
    return {t: 'escolhe', ru: 1, dif: natal ? .55 : .45, txt: `${natal ? 'De que terra se fala?' : 'Onde aconteceu?'} «${h[1]}»`, cor: C[h[2]][0], err: concErradas(R, h[2], 3, ctx.nv >= 2),
      exp: porDentro(h[1], h[2]), ci: h[2], k: 'ho' + B.h.indexOf(h)};
  },
  palavra(R, ctx){
    const g = pick(R, B.g), mesmo = B.g.filter(x => x[2] === g[2] && x !== g), base = mesmo.length >= 3 ? mesmo : B.g;
    if(ctx.nv >= 2 && R() < .5)
      return {t: 'escolhe', ru: 5, dif: .6, txt: `Como se chama isto? «${g[1]}»`, cor: g[0], err: erradasDe(R, base.map(x => x[0]), g[0], 3), exp: `${g[0]}: ${g[1]}`, k: 'pi' + B.g.indexOf(g)};
    return {t: 'escolhe', ru: 5, dif: .42, txt: `O que é «${g[0]}»?`, cor: g[1], err: erradasDe(R, base.map(x => x[1]), g[1], 3), exp: `${g[0]}: ${g[1]}`, k: 'pa' + B.g.indexOf(g)};
  },
  abreviatura(R, ctx){
    if(ctx.nv < 1 || B.a.length < 4) return null;
    const a = pick(R, B.a);
    return {t: 'escolhe', ru: 5, dif: .6, txt: `Numa lápide, o que quer dizer «${a[0]}»?`, cor: a[2], err: erradasDe(R, B.a.map(x => x[2]), a[2], 3), exp: `${a[0]} = ${a[1]}. ${a[2]}`, k: 'ab' + B.a.indexOf(a)};
  },
  santo(R, ctx){
    const s = pick(R, B.s);
    return {t: 'escolhe', ru: 0, dif: .5, txt: `Na pintura e na escultura antigas, quem se reconhece assim? «${s[1]}»`, cor: s[0], err: erradasDe(R, B.s.map(x => x[0]), s[0], 3),
      exp: `É ${s[0]}. Nas igrejas e museus, os santos reconhecem-se pelos atributos: ${s[1].charAt(0).toLowerCase() + s[1].slice(1)}.`, k: 'sa' + B.s.indexOf(s)};
  },
  produto(R, ctx){
    const cd = new Set(concDentro(ctx)); let pool = B.p.filter(p => p[2].some(c => cd.has(c))); if(!pool.length && ctx.ci < 0 && ctx.di < 0) pool = B.p;
    if(!pool.length) return null;
    const p = pick(R, pool), ci = p[2].find(c => cd.has(c)) ?? p[2][0];
    const terras = p[2].map(c => C[c][0]), exp = `${p[0]} (${p[1].toLowerCase()}) é de ${terras.slice(0, 4).join(', ')}.`;
    if(p[2].some(c => temNome(p[0], C[c][0]))){
      const d = C[ci][1];
      return {t: 'escolhe', ru: 4, dif: .45, txt: `Em que distrito se faz «${p[0]}»?`, cor: B.d[d], err: erradasDe(R, B.d.filter((x, j) => j !== d), B.d[d], 3), exp, ci, k: 'pd' + B.p.indexOf(p)};
    }
    const fora = C.map((c, j) => j).filter(j => !p[2].includes(j));
    const err = ctx.nv >= 2 ? concErradas(R, ci, 6, true).filter(n => !terras.includes(n)).slice(0, 3) : erradasDe(R, fora.map(j => C[j][0]), C[ci][0], 3);
    if(err.length < 2) return null;
    return {t: 'escolhe', ru: 4, dif: .5, txt: `De onde vem «${p[0]}»?`, cor: C[ci][0], err, exp, ci, k: 'pr' + B.p.indexOf(p)};
  },
  foral(R, ctx){
    const cd = new Set(concDentro(ctx)); let pool = B.f.filter(f => cd.has(f[3])); if(!pool.length && ctx.ci < 0 && ctx.di < 0) pool = B.f;
    if(!pool.length || ctx.nv < 1) return null;
    const f = pick(R, pool), reis = [...new Set(B.f.map(x => x[1]).concat(['D. Afonso Henriques', 'D. Sancho I', 'D. Afonso III', 'D. Dinis', 'D. Manuel', 'D. João I']))];
    return {t: 'escolhe', ru: 1, dif: .55, txt: `Que rei deu foral a ${f[0]}, em ${f[2]}?`, cor: f[1], err: erradasDe(R, reis, f[1], 3),
      exp: `Foi ${f[1]}, em ${f[2]}. O foral era a carta que dava à terra concelho próprio, com as suas regras, juízes e impostos.`, ci: f[3], k: 'fo' + B.f.indexOf(f)};
  },
  rua(R, ctx){
    if(ctx.nv < 1) return null;
    const r = pick(R, B.r);
    return {t: 'escolhe', ru: 5, dif: .5, txt: `A ${r[0]}, em ${r[1]}, tem o nome de ${r[2]}. Quem foi?`, cor: r[3], err: erradasDe(R, B.r.map(x => x[3]), r[3], 3),
      exp: `${r[2]}: ${r[3]}. Dá nome à ${r[0]}, em ${r[1]}.`, ci: C.findIndex(c => c[0] === r[1]), k: 'ru' + B.r.indexOf(r)};
  },
  habitantes(R, ctx){
    if(ctx.nv < 1) return null;
    const cd = new Set(concDentro(ctx)); let pool = B.x.filter(x => cd.has(x[0])); if(!pool.length) pool = B.x;
    const x = pick(R, pool);
    return {t: 'perto', ru: 4, dif: .6, txt: `Quantas pessoas vivem no concelho de ${C[x[0]][0]}?`, num: x[1], min: 300, max: 600000, log: 1, un: ' pessoas',
      exp: `Vivem lá cerca de ${fmt(x[1])} pessoas (Censos de 2021).`, ci: x[0], k: 'hb' + x[0]};
  },
  intruso(R, ctx){
    if(ctx.nv < 1) return null;
    const ds = ctx.di >= 0 ? [ctx.di] : B.d.map((d, j) => j);
    const d = pick(R, ds), dentro = L.map((l, i) => i).filter(i => L[i][5] >= 4 && C[L[i][1]][1] === d);
    const fora = L.map((l, i) => i).filter(i => L[i][5] >= 4 && C[L[i][1]][1] !== d);
    if(dentro.length < 3 || !fora.length) return null;
    const f = pick(R, fora), ins = baralhar(R, dentro).slice(0, 3);
    return posL({t: 'escolhe', ru: 4, dif: .5, txt: `Qual destes NÃO fica ${d === B.d.indexOf('Açores') ? 'nos Açores' : d === B.d.indexOf('Madeira') ? 'na Madeira' : 'no ' + doD(d).slice(3)}?`, cor: L[f][0], err: ins.map(i => L[i][0]),
      exp: `${L[f][0]} fica em ${concL(f)} (${B.d[C[L[f][1]][1]]}). Os outros: ${ins.map(i => L[i][0] + ', ' + concL(i)).join('; ')}.`, k: 'in' + f + '-' + d}, f);
  },
  diz(R, ctx){
    const d = ctx.di >= 0 ? ctx.di : (ctx.perto && ctx.perto.length ? C[L[ctx.perto[0]][1]][1] : Math.floor(R() * B.d.length));
    if(R() < .5){
      const ps = B.p.filter(p => p[2].some(c => C[c][1] === d)); if(ps.length < 3) return null;
      return {t: 'diz', ru: 4, dif: .3, txt: `Diz um produto da terra ${doD(d)}.`, lista: ps.slice(0, 30).map(p => p[0]), exp: 'Há sempre mais: ' + ps.length + ' produtos da terra neste distrito.', k: 'dp' + d};
    }
    const ls = L.map((l, i) => i).filter(i => L[i][5] >= 4 && C[L[i][1]][1] === d); if(ls.length < 3) return null;
    return {t: 'diz', ru: 0, dif: .3, txt: `Diz um monumento ${doD(d)}.`, lista: ls.sort((a, b) => L[b][5] - L[a][5]).slice(0, 30).map(i => L[i][0]), exp: '', k: 'dm' + d};
  },
  conta(R, ctx){
    if((ctx.jogadores || 1) < 2) return null;
    const pool = poolLocais(ctx).filter(i => PQ[L[i][8]] && L[i][5] >= 3); if(!pool.length) return null;
    const i = pick(R, pool);
    return posL({t: 'conta', ru: 1, dif: .3, txt: 'Conta sem dizer: quem tem o telemóvel lê e descreve este sítio sem dizer o nome nem a terra. Os outros adivinham.', segredo: L[i][0], pista: concL(i),
      exp: explicar(i), k: 'ct' + i}, i);
  },
  olha(R, ctx){
    if(ctx.modo !== 'paragem') return null;
    const i = ctx.sitio >= 0 ? ctx.sitio : -1, t = i >= 0 ? norm(B.t[L[i][2]] + ' ' + L[i][0]) : '';
    const fam = Object.keys(OLHA).find(k => k !== 'geral' && new RegExp(k).test(t)) || 'geral';
    const p = pick(R, OLHA[fam]);
    const q = {t: 'olha', ru: 0, dif: .2, txt: 'Olha à volta: ' + p, exp: 'Olhar devagar é a melhor maneira de ver um sítio. As perguntas «Olha à volta» não têm resposta errada.', k: 'ol' + fam + OLHA[fam].indexOf(p)};
    return i >= 0 ? posL(q, i) : q;
  }
};
const OLHA = {
  'igreja|capela|ermida|se |convento|mosteiro|santuario': ['A porta principal tem o arco redondo (volta perfeita) ou em bico (quebrado)?', 'Consegues ver uma torre sineira? Quantos sinos tem?', 'Há azulejos? Em que cor: azul e branco, ou de várias cores?', 'Procura uma data gravada na pedra, por cima da porta ou num canto.', 'Encontras uma janela redonda (rosácea) na fachada?'],
  'castelo|forte|torre|muralha|atalaia': ['Conta as torres que consegues ver daqui.', 'Encontras ameias (os «dentes» no alto das muralhas)?', 'Procura a porta principal: é direita ou faz uma curva (para custar mais a atacar)?', 'Para que lado fica o sítio mais alto? Era dali que se vigiava.'],
  'casa|solar|palacio|quinta|paco': ['Há um brasão na fachada? Que figuras tem?', 'Quantos andares tem a casa?', 'As janelas têm varandas de ferro ou de pedra?', 'Procura a data ou as iniciais gravadas na pedra.'],
  'ponte': ['Quantos arcos tem a ponte?', 'Os arcos são todos iguais, ou o do meio é maior?', 'Encontras talha-mares (as pontas em bico que cortam a água)?'],
  'pelourinho|cruzeiro|padrao': ['O que tem no alto: uma esfera, uma gaiola, uma cruz?', 'Quantos degraus tem a base?', 'Há alguma figura ou brasão esculpido?'],
  'fonte|chafariz|lavadouro': ['De onde sai a água: de uma bica, de uma carranca, de uma torneira?', 'Há uma data ou uma inscrição?', 'Ainda corre água?'],
  'geral': ['Procura uma data gravada em algum sítio.', 'De que pedra é: granito (com grãos), calcário (claro e liso), xisto (em lâminas)?', 'O que achas que este sítio era antes?', 'Encontra o pormenor mais bonito e mostra aos outros.']
};
// pesos: o que aparece mais vezes
const PESOS = {seculo: 3, maisAntigo: 2, antesDepois: 3, anoPerto: 2, ondeFica: 3, mapa: 2, ouve: 3, lendaOnde: 2, verdade: 3, historiaOnde: 2, palavra: 2, abreviatura: 1, santo: 1, produto: 2, foral: 1, rua: 1, habitantes: 1, intruso: 2, diz: 1, conta: 2, olha: 4};
const MODOS_TIPOS = {
  carro: ['seculo', 'maisAntigo', 'antesDepois', 'anoPerto', 'ouve', 'lendaOnde', 'verdade', 'historiaOnde', 'santo', 'produto', 'foral', 'habitantes', 'diz', 'palavra'],
  sala: ['seculo', 'maisAntigo', 'antesDepois', 'anoPerto', 'ondeFica', 'ouve', 'lendaOnde', 'verdade', 'historiaOnde', 'palavra', 'abreviatura', 'santo', 'produto', 'foral', 'rua', 'habitantes', 'intruso'],
  dia: ['seculo', 'maisAntigo', 'antesDepois', 'ondeFica', 'mapa', 'ouve', 'verdade', 'historiaOnde', 'palavra', 'santo', 'produto', 'intruso'],
  par: ['seculo', 'maisAntigo', 'antesDepois', 'ondeFica', 'ouve', 'lendaOnde', 'verdade', 'historiaOnde', 'palavra', 'abreviatura', 'santo', 'produto', 'foral', 'rua', 'intruso']
};
const RUMO_DE = {seculo: 0, maisAntigo: 2, antesDepois: 2, anoPerto: 2, ondeFica: 4, mapa: 4, ouve: 0, lendaOnde: 3, verdade: 3, historiaOnde: 1, palavra: 5, abreviatura: 5, santo: 0, produto: 4, foral: 1, rua: 5, habitantes: 4, intruso: 4, diz: 4, conta: 1, olha: 0};

// Junta certa + erradas, corta pelo nível e baralha com a própria chave (igual em todos os telemóveis)
function fechar(q, n){
  if(q.ops) return q;
  if(q.cor != null){
    const err = (q.err || []).slice(0, q.t === 'ad' ? 1 : n - 1);
    const ops = baralhar(mulberry(hashStr(q.k)), [q.cor].concat(err));
    q.ops = ops; q.ok = ops.indexOf(q.cor);
  }
  return q;
}

// Escolhe as perguntas de uma ronda
function ronda(R, ctx, jogadores, n, fixo){
  const out = [], usadas = new Set();
  let ult = '';
  for(let s = 0; s < n; s++){
    const j = jogadores[s % jogadores.length];
    const c = Object.assign({}, ctx, {nv: fixo ? ctx.nv : j.nv, jogadores: jogadores.length, _pool: null, _cd: null});
    const alvo = fixo ? (NIVEIS[ctx.nv][3] - .08) : Math.max(.1, (j.r || NIVEIS[j.nv][3]) - .08 - (j.mal >= 2 ? .2 : 0));
    let tipos = (MODOS_TIPOS[ctx.modo] || Object.keys(G)).filter(t => t !== ult);
    if(ctx.ru >= 0){ const so = tipos.filter(t => RUMO_DE[t] === ctx.ru); if(so.length) tipos = so; }
    if(ctx.modo === 'carro' || ctx.modo === 'paragem') tipos = tipos.filter(t => t !== 'ondeFica' && t !== 'mapa');
    if(ctx.modo === 'paragem' && s % 2 === 1) tipos = ['olha'];
    if(ctx.modo === 'paragem' && s === 0 && ctx.sitio >= 0){ c.perto = [ctx.sitio]; tipos = L[ctx.sitio][3] ? ['seculo', 'ouve'] : ['ouve', 'conta']; }
    const PERTO = {seculo: 3, ouve: 3, maisAntigo: 2, lendaOnde: 2, historiaOnde: 2, produto: 2, foral: 2, verdade: 1.5};
    const peso = t => (PESOS[t] || 1) * (ctx.perto && ctx.perto.length ? (PERTO[t] || .5) : 1);
    const soma = tipos.reduce((a, t) => a + peso(t), 0);
    const cands = [];
    for(let t = 0; t < 10 && cands.length < 4; t++){
      let x = R() * soma, tipo = tipos[0];
      for(const tt of tipos){ x -= peso(tt); if(x <= 0){ tipo = tt; break; } }
      let q = null; try { q = G[tipo](R, c); } catch(e){ q = null; }
      if(q && !usadas.has(q.k)){ q.gen = tipo; cands.push(q); }
    }
    if(!cands.length) continue;
    cands.sort((a, b) => Math.abs(a.dif - alvo) - Math.abs(b.dif - alvo));
    const q = cands[0]; usadas.add(q.k); ult = q.gen;
    q.j = s % jogadores.length;
    q.dourada = !fixo && R() < 1 / 12;
    out.push(fechar(q, NIVEIS[c.nv][2]));
  }
  return out;
}

// ---------- voz: ler, e ouvir a resposta ----------
const vozOk = () => window.Voz && Voz.disponivel;
function falar(t, fim){ if(vozOk()){ Voz.calar(); const r = Voz.falar(t, {aoAcabar: fim}); if(r === false && fim) fim(); } else if(fim) setTimeout(fim, 50); }
function calar(){ if(vozOk()) Voz.calar(); }
const NUMS = ['um', 'dois', 'três', 'quatro'];
function textoParaVoz(q){
  let t = q.ouvir ? 'Ouve e adivinha. ' + q.ouvir + '. De que sítio se fala?' : q.txt.replace(/[«»]/g, '');
  if(q.ops) t += ' ' + q.ops.map((o, i) => NUMS[i] + ': ' + o).join('. ') + '.';
  return t;
}
const Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
let ouvinte = null;
function pim(){ try { const a = new (window.AudioContext || window.webkitAudioContext)(), o = a.createOscillator(), g = a.createGain(); o.frequency.value = 880; g.gain.value = .08; o.connect(g); g.connect(a.destination); o.start(); o.stop(a.currentTime + .15); setTimeout(() => a.close(), 400); } catch(e){} }
function interpretar(frases, q){
  for(const f0 of frases){
    const f = ' ' + norm(f0) + ' ';
    if(q.t === 'perto'){ const m = f.replace(/\s/g, '').match(/\d+/); if(m) return +m[0]; continue; }
    if(!q.ops) continue;
    if(q.t === 'vl'){ if(/lenda|mentira|falso/.test(f)) return 1; if(/verdade|aconteceu|verdadeir|mesmo/.test(f)) return 0; }
    const pal = [[/ (1|um|uma|primeir[oa]|a) /, 0], [/ (2|dois|duas|segund[oa]|b) /, 1], [/ (3|tres|terceir[oa]|c) /, 2], [/ (4|quatro|quart[oa]|d) /, 3]];
    for(const [re, i] of pal) if(i < q.ops.length && re.test(f)) return i;
    for(let i = 0; i < q.ops.length; i++){ const w = norm(q.ops[i]).split(/\W+/).filter(x => x.length > 4); if(w.some(x => f.includes(x))) return i; }
  }
  return null;
}
function ouvirResposta(q, cb, tentativa){
  if(!Rec || !P.voz) return;
  try { if(ouvinte) ouvinte.abort(); } catch(e){}
  const r = new Rec(); ouvinte = r;
  r.lang = 'pt-PT'; r.maxAlternatives = 5; r.interimResults = false; r.continuous = false;
  let feito = false;
  const fim = setTimeout(() => { try { r.stop(); } catch(e){} }, 6500);
  r.onresult = ev => { const fr = []; for(const res of ev.results) for(const alt of res) fr.push(alt.transcript); const v = interpretar(fr, q); if(v != null){ feito = true; cb(v); } };
  r.onend = () => { clearTimeout(fim); ouvinte = null; if(!feito && !tentativa && document.body.contains(document.querySelector('.cq'))) falar('Não ouvi bem. Diz outra vez.', () => { pim(); ouvirResposta(q, cb, 1); }); };
  r.onerror = () => {};
  try { r.start(); } catch(e){}
}

// ---------- o mapa para «Onde fica?» (pontos dos concelhos, sem rede) ----------
const MAPA = {x0: -9.6, x1: -6.1, y0: 36.9, y1: 42.2, w: 300, h: 460};
const projX = lon => (lon - MAPA.x0) / (MAPA.x1 - MAPA.x0) * MAPA.w, projY = lat => (MAPA.y1 - lat) / (MAPA.y1 - MAPA.y0) * MAPA.h;
function mapaSVG(){
  const pts = C.filter(c => c[3] > -10).map(c => `<circle cx="${projX(c[3]).toFixed(1)}" cy="${projY(c[2]).toFixed(1)}" r="5.5"/>`).join('');
  return `<svg class="cmapa" viewBox="0 0 ${MAPA.w} ${MAPA.h}" role="img" aria-label="Mapa de Portugal continental"><rect width="${MAPA.w}" height="${MAPA.h}" fill="transparent"/><g class="cpts">${pts}</g><g id="cmar"></g></svg>`;
}

// ---------- estado do jogo ----------
let J = null; // {modo, ctx, qs, i, jog, ganhos, aprend, resp, ...}
let GPS = {lat: null, lon: null, rumo: null, hist: [], watch: null};

function app(h){ $('app').innerHTML = h; window.scrollTo(0, 0); }
function icone(r, s){ const x = RUMOS[r]; return `<svg class="ri" width="${s||20}" height="${s||20}" viewBox="0 0 24 24" fill="none" stroke="${x[2]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${x[3]}"/></svg>`; }

// ---------- início ----------
function inicio(){
  calar(); pararGPS(); pararSala();
  const nc = P.car.length, feitoDia = P.dia[hoje()];
  app(`
  <section class="chero">
    <h1 class="pt">Consegues?</h1>
    <p class="clema">Segue connosco e chegas lá.</p>
    <p class="lead">Rondas de cinco perguntas sobre sítios de verdade. Ninguém perde pontos, cada um joga ao seu nível, e no fim fica-se sempre a saber mais.</p>
    <details class="cnome"><summary>Porquê este nome?</summary><p>«Conseguir» vem do latim <i>consequi</i>: seguir com, seguir juntos até alcançar. É isso que o jogo quer: ir juntos e chegar lá.</p></details>
  </section>
  <div class="cmodos">
    <button class="cmodo" data-m="casa"><b>Em casa</b><small>Pais e filhos, amigos: um telemóvel passa de mão em mão.</small></button>
    <button class="cmodo" data-m="carro"><b>No carro</b><small>Perguntas sobre o que vem aí. Em voz alta, sem tocar.</small></button>
    <button class="cmodo" data-m="paragem"><b>Numa paragem</b><small>Desafio do sítio onde estás: olhar e saber.</small></button>
    <button class="cmodo" data-m="dia"><b>A pergunta do dia</b><small>${feitoDia ? 'Já jogaste hoje: ' + feitoDia.s + ' sementes.' : 'Cinco perguntas, iguais para toda a gente.'}</small></button>
    <button class="cmodo" data-m="par"><b>Dois telemóveis</b><small>Cada um no seu, com as mesmas perguntas. Funciona sem rede.</small></button>
    <button class="cmodo" data-m="conduzir"><b>Conduzir um grupo</b><small>Professor, guia, festa: a pergunta num ecrã, cada um responde no seu telemóvel.</small></button>
    <button class="cmodo" data-m="entrar"><b>Entrar numa sala</b><small>Tens um código de 4 letras? Entra aqui.</small></button>
  </div>
  <section class="card cprog">
    <p><b>${fmt(P.sem)}</b> sementes · grau <b>${grau()}</b> · ${P.rondas} ${P.rondas === 1 ? 'ronda' : 'rondas'}${P.viagens ? ' · ' + P.viagens + (P.viagens === 1 ? ' viagem' : ' viagens') : ''}</p>
    <p class="note">Cada pergunta bem respondida enche um dos seis rumos do distrito. Os seis rumos dão o carimbo do distrito no passaporte.</p>
    <div class="crumos">${RUMOS.map((r, i) => `<span>${icone(i)} ${r[0]}<small>${r[1]}</small></span>`).join('')}</div>
    <p>${nc ? `Carimbos: ${P.car.map(d => '<span class="ccar">' + esc(B.d[d]) + '</span>').join(' ')}` : 'Ainda sem carimbos de distrito.'}</p>
    ${distritosHTML()}
  </section>`);
  document.querySelectorAll('.cmodo').forEach(b => b.onclick = () => ({casa: () => preparar('casa'), carro: () => preparar('carro'), paragem: paragem, dia: dia, par: par, conduzir: conduzir, entrar: () => entrar('')})[b.dataset.m]());
}
function distritosHTML(){
  return '<div class="cdist">' + B.d.map((d, j) => { const m = P.di[j] || 0, n = [0,1,2,3,4,5].filter(r => m & (1 << r)).length; return `<span title="${esc(d)}: ${n} de 6 rumos"><b>${esc(d)}</b><i>${[0,1,2,3,4,5].map(r => `<em style="background:${m & (1 << r) ? RUMOS[r][2] : 'var(--line)'}"></em>`).join('')}</i></span>`; }).join('') + '</div>';
}

// ---------- preparar (jogadores, nível, tema) ----------
function preparar(modo, extra){
  const carro = modo === 'carro';
  app(`
  <section class="card">
    <h3>${carro ? 'No carro' : 'Em casa'}</h3>
    ${carro ? '<p class="cav"><b>Quem conduz não toca no ecrã.</b> O telemóvel lê tudo em voz alta. Responde o pendura, ou o telemóvel ouve a resposta.</p>' : ''}
    <h4>Quem joga?</h4>
    <div id="cjog"></div>
    <button class="vbtn sec" id="cmais">+ Mais um jogador</button>
    <h4>Como?</h4>
    <div class="cchips" id="cjunt"><button data-v="1" class="${P.juntos ? 'on' : ''}">Todos juntos contra o caminho</button><button data-v="0" class="${P.juntos ? '' : 'on'}">Uns contra os outros</button></div>
    <h4>Sobre quê?</h4>
    <div class="cchips" id="ctema">
      ${carro ? '<button data-t="aqui" class="on">O que vem aí</button>' : '<button data-t="tudo" class="on">Um pouco de tudo</button>'}
      <button data-t="terra">Uma terra</button><button data-t="epoca">Uma época</button><button data-t="rumo">Um rumo</button>
    </div>
    <div id="cesc"></div>
    ${carro ? `<h4>Voz</h4><div class="cchips" id="cvoz"><button data-v="0" class="${P.voz ? '' : 'on'}">Responder no ecrã (pendura)</button><button data-v="1" class="${P.voz ? 'on' : ''}" ${Rec ? '' : 'disabled'}>O telemóvel ouve a resposta</button><button data-v="2">Rádio: só ouvir</button></div>
      <p class="note" id="cvozn">${Rec ? '' : 'Este navegador não sabe ouvir. Usa o Chrome ou o Safari, ou responde no ecrã.'}</p>` : ''}
    <p><button class="vbtn" id="cvai">Começar a ronda</button> <button class="vbtn sec" id="cvolta">Voltar</button></p>
  </section>`);
  let tema = carro ? 'aqui' : 'tudo', esc_ = {di: -1, ci: -1, ep: -1, ru: -1}, vozModo = carro ? (P.voz ? 1 : 0) : 0;
  const jog = P.jog.map(j => Object.assign({}, j));
  function desenhaJog(){
    $('cjog').innerHTML = jog.map((j, k) => `<div class="cjr"><input value="${esc(j.n)}" data-k="${k}" maxlength="20" aria-label="Nome do jogador">
      <span class="cchips">${NIVEIS.map((n, v) => `<button data-k="${k}" data-v="${v}" class="${j.nv === v ? 'on' : ''}" title="${n[1]}">${n[0]}</button>`).join('')}</span>
      ${jog.length > 1 ? `<button class="cx" data-k="${k}" aria-label="Tirar jogador">×</button>` : ''}</div>`).join('');
    $('cjog').querySelectorAll('input').forEach(i => i.oninput = () => jog[+i.dataset.k].n = i.value.trim() || 'Jogador');
    $('cjog').querySelectorAll('.cchips button').forEach(b => b.onclick = () => { const j = jog[+b.dataset.k]; j.nv = +b.dataset.v; j.r = NIVEIS[j.nv][3]; desenhaJog(); });
    $('cjog').querySelectorAll('.cx').forEach(b => b.onclick = () => { jog.splice(+b.dataset.k, 1); desenhaJog(); });
  }
  desenhaJog();
  $('cmais').onclick = () => { if(jog.length < 8){ jog.push({n: 'Jogador ' + (jog.length + 1), nv: 2, r: .58}); desenhaJog(); } };
  chips('cjunt', v => P.juntos = +v);
  chips('ctema', v => { tema = v; esc_ = {di: -1, ci: -1, ep: -1, ru: -1}; escolhaTema(); }, 't');
  if(carro) chips('cvoz', v => { vozModo = +v; if(+v === 1) avisoVoz(); });
  function escolhaTema(){
    const e = $('cesc');
    if(tema === 'terra'){
      e.innerHTML = `<p><select id="cdi"><option value="-1">Escolhe o distrito</option>${B.d.map((d, j) => `<option value="${j}">${esc(d)}</option>`).join('')}</select>
        <select id="cci" disabled><option value="-1">Todo o distrito</option></select></p>`;
      $('cdi').onchange = () => { esc_.di = +$('cdi').value; esc_.ci = -1; const s = $('cci'); s.disabled = esc_.di < 0;
        s.innerHTML = '<option value="-1">Todo o distrito</option>' + C.map((c, i) => [c, i]).filter(x => x[0][1] === esc_.di).sort((a, b) => a[0][0].localeCompare(b[0][0])).map(x => `<option value="${x[1]}">${esc(x[0][0])}</option>`).join(''); };
      $('cci').onchange = () => esc_.ci = +$('cci').value;
    } else if(tema === 'epoca'){
      e.innerHTML = '<div class="cchips" id="cep">' + EPOCAS.map((x, k) => `<button data-v="${k}">${x[0]}</button>`).join('') + '</div>';
      chips('cep', v => esc_.ep = +v);
    } else if(tema === 'rumo'){
      e.innerHTML = '<div class="cchips" id="cru">' + RUMOS.map((x, k) => `<button data-v="${k}">${icone(k, 16)} ${x[0]}</button>`).join('') + '</div>';
      chips('cru', v => esc_.ru = +v);
    } else e.innerHTML = carro ? '<p class="note">Usa a posição do telemóvel para perguntar sobre os sítios que vêm a seguir no caminho. A posição não sai do telemóvel. Sem posição, pergunta sobre o país todo.</p>' : '';
  }
  escolhaTema();
  $('cvolta').onclick = inicio;
  $('cvai').onclick = () => {
    P.jog = jog.map(j => ({n: j.n, nv: j.nv, r: j.r || NIVEIS[j.nv][3]})); guardar();
    const ctx = Object.assign({modo: carro ? 'carro' : 'casa'}, esc_);
    if(carro){ P.voz = vozModo === 1 ? 1 : 0; guardar(); P.viagens++; guardar(); comecarCarro(ctx, vozModo === 2); }
    else { P.noites++; guardar(); comecar(ctx); }
  };
}
function chips(id, fn, attr){ const el = $(id); if(!el) return; el.querySelectorAll('button').forEach(b => b.onclick = () => { if(b.disabled) return; el.querySelectorAll('button').forEach(x => x.classList.remove('on')); b.classList.add('on'); fn(b.dataset[attr || 'v']); }); }
function avisoVoz(){
  if(P.vozAviso) return;
  P.vozAviso = 1; guardar();
  const n = $('cvozn'); if(n) n.textContent = 'Para perceber o que dizes, o navegador envia o som da resposta para a Google (Chrome) ou para a Apple (Safari). Só ouve durante 6 segundos depois do «pim». Se preferires, responde no ecrã.';
}

// ---------- jogar uma ronda ----------
function comecar(ctx, opt){
  opt = opt || {};
  const jog = opt.jog || (P.jog.length ? P.jog : [{n: 'Eu', nv: 2, r: .58}]);
  const R = opt.R || mulberry((Date.now() ^ (Math.random() * 1e9)) >>> 0);
  let qs = opt.qs || ronda(R, ctx, jog, 5, opt.fixo);
  // «Lembras-te?»: uma pergunta que se errou noutro dia volta, de outra maneira
  if(!opt.fixo && !opt.qs && P.err.length && qs.length >= 3){
    const venc = P.err.filter(e => e.d <= hoje());
    if(venc.length){ const e = venc[0]; P.err = P.err.filter(x => x !== e); guardar(); const q = Object.assign({}, e.q, {lembra: 1, j: 2 % jog.length}); q.ops = null; fechar(q, NIVEIS[jog[q.j].nv][2]); qs[2] = q; }
  }
  if(!qs.length){ app('<section class="card"><p>Não encontrei perguntas para esta escolha. Tenta um pouco de tudo.</p><button class="vbtn" id="cvolta">Voltar</button></section>'); $('cvolta').onclick = inicio; return; }
  if(ctx.modo === 'carro' && GPS.lat != null) qs.forEach(q => {
    if(q.li == null || q.t === 'conta' || q.carro) return;
    const d = dist(GPS.lat, GPS.lon, L[q.li][6], L[q.li][7]); q.carro = 1;
    q.txt = q.gen === 'ouve' ? `Vamos passar perto disto, a ${kmTxt(d)}. ` + q.txt : `Daqui a ${kmTxt(d)}: ` + q.txt.charAt(0).toLowerCase() + q.txt.slice(1);
  });
  J = {ctx, qs, i: 0, jog, ganhos: jog.map(() => 0), aprend: [], radio: !!opt.radio, fixo: !!opt.fixo, par: opt.par || null, fimFn: opt.fimFn, titulo: opt.titulo || ''};
  mostrar();
}
function mostrar(){
  const q = J.qs[J.i], j = J.jog[q.j || 0], carro = J.ctx.modo === 'carro';
  q.ajuda = 0; q.feito = false;
  let corpo = '';
  if(q.t === 'perto'){
    const v0 = q.log ? Math.round(Math.sqrt(q.min * q.max)) : Math.round((q.min + q.max) / 2);
    corpo = carro || J.radio ? '<p class="note">Cada um diz o seu palpite em voz alta. Depois, revela.</p><button class="vbtn" id="crev">Revelar</button>'
      : `<div class="cnum"><output id="cnv">${fmt(v0)}${q.un}</output><input type="range" id="cnr" min="0" max="1000" value="500" aria-label="O teu palpite">
         <div class="cchips"><button data-d="-10">−10</button><button data-d="-1">−1</button><button data-d="1">+1</button><button data-d="10">+10</button></div>
         <button class="vbtn" id="cnok">É este o meu palpite</button></div>`;
  } else if(q.t === 'onde') corpo = '<div class="cmapaw">' + mapaSVG() + '</div><p class="note">Toca onde achas que fica.</p>';
  else if(q.t === 'diz') corpo = '<p class="note">Cada um diz um em voz alta. Depois vê a lista.</p><button class="vbtn" id="crev">Ver a lista</button>';
  else if(q.t === 'conta') corpo = `<button class="vbtn sec" id="cseg">Mostrar o sítio (só a quem conta)</button><div id="csegr" hidden><p class="cseg"><b>${esc(q.segredo)}</b> · ${esc(q.pista)}</p><p class="note">${esc(q.exp).slice(0, 400)}</p></div><p><button class="vbtn" id="crev">Já adivinharam?</button></p>`;
  else if(q.t === 'olha') corpo = '<button class="vbtn" id="crev">Já vi</button>';
  else corpo = '<div class="cops">' + q.ops.map((o, k) => `<button class="cop" data-k="${k}"><span>${carro ? k + 1 : String.fromCharCode(65 + k)}</span>${esc(o)}</button>`).join('') + '</div>';
  const pistas = q.ops && q.ops.length > 2 && !J.radio ? '<button class="cajuda" id="ctira">Tirar uma errada</button>' : '';
  app(`
  <section class="cq ${carro ? 'carro' : ''}">
    <div class="ctop"><span>${J.titulo ? esc(J.titulo) + ' · ' : ''}Pergunta ${J.i + 1} de ${J.qs.length}</span><span class="cdots">${J.qs.map((x, k) => `<i class="${k < J.i ? 'f' : k === J.i ? 'a' : ''}"></i>`).join('')}</span></div>
    ${J.jog.length > 1 ? `<p class="cvez">Vez de <b>${esc(j.n)}</b> <small>(${NIVEIS[j.nv][0]})</small></p>` : ''}
    <p class="cru">${icone(q.ru, 18)} ${RUMOS[q.ru][0]}${q.dourada ? ' · <b class="cour">pergunta dourada: vale a dobrar</b>' : ''}${q.lembra ? ' · <b>Lembras-te?</b>' : ''}</p>
    <h3 class="ctxt">${esc(q.txt)}</h3>
    ${corpo}
    <p class="cajudas">${pistas}<button class="cajuda" id="couv">▶ Ouvir</button>${P.voz && Rec && q.ops ? '<button class="cajuda" id="cmic">🎤 Responder em voz</button>' : ''}<button class="cajuda" id="csai">Parar aqui</button></p>
    <div id="cres" aria-live="polite"></div>
  </section>`);
  document.querySelectorAll('.cop').forEach(b => b.onclick = () => responder(+b.dataset.k));
  const tira = $('ctira'); if(tira) tira.onclick = () => { const errs = [...document.querySelectorAll('.cop')].filter(b => +b.dataset.k !== q.ok && !b.disabled); if(errs.length > 1){ errs[0].disabled = true; errs[0].classList.add('tirada'); q.ajuda = 1; } tira.disabled = true; };
  $('couv').onclick = () => falar(textoParaVoz(q));
  $('csai').onclick = () => { calar(); fimRonda(true); };
  const mic = $('cmic'); if(mic) mic.onclick = () => { pim(); ouvirResposta(q, v => responder(v)); };
  if(q.t === 'perto' && $('cnr')){
    const conv = x => q.log ? Math.round(Math.exp(Math.log(q.min) + (Math.log(q.max) - Math.log(q.min)) * x / 1000)) : Math.round(q.min + (q.max - q.min) * x / 1000);
    let val = conv(500); const show = () => $('cnv').textContent = fmt(val) + q.un;
    $('cnr').oninput = () => { val = conv(+$('cnr').value); show(); };
    document.querySelectorAll('.cnum .cchips button').forEach(b => b.onclick = () => { const d = +b.dataset.d * (q.log ? 1000 : 1); val = Math.max(q.min, Math.min(q.max, val + d)); show(); });
    $('cnok').onclick = () => responder(val);
  }
  const rev = $('crev'); if(rev) rev.onclick = () => revelarAuto();
  const seg = $('cseg'); if(seg) seg.onclick = () => { $('csegr').hidden = false; seg.hidden = true; };
  if(q.t === 'onde'){
    const svg = document.querySelector('.cmapa');
    svg.onclick = ev => {
      if(q.feito) return;
      const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY; const p = pt.matrixTransform(svg.getScreenCTM().inverse());
      const lon = MAPA.x0 + p.x / MAPA.w * (MAPA.x1 - MAPA.x0), lat = MAPA.y1 - p.y / MAPA.h * (MAPA.y1 - MAPA.y0);
      const d = dist(lat, lon, q.lat, q.lon);
      $('cmar').innerHTML = `<circle cx="${p.x}" cy="${p.y}" r="7" class="cpal"/>` + (q.lon > -10 ? `<circle cx="${projX(q.lon)}" cy="${projY(q.lat)}" r="8" class="cver"/>` : '');
      responder(d);
    };
  }
  if(J.ctx.modo === 'carro' || J.radio){
    falar(textoParaVoz(q), () => {
      if(J && J.qs[J.i] === q && !q.feito){
        if(J.radio) J.tRadio = setTimeout(() => { if(J && J.qs[J.i] === q && !q.feito) revelarAuto(); }, q.t === 'perto' || q.t === 'diz' ? 9000 : 7000);
        else if(P.voz && Rec && q.ops){ pim(); ouvirResposta(q, v => responder(v)); }
      }
    });
  }
}
// Para tipos sem resposta certa no ecrã (palpites ditos em voz alta, «diz um», «conta», «olha»), ou no rádio
function revelarAuto(){
  const q = J.qs[J.i]; if(q.feito) return;
  if(J.radio && q.ops){ responder(-1, true); return; }
  if(q.t === 'olha'){ terminar(3, 'Boa! Olhar devagar é ver melhor.'); return; }
  let h = '';
  if(q.t === 'perto') h = `<p class="cbig">${fmt(q.num)}${q.un}</p><p>Quem ficou mais perto?</p>`;
  else if(q.t === 'diz') h = `<ul class="clista">${q.lista.map(x => '<li>' + esc(x) + '</li>').join('')}</ul><p>Alguém disse um destes?</p>`;
  else if(q.t === 'conta') h = `<p class="cbig">${esc(q.segredo)}</p><p>Adivinharam?</p>`;
  if(J.radio){ terminar(2, ''); return; }
  $('cres').innerHTML = h + `<div class="cchips cauto"><button data-v="3">${q.t === 'perto' ? 'Muito perto' : 'Sim'}</button><button data-v="2">Quase</button><button data-v="1">Não</button></div>`;
  document.querySelectorAll('.cauto button').forEach(b => b.onclick = () => terminar(+b.dataset.v, ''));
  if(J.ctx.modo === 'carro') falar(q.t === 'perto' ? 'Era ' + q.num + (q.un || '') + '. Quem ficou mais perto?' : q.t === 'diz' ? 'Alguns: ' + q.lista.slice(0, 6).join(', ') + '.' : '');
}
function responder(v, radio){
  const q = J.qs[J.i]; if(q.feito) return;
  try { if(ouvinte) ouvinte.abort(); } catch(e){}
  let s, msg;
  if(q.t === 'perto'){
    const err = q.log ? Math.abs(Math.log(v / q.num)) : Math.abs(v - q.num);
    const t = q.log ? Math.log(1.3) : q.tol;
    s = err <= t ? 3 : err <= t * 3 ? 2 : 1;
    msg = (s === 3 ? 'Em cheio! ' : s === 2 ? 'Perto! ' : 'Ficou longe, mas fica a saber: ') + `Era ${fmt(q.num)}${q.un}; disseste ${fmt(v)}.`;
  } else if(q.t === 'onde'){
    s = v <= q.tol ? 3 : v <= q.tol * 3 ? 2 : 1;
    msg = (s === 3 ? 'Em cheio! ' : s === 2 ? 'Perto! ' : 'Ficou longe. ') + `Ficaste a ${kmTxt(v)}.`;
  } else {
    const certo = v === q.ok;
    s = radio ? 2 : certo ? (q.ajuda ? 2 : 3) : 1;
    document.querySelectorAll('.cop').forEach(b => { const k = +b.dataset.k; b.disabled = true; if(k === q.ok) b.classList.add('certa'); else if(k === v) b.classList.add('outra'); });
    msg = radio ? `Era ${q.ops[q.ok]}.` : certo ? pick(Math.random, BOM) : `${pick(Math.random, QUASE)} «${q.ops[q.ok]}».`;
  }
  terminar(s, msg);
}
function terminar(s, msg){
  const q = J.qs[J.i]; if(q.feito) return; q.feito = true; q._s = s;
  clearTimeout(J.tRadio); calar();
  const j = J.jog[q.j || 0];
  const ganho = s * (q.dourada ? 2 : 1);
  J.ganhos[q.j || 0] += ganho; P.sem += ganho;
  // régua do jogador: sobe devagar, desce devagar; duas erradas seguidas dão uma mais fácil
  if(!J.fixo && P.jog.includes(j)){ j.r = Math.max(.05, Math.min(.95, (j.r || .5) + (s === 3 ? .035 : s === 2 ? .01 : -.05))); j.mal = s === 1 ? (j.mal || 0) + 1 : 0; }
  // repetição espaçada: o que se errou volta daqui a 2 dias
  if(s === 1 && q.t !== 'diz' && q.t !== 'conta' && q.t !== 'olha' && !P.err.some(e => e.q.k === q.k)){
    const d = new Date(); d.setDate(d.getDate() + 2);
    const copia = Object.assign({}, q); delete copia.ops; delete copia.ok; delete copia.feito;
    P.err.push({d: d.toISOString().slice(0, 10), q: copia}); if(P.err.length > 30) P.err.shift();
  }
  // rumos e carimbos
  let novo = '';
  if(s >= 2){
    const di = q.ci >= 0 && q.ci != null ? distritoDe(q.ci) : (J.ctx.ci >= 0 ? distritoDe(J.ctx.ci) : J.ctx.di);
    if(di >= 0){
      const antes = P.di[di] || 0, depois = antes | (1 << q.ru); P.di[di] = depois;
      if(depois === 63 && antes !== 63 && !P.car.includes(di)){ P.car.push(di); novo = `<p class="ccarimbo">Carimbo novo: <b>${esc(B.d[di])}</b>! Completaste os seis rumos do distrito.</p>`; }
      else if(depois !== antes) novo = `<p class="note">${icone(q.ru, 16)} Rumo ${RUMOS[q.ru][0]} de ${esc(B.d[di])}: feito.</p>`;
    } else P.pt |= (1 << q.ru);
  }
  guardar();
  J.aprend.push(q);
  const carro = J.ctx.modo === 'carro';
  const ir = q.lat != null ? `<a class="vbtn sec" href="../#ver=${q.lat},${q.lon}">${GPS.lat != null && carro ? 'Queres parar? Fica a ' + kmTxt(dist(GPS.lat, GPS.lon, q.lat, q.lon)) : 'Ver no mapa'}</a>` : '';
  const exp = q.exp || '';
  $('cres').innerHTML = `${msg ? `<p class="cmsg ${s === 3 ? 'ok' : ''}">${esc(msg)}</p>` : ''}<p class="csem">+${ganho} ${ganho === 1 ? 'semente' : 'sementes'}${q.dourada ? ' (dourada!)' : ''}</p>${novo}
    ${exp ? `<div class="cexp"><p>${esc(exp)}</p><button class="cajuda" id="cexpo">▶ Ouvir</button></div>` : ''}
    <p class="cnav">${ir}<button class="vbtn" id="cseg2">${J.i + 1 < J.qs.length ? 'Seguinte' : 'Ver o fim da ronda'}</button></p>`;
  const eo = $('cexpo'); if(eo) eo.onclick = () => falar(exp);
  $('cseg2').onclick = seguinte;
  if(carro || J.radio){
    const dizer = (msg ? msg + ' ' : '') + exp.split(/(?<=[.!?])\s+/).slice(0, 2).join(' ');
    falar(dizer, () => { if(J && J.qs[J.i] === q) J.tRadio = setTimeout(() => { if(J && J.qs[J.i] === q) seguinte(); }, J.radio ? 2500 : 4000); });
  }
}
function seguinte(){ clearTimeout(J.tRadio); calar(); if(J.i + 1 < J.qs.length){ J.i++; mostrar(); } else fimRonda(); }
function fimRonda(cedo){
  calar(); clearTimeout(J && J.tRadio);
  if(!J) return inicio();
  P.rondas++; guardar();
  const total = J.ganhos.reduce((a, b) => a + b, 0), feitas = J.aprend.length;
  if(J.fimFn){ J.fimFn(total, J); return; }
  const terras = [...new Set(J.aprend.map(q => q.ci).filter(c => c != null && c >= 0).map(c => C[c][0]))];
  const placar = J.jog.length > 1 ? (P.juntos
      ? `<p>Juntos conseguiram <b>${total}</b> sementes.</p>`
      : '<ol class="cplac">' + J.jog.map((j, k) => [j, J.ganhos[k]]).sort((a, b) => b[1] - a[1]).map(x => `<li>${esc(x[0].n)} <small>(${NIVEIS[x[0].nv][0]})</small>: <b>${x[1]}</b></li>`).join('') + '</ol><p class="note">Cada um teve perguntas ao seu nível, por isso é justo.</p>')
    : `<p><b>${total}</b> sementes nesta ronda.</p>`;
  const postal = `Consegues? ${feitas} ${feitas === 1 ? 'coisa nova' : 'coisas novas'}${terras.length ? ' sobre ' + terras.slice(0, 3).join(', ') : ''}, ${total} sementes. decaminho.pt/consegues/`;
  app(`
  <section class="card cfim">
    <h3>${cedo ? 'Paragem merecida' : 'Fim da ronda'}</h3>
    ${placar}
    <p>Hoje ficaram a saber:</p>
    <ul class="capr">${J.aprend.map(q => `<li>${icone(q.ru, 16)} ${esc((q.exp || q.txt).split(/(?<=[.!?])\s+/)[0]).slice(0, 180)}</li>`).join('')}</ul>
    <p class="note">${fmt(P.sem)} sementes no total · grau ${grau()}</p>
    <p><button class="vbtn" id="cmais1">Mais uma ronda</button> <button class="vbtn sec" id="cpart">Partilhar</button> <button class="vbtn sec" id="cini">Início</button></p>
  </section>`);
  $('cmais1').onclick = () => { if(J.ctx.modo === 'carro') comecarCarro(J.ctx, J.radio); else if(J.ctx.modo === 'paragem') comecar(J.ctx, {titulo: J.titulo}); else comecar(J.ctx); };
  $('cini').onclick = inicio;
  $('cpart').onclick = () => partilhar(postal);
  if(J.ctx.modo === 'carro') falar(`Fim da ronda. ${total} sementes. Quando quiserem, há mais.`);
}
function partilhar(t){ if(navigator.share) navigator.share({text: t}).catch(() => {}); else if(navigator.clipboard) navigator.clipboard.writeText(t).then(() => alertaCurto('Copiado.')); }
function alertaCurto(t){ const d = document.createElement('div'); d.className = 'ctoast'; d.textContent = t; document.body.appendChild(d); setTimeout(() => d.remove(), 1800); }

// ---------- carro: perguntas sobre o que vem aí ----------
function pararGPS(){ if(GPS.watch != null && navigator.geolocation){ navigator.geolocation.clearWatch(GPS.watch); GPS.watch = null; } }
function comecarCarro(ctx, radio){
  const vai = perto => { ctx.perto = perto; comecar(ctx, {radio}); };
  if(GPS.watch != null && GPS.lat != null){ vai(aFrente()); return; }
  if(ctx.di >= 0 || ctx.ci >= 0 || ctx.ep >= 0 || ctx.ru >= 0 || !navigator.geolocation){ vai(null); return; }
  app('<section class="card"><p>A ver onde estamos… (a posição fica no telemóvel)</p></section>');
  let feito = false;
  const fallback = setTimeout(() => { if(!feito){ feito = true; vai(null); } }, 9000);
  GPS.watch = navigator.geolocation.watchPosition(p => {
    const {latitude: la, longitude: lo} = p.coords;
    GPS.hist.push([la, lo]); if(GPS.hist.length > 6) GPS.hist.shift();
    const h0 = GPS.hist[0]; if(GPS.hist.length > 1 && dist(h0[0], h0[1], la, lo) > .3) GPS.rumo = rumo(h0[0], h0[1], la, lo);
    if(p.coords.heading != null && !isNaN(p.coords.heading) && p.coords.speed > 3) GPS.rumo = p.coords.heading;
    GPS.lat = la; GPS.lon = lo;
    if(!feito){ feito = true; clearTimeout(fallback); vai(aFrente()); }
  }, () => { if(!feito){ feito = true; clearTimeout(fallback); vai(null); } }, {enableHighAccuracy: false, maximumAge: 20000});
}
function aFrente(){
  if(GPS.lat == null) return null;
  const r = [];
  for(let i = 0; i < L.length; i++){
    const d = dist(GPS.lat, GPS.lon, L[i][6], L[i][7]); if(d > 30 || d < .3) continue;
    if(GPS.rumo != null && d > 2){ let a = Math.abs(rumo(GPS.lat, GPS.lon, L[i][6], L[i][7]) - GPS.rumo); a = Math.min(a, 360 - a); if(a > 70) continue; }
    r.push([i, d]);
  }
  r.sort((a, b) => a[1] - b[1]);
  return r.length >= 3 ? r.slice(0, 60).map(x => x[0]) : null;
}

// ---------- paragem: «Desafio deste sítio» ----------
function paragem(qid){
  const porQid = qid ? L.findIndex(l => l[8] === qid) : -1;
  if(porQid >= 0) return desafioSitio(porQid);
  app(`<section class="card"><h3>Numa paragem</h3><p>Perguntas sobre o sítio onde estás: metade só se respondem a olhar à volta.</p>
    <p><button class="vbtn" id="caqui">Usar onde estou</button></p>
    <p><input id="cbusca" placeholder="Ou escreve o nome do sítio" class="cin"></p><div id="cbres"></div>
    <p class="note" id="cpest"></p><p><button class="vbtn sec" id="cvolta">Voltar</button></p></section>`);
  $('cvolta').onclick = inicio;
  $('caqui').onclick = () => {
    if(!navigator.geolocation){ $('cpest').textContent = 'Este telemóvel não dá a posição.'; return; }
    $('cpest').textContent = 'A procurar…';
    navigator.geolocation.getCurrentPosition(p => {
      const {latitude: la, longitude: lo} = p.coords;
      const r = L.map((l, i) => [i, dist(la, lo, l[6], l[7])]).filter(x => x[1] < 3).sort((a, b) => a[1] - b[1]).slice(0, 6);
      if(!r.length){ $('cpest').textContent = 'Não há nenhum sítio do jogo a menos de 3 km. Escreve o nome de um.'; return; }
      $('cpest').textContent = 'Em qual estás?';
      $('cbres').innerHTML = r.map(x => `<button class="cmodo cpq" data-i="${x[0]}"><b>${esc(L[x[0]][0])}</b><small>${kmTxt(x[1])}</small></button>`).join('');
      document.querySelectorAll('.cpq').forEach(b => b.onclick = () => desafioSitio(+b.dataset.i));
    }, () => $('cpest').textContent = 'Sem posição. Escreve o nome do sítio.', {enableHighAccuracy: true, timeout: 12000});
  };
  $('cbusca').oninput = () => {
    const t = norm($('cbusca').value); if(t.length < 3){ $('cbres').innerHTML = ''; return; }
    const r = []; for(let i = 0; i < L.length && r.length < 8; i++) if(norm(L[i][0] + ' ' + concL(i)).includes(t)) r.push(i);
    $('cbres').innerHTML = r.map(i => `<button class="cmodo cpq" data-i="${i}"><b>${esc(L[i][0])}</b><small>${esc(concL(i))}</small></button>`).join('');
    document.querySelectorAll('.cpq').forEach(b => b.onclick = () => desafioSitio(+b.dataset.i));
  };
}
function desafioSitio(i){
  const l = L[i];
  const perto = L.map((x, k) => [k, dist(l[6], l[7], x[6], x[7])]).filter(x => x[1] < 12).sort((a, b) => a[1] - b[1]).slice(0, 30).map(x => x[0]);
  const ctx = {modo: 'paragem', di: -1, ci: -1, ep: -1, ru: -1, perto, sitio: i};
  comecar(ctx, {titulo: l[0]});
}

// ---------- a pergunta do dia ----------
function dia(){
  const d = hoje(), feito = P.dia[d];
  if(feito){
    app(`<section class="card"><h3>A pergunta do dia</h3><p>Hoje já jogaste: <b>${feito.s}</b> sementes.</p><p class="cquad">${feito.q}</p>
      <p>Volta amanhã para mais cinco. Entretanto, uma ronda livre?</p><p><button class="vbtn" id="clivre">Ronda livre</button> <button class="vbtn sec" id="cpart">Partilhar</button> <button class="vbtn sec" id="cvolta">Voltar</button></p></section>`);
    $('clivre').onclick = () => comecar({modo: 'casa', di: -1, ci: -1, ep: -1, ru: -1});
    $('cpart').onclick = () => partilhar(`Consegues? ${d.split('-').reverse().slice(0, 2).join('/')} ${feito.q} ${feito.s} sementes. decaminho.pt/consegues/`);
    $('cvolta').onclick = inicio; return;
  }
  const ctx = {modo: 'dia', nv: 2, di: -1, ci: -1, ep: -1, ru: -1};
  const R = mulberry(hashStr('consegues-dia-' + d));
  const qs = ronda(R, ctx, [{n: 'Eu', nv: 2}], 5, true);
  comecar(ctx, {qs, fixo: true, jog: [{n: 'Eu', nv: 2}], titulo: 'Pergunta do dia', fimFn: (total, J) => {
    P.dia[d] = {s: total, q: J.qs.map(q => q._s === 3 ? '🟩' : q._s === 2 ? '🟨' : '⬜').join('')};
    const ks = Object.keys(P.dia).sort(); while(ks.length > 60) delete P.dia[ks.shift()];
    guardar(); dia();
  }});
}

// ---------- dois telemóveis: código partilhado (sem rede) ----------
const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
function novoCodigo(){ let s = ''; for(let i = 0; i < 4; i++) s += LETRAS[Math.floor(Math.random() * LETRAS.length)]; return s; }
function qr(el, texto){ el.innerHTML = ''; if(window.QRCode) new QRCode(el, {text: texto, width: 170, height: 170, correctLevel: QRCode.CorrectLevel.L}); }
function par(cod){
  app(`<section class="card"><h3>Dois telemóveis</h3>
    <p>Cada um joga no seu telemóvel, com <b>as mesmas perguntas</b>. Não precisa de rede: serve no carro, na serra, no estrangeiro.</p>
    <div class="cduas">
      <div><h4>Começar</h4><p><button class="vbtn" id="ccria">Criar um código</button></p><div id="ccod"></div></div>
      <div><h4>Já tenho um código</h4><p><input id="cin" class="cin ccodin" maxlength="4" placeholder="ABCD" autocapitalize="characters" value="${esc(cod || '')}"> <button class="vbtn" id="centra">Entrar</button></p></div>
    </div>
    <p class="note">Preferem ver as respostas um do outro ao vivo? Com rede, usem uma sala: «Conduzir um grupo» num telemóvel e «Entrar numa sala» no outro.</p>
    <h4>O teu nível</h4><div class="cchips" id="cpnv">${NIVEIS.map((n, v) => `<button data-v="${v}" class="${(P.jog[0] || {}).nv === v ? 'on' : ''}">${n[0]}</button>`).join('')}</div>
    <p><button class="vbtn sec" id="cvolta">Voltar</button></p></section>`);
  let nv = (P.jog[0] || {nv: 2}).nv;
  chips('cpnv', v => nv = +v);
  $('cvolta').onclick = inicio;
  $('ccria').onclick = () => { const c = novoCodigo(); $('ccod').innerHTML = `<p class="cbig ccode">${c}</p><div id="cqr"></div><p class="note">O outro escreve o código ou lê o QR. Depois, os dois carregam em «Jogar».</p><button class="vbtn" id="cjp">Jogar</button>`; qr($('cqr'), location.origin + location.pathname + '#par=' + c); $('cjp').onclick = () => jogarPar(c, nv, 1); };
  $('centra').onclick = () => { const c = $('cin').value.toUpperCase().replace(/[^A-Z]/g, ''); if(c.length === 4) jogarPar(c, nv, 1); };
}
function jogarPar(cod, nv, n){
  const ctx = {modo: 'par', nv: 2, di: -1, ci: -1, ep: -1, ru: -1};
  const R = mulberry(hashStr('par-' + cod + '-' + n));
  const qs = ronda(R, ctx, [{n: 'Eu', nv: 2}], 5, true).map(q => { q = Object.assign({}, q); q.ops = null; return fechar(q, NIVEIS[nv][2]); });
  comecar(ctx, {qs, fixo: true, jog: [{n: 'Eu', nv}], titulo: `Código ${cod} · ronda ${n}`, fimFn: (total, J) => {
    app(`<section class="card cfim"><h3>Código ${cod}, ronda ${n}</h3><p class="cbig">${total} sementes</p><p class="cquad">${J.qs.map(q => q._s === 3 ? '🟩' : q._s === 2 ? '🟨' : '⬜').join('')}</p>
      <p>Mostrem os ecrãs um ao outro: quem conseguiu mais? Para continuar, os dois carregam em «Ronda ${n + 1}».</p>
      <p><button class="vbtn" id="cprox">Ronda ${n + 1}</button> <button class="vbtn sec" id="cini">Início</button></p></section>`);
    $('cprox').onclick = () => jogarPar(cod, nv, n + 1); $('cini').onclick = inicio;
  }});
}

// ---------- salas ao vivo (sala.php): conduzir um grupo, ou entrar ----------
let SALA = null;
function pararSala(){ if(SALA && SALA.t) clearTimeout(SALA.t); SALA = null; }
async function pedir(dados, metodo){
  const u = 'sala.php';
  if(metodo === 'GET'){ const r = await fetch(u + '?' + new URLSearchParams(dados), {cache: 'no-store'}); if(r.status === 204) return null; const j = await r.json(); if(!r.ok) throw new Error(j.erro || 'Erro'); return j; }
  const r = await fetch(u, {method: 'POST', body: new URLSearchParams(dados)}); const j = await r.json().catch(() => ({})); if(!r.ok) throw new Error(j.erro || 'Erro'); return j;
}
function perguntasSala(seed, cfg){
  const ctx = {modo: 'sala', nv: cfg.nv | 0, di: cfg.di ?? -1, ci: -1, ep: cfg.ep ?? -1, ru: cfg.ru ?? -1};
  return ronda(mulberry(seed), ctx, [{n: 'Grupo', nv: ctx.nv}], cfg.n || 10, true);
}
function conduzir(){
  app(`<section class="card"><h3>Conduzir um grupo</h3>
    <p>Para professores, guias, festas e jantares: a pergunta aparece no teu ecrã (ou no quadro, ligado ao computador) e cada um responde no seu telemóvel. Precisa de rede. Não guardamos nomes nem nada de quem joga: cada um escolhe uma alcunha ou o nome da equipa.</p>
    <p class="note">Sem cobertura (autocarro na serra)? Usem «Dois telemóveis»: todos com o mesmo código têm as mesmas perguntas, e tu dizes «agora revelem».</p>
    <h4>Nome do jogo (opcional)</h4><p><input id="ctit" class="cin" maxlength="60" placeholder="Ex.: Visita ao Mosteiro da Batalha, 5.º B"></p>
    <h4>Nível do grupo</h4><div class="cchips" id="csnv">${NIVEIS.map((n, v) => `<button data-v="${v}" class="${v === 1 ? 'on' : ''}">${n[0]}</button>`).join('')}</div>
    <h4>Sobre quê?</h4><p><select id="csdi"><option value="-1">Um pouco de tudo</option>${B.d.map((d, j) => `<option value="${j}">Distrito de ${esc(d)}</option>`).join('')}</select>
      <select id="csep"><option value="-1">Todas as épocas</option>${EPOCAS.map((e, k) => `<option value="${k}">${e[0]}</option>`).join('')}</select></p>
    <h4>Quantas perguntas?</h4><div class="cchips" id="csn"><button data-v="5">5</button><button data-v="10" class="on">10</button><button data-v="15">15</button></div>
    <p><button class="vbtn" id="cscria">Criar a sala</button> <button class="vbtn sec" id="cvolta">Voltar</button></p><p class="note" id="csest"></p></section>`);
  let nv = 1, n = 10; chips('csnv', v => nv = +v); chips('csn', v => n = +v);
  $('cvolta').onclick = inicio;
  $('cscria').onclick = async () => {
    const cfg = {nv, n, di: +$('csdi').value, ep: +$('csep').value, titulo: $('ctit').value.trim().slice(0, 60)};
    $('csest').textContent = 'A criar…';
    try { const r = await pedir({a: 'criar', cfg: JSON.stringify(cfg)}); salaAnfitriao(r.s, r.h, r.seed, cfg); }
    catch(e){ $('csest').textContent = 'Não consegui criar a sala (' + e.message + '). Há rede?'; }
  };
}
function salaAnfitriao(s, h, seed, cfg){
  const qs = perguntasSala(seed, cfg);
  SALA = {s, h, seed, cfg, qs, v: 0, st: null, anf: 1, acertos: []};
  const url = location.origin + location.pathname + '#sala=' + s;
  const desenha = () => {
    const st = SALA.st || {q: -1, j: {}, r: {}}, nj = Object.keys(st.j || {}).length;
    if(st.q < 0){
      app(`<section class="card csala"><h3>${esc(cfg.titulo || 'Consegues?')}</h3><p>Entrem em <b>decaminho.pt/consegues</b> → «Entrar numa sala», ou leiam o QR.</p>
        <p class="cbig ccode">${s}</p><div id="cqr"></div>
        <p><b>${nj}</b> ${nj === 1 ? 'jogador' : 'jogadores'}: ${Object.values(st.j || {}).map(esc).join(', ')}</p>
        <p><button class="vbtn" id="cgo" ${nj ? '' : 'disabled'}>Começar</button> <button class="vbtn sec" id="cini">Fechar</button></p></section>`);
      qr($('cqr'), url);
      $('cgo').onclick = () => mandar(0, 0, 0); $('cini').onclick = inicio; return;
    }
    if(st.fim){
      const pct = SALA.acertos.length ? Math.round(SALA.acertos.reduce((a, b) => a + b, 0) / SALA.acertos.length) : 0;
      app(`<section class="card csala cfim"><h3>Fim!</h3><p class="cbig">O grupo acertou ${pct}%</p><ul class="capr">${SALA.qs.map((q, k) => `<li>${icone(q.ru, 16)} ${esc((q.exp || '').split(/(?<=[.!?])\s+/)[0]).slice(0, 160)}${SALA.acertos[k] != null ? ' <small>(' + SALA.acertos[k] + '%)</small>' : ''}</li>`).join('')}</ul>
        <p><button class="vbtn" id="cini">Início</button></p></section>`);
      $('cini').onclick = inicio; return;
    }
    const q = SALA.qs[st.q], resp = (st.r || {})[st.q] || {}, nr = Object.keys(resp).length;
    let corpo = '';
    if(q.t === 'perto'){
      if(st.rev){ const vals = Object.entries(resp).map(([id, v]) => [st.j[id], v, Math.abs(v - q.num)]).sort((a, b) => a[2] - b[2]);
        corpo = `<p class="cbig">${fmt(q.num)}${q.un}</p><p>Mais perto: ${vals.slice(0, 3).map(x => `<b>${esc(x[0])}</b> (${fmt(x[1])})`).join(', ') || 'ninguém respondeu'}</p>`;
        SALA.acertos[st.q] = vals.length ? Math.round(100 * vals.filter(x => (q.log ? Math.abs(Math.log(x[1] / q.num)) <= Math.log(1.3) : x[2] <= q.tol)).length / vals.length) : 0; }
      else corpo = '<p class="note">Cada um escreve o seu palpite no telemóvel.</p>';
    } else {
      const cont = q.ops.map((o, k) => Object.values(resp).filter(v => v === k).length);
      corpo = '<div class="cops cbars">' + q.ops.map((o, k) => { const p = nr ? Math.round(100 * cont[k] / nr) : 0; return `<div class="cop ${st.rev && k === q.ok ? 'certa' : ''}"><span>${String.fromCharCode(65 + k)}</span>${esc(o)}${st.rev ? `<em style="width:${p}%"></em><b class="cpct">${p}%</b>` : ''}</div>`; }).join('') + '</div>';
      if(st.rev) SALA.acertos[st.q] = nr ? Math.round(100 * cont[q.ok] / nr) : 0;
    }
    app(`<section class="cq csala"><div class="ctop"><span>Sala ${s} · pergunta ${st.q + 1} de ${SALA.qs.length}</span><span>${nr} de ${nj} responderam</span></div>
      <p class="cru">${icone(q.ru, 18)} ${RUMOS[q.ru][0]}</p><h3 class="ctxt">${esc(q.txt)}</h3>${corpo}
      ${st.rev ? `<div class="cexp"><p>${esc(q.exp || '')}</p></div>` : ''}
      <p class="cajudas"><button class="cajuda" id="couv">▶ Ouvir</button></p>
      <p>${st.rev ? `<button class="vbtn" id="cnx">${st.q + 1 < SALA.qs.length ? 'Seguinte' : 'Terminar'}</button>` : '<button class="vbtn" id="crv">Revelar</button>'}</p></section>`);
    $('couv').onclick = () => falar(st.rev ? q.exp : textoParaVoz(q));
    if(st.rev) $('cnx').onclick = () => st.q + 1 < SALA.qs.length ? mandar(st.q + 1, 0, 0) : mandar(st.q, 1, 1);
    else $('crv').onclick = () => mandar(st.q, 1, 0);
  };
  async function mandar(q, rev, fim){ try { SALA.st = await pedir({a: 'mandar', s, h, q, rev, fim}); SALA.v = SALA.st.v; desenha(); } catch(e){ alertaCurto(e.message); } }
  SALA.desenha = desenha;
  desenha(); sondar();
}
async function sondar(){
  if(!SALA) return;
  try { const st = await pedir({a: 'ver', s: SALA.s, v: SALA.v}, 'GET'); if(st && SALA){ const mudouQ = !SALA.st || SALA.st.q !== st.q || SALA.st.rev !== st.rev || SALA.st.fim !== st.fim; SALA.st = st; SALA.v = st.v; if(SALA.anf || mudouQ) SALA.desenha(); } }
  catch(e){ if(SALA && /existe/.test(e.message)){ app('<section class="card"><p>Esta sala já acabou.</p><button class="vbtn" id="cini">Início</button></section>'); $('cini').onclick = inicio; SALA = null; return; } }
  if(SALA) SALA.t = setTimeout(sondar, SALA.anf ? 1500 : 2000);
}
function entrar(cod){
  app(`<section class="card"><h3>Entrar numa sala</h3><p><input id="csc" class="cin ccodin" maxlength="4" placeholder="ABCD" autocapitalize="characters" value="${esc(cod)}"></p>
    <p><input id="csn" class="cin" maxlength="24" placeholder="A tua alcunha ou o nome da equipa"></p>
    <p><button class="vbtn" id="cse">Entrar</button> <button class="vbtn sec" id="cvolta">Voltar</button></p><p class="note" id="csest"></p></section>`);
  $('cvolta').onclick = inicio;
  $('cse').onclick = async () => {
    const s = $('csc').value.toUpperCase().replace(/[^A-Z]/g, ''), n = $('csn').value.trim() || 'Jogador';
    if(s.length !== 4){ $('csest').textContent = 'O código tem 4 letras.'; return; }
    $('csest').textContent = 'A entrar…';
    try { const r = await pedir({a: 'entrar', s, n}); salaJogador(s, r.id, n, r.seed, r.cfg); }
    catch(e){ $('csest').textContent = e.message; }
  };
}
function salaJogador(s, id, nome, seed, cfg){
  const qs = perguntasSala(seed, cfg);
  SALA = {s, id, v: 0, st: null, anf: 0, qs, sem: 0, resp: {}};
  SALA.desenha = () => {
    const st = SALA.st; if(!st) return;
    if(st.q < 0){ app(`<section class="card"><h3>${esc(cfg.titulo || 'Consegues?')}</h3><p>Olá, <b>${esc(nome)}</b>! Espera que comece…</p></section>`); return; }
    if(st.fim){ P.sem += SALA.sem; P.rondas++; guardar(); app(`<section class="card cfim"><h3>Fim!</h3><p class="cbig">${SALA.sem} sementes</p><p><button class="vbtn" id="cini">Início</button></p></section>`); $('cini').onclick = inicio; pararSala(); return; }
    const q = qs[st.q], minha = SALA.resp[st.q];
    let corpo;
    if(st.rev){
      const certo = q.t === 'perto' ? (minha != null && Math.abs(minha - q.num) <= (q.tol || q.num * .3)) : minha === q.ok;
      if(SALA.contada !== st.q){ SALA.contada = st.q; SALA.sem += minha == null ? 1 : certo ? 3 : 1; }
      corpo = `<p class="cmsg ${certo ? 'ok' : ''}">${certo ? pick(Math.random, BOM) : 'Era: ' + esc(q.t === 'perto' ? fmt(q.num) + q.un : q.ops[q.ok])}</p><div class="cexp"><p>${esc(q.exp || '')}</p></div><p class="note">Espera pela pergunta seguinte.</p>`;
    } else if(minha != null) corpo = '<p class="cmsg">Resposta enviada. Espera que revelem.</p>';
    else if(q.t === 'perto') corpo = `<p><input id="cpn" type="number" inputmode="numeric" class="cin" placeholder="O teu palpite"> <button class="vbtn" id="cpe">Enviar</button></p>`;
    else corpo = '<div class="cops">' + q.ops.map((o, k) => `<button class="cop" data-k="${k}"><span>${String.fromCharCode(65 + k)}</span>${esc(o)}</button>`).join('') + '</div>';
    app(`<section class="cq"><div class="ctop"><span>Sala ${s} · ${st.q + 1} de ${qs.length}</span><span>${SALA.sem} sementes</span></div><p class="cru">${icone(q.ru, 18)} ${RUMOS[q.ru][0]}</p><h3 class="ctxt">${esc(q.txt)}</h3>${corpo}</section>`);
    const env = async v => { try { await pedir({a: 'responder', s, id, q: st.q, r: v}); SALA.resp[st.q] = v; SALA.desenha(); } catch(e){ alertaCurto('Não chegou: ' + e.message); } };
    document.querySelectorAll('.cop').forEach(b => b.onclick = () => env(+b.dataset.k));
    const pe = $('cpe'); if(pe) pe.onclick = () => { const v = parseInt($('cpn').value, 10); if(!isNaN(v)) env(v); };
  };
  app('<section class="card"><p>A entrar…</p></section>');
  sondar();
}


// ---------- entrada pela ligação ----------
function rota(){
  const h = location.hash.slice(1), [k, v] = h.split('=');
  if(k === 'par' && v) return par(v.toUpperCase());
  if(k === 'sala' && v) return entrar(v.toUpperCase());
  if(k === 'sitio' && v) return paragem(v);
  if(k === 'dia') return dia();
  if(k === 'carro') return preparar('carro');
  if(k === 'casa') return preparar('casa');
  if(k === 'grupo') return conduzir();
  inicio();
}
window.addEventListener('hashchange', () => { if(!J || !document.querySelector('.cq')) rota(); });
rota();
})();
