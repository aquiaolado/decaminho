// Página «O meu caminho» (18 nov 2026). Usa meu.js (MEU) e os dados do passaporte deste aparelho.
// Diário pesquisável com «Há um ano estavas em…», categorias, títulos por terra, favorito por concelho, raros, escondidos, conversas.
(function(){
const $=id=>document.getElementById(id), {RARIDADE,ESCONDIDOS,TITULO,FAVORITO,CONVERSA,FIM,linha,chave,ler,esc}=MEU;
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{}, PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{};
const nome=r=>PN[r[8]]||r[0];
const KNOWN=ler('dc_known',[]), HIST=ler('dc_hist',{}), RIT=ler('dc_ritmo',{km:0});
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const FAM=[['Castelos e muralhas',/castelo|muralha|fortaleza|forte\b|torre|baluarte/],['Igrejas e capelas',/igreja|capela|ermida|s[eé]\b|santu[aá]rio|bas[ií]lica|matriz/],['Conventos e mosteiros',/convento|mosteiro/],
  ['Pelourinhos e cruzeiros',/pelourinho|cruzeiro/],['Antas e arqueologia',/anta|dolmen|menir|castro|ru[ií]nas|romana|necr[oó]pole|arqueol/],['Pontes e aquedutos',/ponte|aqueduto/],['Fontes e chafarizes',/fonte|chafariz/],
  ['Palácios, solares e casas',/pal[aá]cio|solar|casa|pa[cç]o|quinta/],['Lojas, cafés e mercados',/loja|caf[eé]|farm[aá]cia|mercado|confeitaria|livraria|restaurante|bar hist/],['Paisagem e curiosidades',/lagoa|paisagem|aldeia|escultura|praia|serra|miradouro|monumento/]];
const familia=r=>{ const t=norm(r[0]+' '+r[3]); for(const [n,rx] of FAM) if(rx.test(t)) return n; return 'Outros sítios'; };
// itens do diário: [linha, data]
const ITENS=KNOWN.map(k=>({k,r:linha(k),t:HIST[k]||0})).filter(x=>x.r).sort((a,b)=>b.t-a.t);
const dataPt=t=>t?new Date(t).toLocaleDateString('pt-PT',{weekday:'long',day:'numeric',month:'long',year:'numeric'}):'Sem data (marcado antes do diário)';

// ---------- há um ano ----------
(function(){ const h=new Date(), out=[];
  for(const x of ITENS){ if(!x.t) continue; const d=new Date(x.t); const anos=h.getFullYear()-d.getFullYear(); if(anos<1) continue;
    const a=new Date(h.getFullYear(),d.getMonth(),d.getDate()); if(Math.abs(a-new Date(h.getFullYear(),h.getMonth(),h.getDate()))<=3*864e5) out.push({x,anos}); }
  if(!out.length) return; const o=out[0], same=out.filter(y=>y.anos===o.anos).map(y=>nome(y.x.r));
  $('mhaum').innerHTML=`<div class="haum"><div>Há ${o.anos===1?'um ano':o.anos+' anos'}, por estes dias, estavas em</div><b>${esc(o.x.r[4]||nome(o.x.r))}</b><div>${esc(same.slice(0,4).join(' · '))}</div></div>`; })();

// ---------- números ----------
const concs={}; for(const x of ITENS){ const c=x.r[4]; if(c) (concs[c]=concs[c]||[]).push(x); }
const totalConc={}; for(const r of RAW.d) if(r[4]) totalConc[r[4]]=(totalConc[r[4]]||0)+1;
const PAS=FIM.passeios(), ACH=ESCONDIDOS.achados(), SER=MEU.SERIE.estado();
$('mnum').innerHTML=[[ITENS.length,ITENS.length===1?'sítio no diário':'sítios no diário'],[Object.keys(concs).length,'concelhos onde paraste'],
  [RIT.km>=1?Math.round(RIT.km)+' km':'—','a pé, medidos pelo GPS'],[SER.esta+' de 3','sítios novos esta semana'],[SER.semanas,SER.semanas===1?'semana seguida (falhar uma não conta)':'semanas seguidas (falhar uma não conta)'],[PAS.length,PAS.length===1?'passeio terminado':'passeios terminados'],[Object.keys(ACH).length,'selos escondidos']]
  .map(([b,s])=>`<div><b>${b}</b><span>${s}</span></div>`).join('');

// ---------- diário ----------
const passeiosPorDia={}; for(const p of PAS) (passeiosPorDia[p.d]=passeiosPorDia[p.d]||[]).push(p);
function diario(q){ const nq=norm(q).trim(), ws=nq.split(/\s+/).filter(Boolean); const fav=FAVORITO.todos();
  const L=ITENS.filter(x=>{ if(!ws.length) return true; const d=x.t?new Date(x.t):null;
    const txt=norm([nome(x.r),x.r[0],x.r[3],x.r[4],x.r[11],familia(x.r),d?MESES[d.getMonth()]+' '+d.getFullYear():'',RARIDADE.nome(RARIDADE.nivel(x.r))].join(' '));
    return ws.every(w=>txt.includes(w)); });
  if(!ITENS.length) return '<p class="note">Ainda não marcaste nenhum sítio como visto. Num passeio, carrega em «visto» em cada paragem (com o GPS ligado marcamos sozinhos quando lá chegas). O teu diário vai-se enchendo aqui.</p><p><a href="../#ir=pe">Fazer um passeio a pé</a> · <a href="../dia/">Jogos do dia</a></p>';
  if(!L.length) return '<p class="note">Nada no diário com essas palavras.</p>';
  let h='', dia=null, n=0;
  for(const x of L){ if(n++>300){ h+=`<p class="note">E mais ${L.length-300}. Procura para afinar.</p>`; break; }
    const dd=x.t?new Date(x.t).toISOString().slice(0,10):'';
    if(dd!==dia){ dia=dd; h+=`<div class="dia">${esc(dataPt(x.t))}</div>`;
      for(const p of (passeiosPorDia[dd]||[])) h+=`<div class="pas">🚶 Passeio${p.terra?' em '+esc(p.terra):''}: ${FIM.fmtMin(p.min)}${p.km>=.1?', '+p.km.toLocaleString('pt-PT')+' km':''}, ${p.n} ${p.n===1?'paragem':'paragens'} <button type="button" class="btnp" data-pp="${PAS.indexOf(p)}">✉️ Postal</button></div>`; }
    const c=x.r[4]||'', ehFav=fav[c]===x.k, rar=RARIDADE.nivel(x.r);
    h+=`<div class="it"><div class="x"><div class="n">${esc(nome(x.r))} ${RARIDADE.selo(rar)}</div><div class="w">${esc([x.r[3],c].filter(Boolean).join(' · '))}${ACH[x.k]?' · 🔎 selo escondido':''}</div></div>${c?`<button type="button" data-fav="${esc(x.k)}" aria-label="${ehFav?'Tirar dos favoritos':'Escolher como favorito de '+esc(c)}" title="${ehFav?'O teu favorito em '+esc(c):'Favorito de '+esc(c)+' (só um por concelho)'}">${ehFav?'★':'☆'}</button>`:''}</div>`; }
  return h; }
function verDiario(){ $('mdiario').innerHTML=diario($('mq').value); }
$('mq').oninput=verDiario;
document.addEventListener('click',e=>{ const f=e.target.closest('[data-fav]'); if(f){ const r=linha(f.dataset.fav); if(!r) return;
    const antes=FAVORITO.de(r[4]); if(antes&&antes!==f.dataset.fav&&!confirm('Já tens um favorito em '+r[4]+': '+nome(linha(antes)||[antes])+'. Trocar por '+nome(r)+'?')) return;
    FAVORITO.marcar(r[4],f.dataset.fav); verDiario(); verFav(); return; }
  const p=e.target.closest('[data-pp]'); if(p){ FIM.postal(PAS[+p.dataset.pp]); return; }
  const c=e.target.closest('[data-cat]'); if(c){ $('mq').value=c.dataset.cat; verDiario(); $('mq').scrollIntoView({behavior:'smooth',block:'center'}); } });
verDiario();

// ---------- categorias ----------
(function(){ if(!ITENS.length){ $('mcat').innerHTML='<p class="note">Aparecem quando tiveres sítios no diário.</p>'; return; }
  const c={}; for(const x of ITENS){ const f=familia(x.r); c[f]=(c[f]||0)+1; }
  const L=Object.entries(c).sort((a,b)=>b[1]-a[1]), mx=L[0][1];
  const falta=FAM.map(f=>f[0]).filter(f=>!c[f]);
  $('mcat').innerHTML=L.map(([f,n])=>`<button type="button" class="cat" data-cat="${esc(f.split(/[ ,]/)[0].toLowerCase())}"><b>${esc(f)}</b> <span class="note">${n}</span><div class="bar"><i style="width:${Math.round(100*n/mx)}%"></i></div></button>`).join('')
    +(falta.length?`<p class="note" style="margin-top:8px">Ainda não paraste em: ${esc(falta.join(', ').toLowerCase())}. Há sempre um perto.</p>`:''); })();

// ---------- terras ----------
(function(){ const L=Object.entries(concs).sort((a,b)=>b[1].length-a[1].length);
  if(!L.length){ $('mterras').innerHTML='<p class="note">A primeira paragem dá-te logo o título «De passagem».</p>'; return; }
  $('mterras').innerHTML=L.slice(0,40).map(([c,xs])=>{ const n=xs.length, T=TITULO.de(n,totalConc[c]); const prox=T.prox?`faltam ${T.prox.m-n} para «${T.prox.nome}»`:'o título mais alto';
    const A=MEU.ANEIS.de(c); return `<div class="it">${A?MEU.ANEIS.svg(A):''}<div class="x"><div class="n">${esc(c)}: ${esc(T.t||'')}</div><div class="w">${n} de ${totalConc[c]||n} sítios · ${prox}</div>${T.prox?`<div class="bar"><i style="width:${Math.round(100*n/T.prox.m)}%"></i></div>`:''}</div></div>`; }).join('')
    +(L.length>40?`<p class="note">E mais ${L.length-40} terras.</p>`:''); })();

// ---------- favoritos ----------
function verFav(){ const f=Object.entries(FAVORITO.todos()).map(([c,k])=>({c,r:linha(k)})).filter(x=>x.r);
  $('mfav').innerHTML=f.length?f.map(x=>`<div class="it"><div class="x"><div class="n">★ ${esc(nome(x.r))}</div><div class="w">O teu favorito em ${esc(x.c)}${PQ[x.r[8]]?' · '+esc(PQ[x.r[8]].slice(0,110))+'…':''}</div></div><a href="../#ponto=${x.r[1]},${x.r[2]},${encodeURIComponent(nome(x.r))}" style="align-self:center">Ver</a></div>`).join('')
    :'<p class="note">Ainda não escolheste nenhum.</p>'; }
verFav();

// ---------- raros ----------
(function(){ const L=ITENS.map(x=>({x,n:RARIDADE.nivel(x.r)})).filter(y=>y.n>=2).sort((a,b)=>b.n-a.n);
  const tot=[0,0,0,0]; ITENS.forEach(x=>tot[RARIDADE.nivel(x.r)]++);
  $('mrar').innerHTML=`<p class="note">${[3,2,1].map(i=>`${RARIDADE.info(i).e} ${RARIDADE.nome(i)}: <b>${tot[i]}</b>`).join(' · ')}</p>`
    +(L.length?L.slice(0,20).map(y=>`<div class="it"><div class="x"><div class="n">${esc(nome(y.x.r))} ${RARIDADE.selo(y.n)}</div><div class="w">${esc(y.x.r[4]||'')}</div></div></div>`).join(''):'<p class="note">Ainda nenhum raro. Experimenta uma ermida no monte ou uma anta no meio do campo.</p>'); })();

// ---------- escondidos ----------
(function(){ const L=ESCONDIDOS.lista(), ach=Object.entries(ACH).map(([k,d])=>({r:linha(k),d})).filter(x=>x.r);
  let h=`<p class="note">Encontraste <b>${ach.length}</b> de ${L.length} no país.</p>`+ach.map(x=>`<div class="it"><div class="x"><div class="n">🔎 ${esc(nome(x.r))}</div><div class="w">${esc(x.r[4]||'')} · encontrado a ${x.d.split('-').reverse().join('/')}</div></div></div>`).join('');
  const pis=Object.keys(concs).map(c=>({c,p:ESCONDIDOS.pistas(c)})).filter(x=>x.p.length).slice(0,6);
  if(pis.length) h+='<p style="margin-top:10px"><b>Pistas nas tuas terras</b></p>'+pis.map(x=>`<p class="note">Em ${esc(x.c)} há ${x.p.length===1?'um escondido':x.p.length+' escondidos'}: ${esc(x.p.slice(0,2).join('; '))}.</p>`).join('');
  $('mesc').innerHTML=h; })();

// ---------- conversas ----------
(function(){ const cs=Object.keys(concs).slice(0,8); if(!cs.length){ $('mconv').innerHTML='<p class="note">Aparecem quando parares numa terra.</p>'; return; }
  $('mconv').innerHTML=cs.map(c=>{ const f=CONVERSA.feitas(c); return `<div class="it"><div class="x"><div class="n">${esc(c)}</div>${CONVERSA.de(c).map((q,i)=>`<label class="chk"><input type="checkbox" data-conv="${esc(c)}" data-i="${i}" ${f[i]?'checked':''}><span>${esc(q)}</span></label>`).join('')}</div></div>`; }).join('');
  $('mconv').addEventListener('change',e=>{ const i=e.target.closest('[data-conv]'); if(i) CONVERSA.marcar(i.dataset.conv,+i.dataset.i); }); })();
})();
