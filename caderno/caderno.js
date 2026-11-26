// O teu caderno (24 nov 2026): o ecrã «Caderno» das maquetas da entrada «Onde estás agora?» (decaminho #267).
// Um só ecrã com três números (sítios vistos, concelhos, selos) e cinco partes: Diário, Mapa, Selos, Quero ver e Guardados.
// Bloco 9 (24 nov 2026): parte «Quero ver» (querover.js) e «Levar o caderno para outro aparelho» (levar.js).
// Junta o que já existe neste aparelho (localStorage): dc_known/dc_hist (vistos), dc_passeios, dc_selos, dc_escondidos,
// dc_santos, dc_esquemas, dc_descobrir, dc_favoritos, dc_visita, dc_perc_guardados, dc_palavras. Não grava nada de novo
// além da última parte aberta (dc_caderno_parte). O pormenor continua em meu/, descobrir/, passaporte/ e palavras/.
(function(){
'use strict';
const $=id=>document.getElementById(id);
// chegada de uma ligação «levar o caderno» (levar.js): junta e recarrega antes de desenhar
if(/^#levar=/.test(location.hash)&&window.DCLEVAR){ DCLEVAR.chegada(); return; }
const M=window.MEU||{}, ler=M.ler||((k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } });
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().trim();
const slug=s=>norm(s).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const n=x=>Number(x).toLocaleString('pt-PT');
const pl=(x,a,b)=>n(x)+' '+(x===1?a:b);
const R=(typeof RAW!=='undefined'&&RAW.d)||[];
const IDX=new Map(); for(const r of R) IDX.set(r[0]+'|'+r[1],r);
const PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{};
const nome=r=>PN[r[8]]||r[0];
const ver=r=>'../#ponto='+r[1]+','+r[2]+','+encodeURIComponent(nome(r));
const DIAS=['Domingo','Segunda','Terça','Quarta','Quinta','Sexta','Sábado'];
const dIso=t=>{ const d=new Date(t); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); };
const dPt=iso=>{ const [a,m,d]=String(iso).split('-').map(Number); if(!a) return ''; const x=new Date(a,m-1,d), h=new Date(); h.setHours(0,0,0,0);
  const dd=Math.round((h-x)/864e5); if(dd===0) return 'Hoje'; if(dd===1) return 'Ontem'; if(dd>1&&dd<7) return DIAS[x.getDay()];
  return x.toLocaleDateString('pt-PT',{day:'numeric',month:'short',year:dd>300?'numeric':undefined}).replace('.',''); };

// ---------- dados ----------
const KNOWN=ler('dc_known',[]), HIST=ler('dc_hist',{});
const ITENS=KNOWN.map(k=>({k,r:IDX.get(k),t:HIST[k]||0})).filter(x=>x.r).sort((a,b)=>b.t-a.t);
const SELOS=ler('dc_selos',{}), ACH=ler('dc_escondidos',{}), SANTOS=ler('dc_santos',{}), ESQ=ler('dc_esquemas',{});
const PAS=ler('dc_passeios',[]), MAN=ler('dc_descobrir',{c:{},f:{}})||{}, FAV=ler('dc_favoritos',{})||{};
const NOTAS=ler('dc_visita',{}), PERC=ler('dc_perc_guardados',[]), PAL=ler('dc_palavras',{});
const concs=new Map(); for(const x of ITENS){ const c=x.r[4]; if(c){ if(!concs.has(c)) concs.set(c,[]); concs.get(c).push(x); } }
const concTodos=new Set([...concs.keys()].map(norm)); for(const c in (MAN.c||{})) concTodos.add(norm(c));
const nSelos=Object.keys(SELOS).length+Object.keys(ACH).length+Object.keys(SANTOS).length;

// ---------- números ----------
$('cnum').innerHTML=[[ITENS.length,ITENS.length===1?'sítio visto':'sítios vistos'],[concTodos.size,concTodos.size===1?'concelho':'concelhos'],[nSelos,nSelos===1?'selo':'selos']]
  .map(([b,s])=>`<div><b>${n(b)}</b><span>${s}</span></div>`).join('');
if(ITENS.length&&ITENS[0].t){ const x=ITENS[0]; $('cult').innerHTML=`Da última vez ficaste em <b>${esc(x.r[4]||nome(x.r))}</b>: ${esc(nome(x.r))}.`; $('cult').hidden=false; }

// ---------- diário ----------
// entradas do diário: um cartão por dia e por terra; passeios, selos, notas e percursos guardados entram no dia em que aconteceram
function diario(){
  const dias=new Map(), dia=d=>{ if(!dias.has(d)) dias.set(d,{terras:new Map(),pas:[],selos:[],notas:[],perc:[]}); return dias.get(d); };
  for(const x of ITENS){ if(!x.t) continue; const D=dia(dIso(x.t)), c=x.r[4]||''; if(!D.terras.has(c)) D.terras.set(c,[]); D.terras.get(c).push(x); }
  for(const p of PAS) if(p&&p.d) dia(String(p.d).slice(0,10)).pas.push(p);
  for(const [s,d] of Object.entries(SELOS)) if(d) dia(String(d).slice(0,10)).selos.push('«'+s+'»');
  for(const [k,d] of Object.entries(ACH)){ const r=IDX.get(k); if(d) dia(String(d).slice(0,10)).selos.push('escondido em '+(r?nome(r):'sítio raro')); }
  for(const v of Object.values(NOTAS)) if(v&&v.t) dia(String(v.t).slice(0,10)).notas.push(v);
  for(const p of PERC) if(p&&p.d) dia(String(p.d).slice(0,10)).perc.push(p);
  const L=[...dias.entries()].sort((a,b)=>b[0].localeCompare(a[0]));
  const semData=ITENS.filter(x=>!x.t);
  if(!L.length&&!semData.length) return `<div class="cad-c"><b>O teu caderno ainda está em branco</b><span>Enche-se sozinho: num passeio, carrega em «visto» em cada paragem (com o GPS ligado marcamos quando lá chegas). Em casa, marca as terras onde já estiveste no mapa por descobrir.</span></div>
    <p class="cad-mais"><a href="../#ir=pe">Fazer um passeio a pé</a> · <a href="../descobrir/">Marcar as terras onde já estive</a></p>`;
  let h='', cart=0;
  for(const [d,D] of L){ if(cart>=40) break;
    const quando=dPt(d), sobra={selos:D.selos.slice()};
    for(const [c,xs] of D.terras){ cart++;
      const ps=D.pas.filter(p=>!p.terra||norm(p.terra)===norm(c)); D.pas=D.pas.filter(p=>!ps.includes(p));
      const nomes=xs.slice(0,3).map(x=>nome(x.r)).join(', ')+(xs.length>3?' e mais '+(xs.length-3):'');
      const sub=[];
      for(const p of ps) sub.push('passeio de '+(M.FIM?M.FIM.fmtMin(p.min||0):(p.min||0)+' min')+(p.km>=.1?', '+n(Math.round(p.km*10)/10)+' km':''));
      if(sobra.selos.length){ sub.push((sobra.selos.length===1?'selo ':'selos ')+sobra.selos.join(', ')); sobra.selos=[]; }
      if(!sub.length) sub.push(pl(xs.length,'sítio','sítios'));
      const um=xs.length===1?xs[0].r:null;
      h+=`<${um?`a href="${ver(um)}"`:'div'} class="cad-c"><small>${esc(quando)}${c?' · '+esc(c):''}</small><b>${esc(nomes)}</b><span>${esc(sub.join(' · '))}</span></${um?'a':'div'}>`; }
    for(const p of D.pas){ cart++; h+=`<div class="cad-c"><small>${esc(quando)}${p.terra?' · '+esc(p.terra):''}</small><b>Passeio a pé${p.terra?' em '+esc(p.terra):''}</b><span>${esc((M.FIM?M.FIM.fmtMin(p.min||0):(p.min||0)+' min')+(p.km>=.1?', '+n(Math.round(p.km*10)/10)+' km':'')+', '+pl(p.n||0,'paragem','paragens'))}</span></div>`; }
    if(sobra.selos.length){ cart++; h+=`<div class="cad-c"><small>${esc(quando)}</small><b>${sobra.selos.length===1?'Ganhaste um selo':'Ganhaste '+n(sobra.selos.length)+' selos'}</b><span>${esc(sobra.selos.slice(0,4).join(', '))}</span></div>`; }
    for(const v of D.notas){ cart++; h+=`<div class="cad-c"><small>${esc(quando)} · nota da visita</small><b>${esc(v.nome||'Uma nota')}</b><span>${esc(String(v.n||'').slice(0,140))}</span></div>`; }
    for(const p of D.perc){ cart++; h+=`<a class="cad-c" href="../percurso/#${encodeURIComponent(p.id)}"><small>${esc(quando)} · em casa</small><b>Guardaste: «${esc(p.n)}»</b><span>Para levar na próxima ida, mesmo sem rede</span></a>`; }
  }
  if(semData.length) h+=`<div class="cad-c"><small>Antes do diário</small><b>${esc(semData.slice(0,3).map(x=>nome(x.r)).join(', '))}${semData.length>3?' e mais '+n(semData.length-3):''}</b><span>Marcados antes de o diário guardar as datas</span></div>`;
  h+=`<p class="cad-mais"><a href="../meu/">O diário todo, com procura, terras e favoritos</a></p>`;
  return h; }

// ---------- mapa ----------
function decPoly(t){ const out=[]; let i=0,la=0,lo=0; while(i<t.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=t.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } out.push([la/1e4,lo/1e4]); } return out; }
function mapa(){
  const tot=(typeof CONCELHOS!=='undefined')?CONCELHOS.c.length:308;
  let h=`<p class="note" style="margin:0 0 10px">${n(concTodos.size)} de ${n(tot)} concelhos com cor. Ganha cor o concelho onde marcaste um sítio como visto ou que marcaste à mão no mapa por descobrir.</p>`;
  if(typeof CONCELHOS!=='undefined'){
    // só o continente no desenho (as ilhas ficariam minúsculas); as ilhas contam no texto
    const W=300, la0=36.9, la1=42.2, lo0=-9.6, lo1=-6.15, k=Math.cos(39.5*Math.PI/180), sx=W/((lo1-lo0)*k), H=Math.round((la1-la0)*sx);
    const P=(la,lo)=>((lo-lo0)*k*sx).toFixed(1)+' '+((la1-la)*sx).toFixed(1);
    let paths='', ilhas=0, ilhasV=0;
    for(const c of CONCELHOS.c){ const v=concTodos.has(norm(c[0]));
      if(c[3]<-10){ ilhas++; if(v) ilhasV++; continue; }
      const d=c[5].map(decPoly).map(an=>'M'+an.map(([a,b])=>P(a,b)).join('L')+'Z').join('');
      paths+=`<path class="co${v?' v':''}" d="${d}"><title>${esc(c[0])}${v?' (já lá estiveste)':''}</title></path>`; }
    let pts=''; const vistos=new Set();
    for(const x of ITENS){ const [a,b]=[x.r[1],x.r[2]]; if(b<-10) continue; const key=Math.round(a*50)+':'+Math.round(b*50); if(vistos.has(key)) continue; vistos.add(key);
      const [px,py]=P(a,b).split(' '); pts+=`<circle class="pt" cx="${px}" cy="${py}" r="2.2"/>`; }
    h+=`<div class="cad-mapa"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Mapa de Portugal continental com ${n(concTodos.size)} concelhos onde já estiveste">${paths}${pts}</svg>
      <p class="cad-leg"><span><i style="background:var(--acc)"></i>Já lá estiveste</span><span><i style="background:var(--acc2);border-radius:50%"></i>Sítios vistos</span><span><i style="background:var(--soft);border:1px solid var(--line)"></i>Por descobrir</span></p></div>`;
    if(ilhas) h+=`<p class="note">Açores e Madeira: ${n(ilhasV)} de ${n(ilhas)} concelhos.</p>`;
  }
  const L=[...concs.entries()].sort((a,b)=>b[1].length-a[1].length).slice(0,8);
  if(L.length){ h+='<h3 class="cad-h">As tuas terras</h3>';
    h+=L.map(([c,xs])=>{ const T=M.TITULO?M.TITULO.de(xs.length,0):null; return `<a class="cad-c" href="../terras/${slug(c)}/"><b>${esc(c)}</b><span>${pl(xs.length,'sítio visto','sítios vistos')}${T&&T.t?' · '+esc(T.t):''}</span></a>`; }).join(''); }
  h+=`<p class="cad-mais"><a href="../descobrir/">Abrir o mapa por descobrir: freguesias, marcar à mão e desafiar um amigo</a></p>`;
  return h; }

// ---------- selos ----------
function selos(){
  let h='';
  const S=Object.entries(SELOS).sort((a,b)=>String(b[1]).localeCompare(String(a[1])));
  h+=`<h3 class="cad-h" style="margin-top:0">Do passaporte</h3>`;
  h+=S.length?`<div class="cad-sel">${S.slice(0,24).map(([s,d])=>`<div class="cad-c"><small>${esc(dPt(String(d).slice(0,10)))}</small><b>${esc(s)}</b></div>`).join('')}</div>${S.length>24?`<p class="note">E mais ${n(S.length-24)}.</p>`:''}`
    :`<p class="note">Os selos ganham-se quando vês todos os sítios de uma coleção (os castelos de uma terra, uma série, um caminho).</p>`;
  const A=Object.entries(ACH).map(([k,d])=>({r:IDX.get(k),d})).filter(x=>x.r);
  h+=`<h3 class="cad-h">Escondidos</h3>`+(A.length?A.map(x=>`<a class="cad-c" href="${ver(x.r)}"><small>${esc(dPt(String(x.d).slice(0,10)))} · ${esc(x.r[4]||'')}</small><b>${esc(nome(x.r))}</b></a>`).join('')
    :`<p class="note">Não aparecem em lado nenhum: só se revelam quando passas a menos de 150 metros, com o GPS ligado. Há cerca de ${n(M.ESCONDIDOS?M.ESCONDIDOS.lista().length:400)} no país.</p>`);
  const SA=Object.values(SANTOS).filter(Boolean);
  h+=`<h3 class="cad-h">Cartas dos santos</h3>`+(SA.length?`<div class="cad-sel">${SA.slice(0,24).map(s=>`<div class="cad-c"><small>${esc(dPt(String(s.t||'').slice(0,10)))}</small><b>${esc(s.nome||'Santo')}</b></div>`).join('')}</div>`
    :`<p class="note">Ganham-se ao encontrar um santo num monumento. <a href="../palavras/#santos">Ver os santos</a></p>`);
  const nE=Object.keys(ESQ).length; if(nE) h+=`<p class="note">E ${pl(nE,'esquema completo','esquemas completos')} em «Ler um monumento».</p>`;
  h+=`<p class="cad-mais"><a href="../passaporte/">Abrir o passaporte e as coleções</a></p>`;
  return h; }

// ---------- guardados ----------
function guardados(){
  let h='', algo=false;
  if(PERC.length){ algo=true; h+=`<h3 class="cad-h" style="margin-top:0">Percursos para levar</h3>`+PERC.slice(0,12).map(p=>`<a class="cad-c" href="../percurso/#${encodeURIComponent(p.id)}"><small>${esc(dPt(p.d))}</small><b>${esc(p.n)}</b><span>Funciona sem rede</span></a>`).join(''); }
  const F=Object.entries(FAV).map(([c,k])=>({c,r:IDX.get(k)})).filter(x=>x.r);
  if(F.length){ algo=true; h+=`<h3 class="cad-h">Favoritos, um por terra</h3>`+F.map(x=>`<a class="cad-c" href="${ver(x.r)}"><small>${esc(x.c)}</small><b>★ ${esc(nome(x.r))}</b></a>`).join(''); }
  const N=Object.values(NOTAS).filter(v=>v&&v.n).sort((a,b)=>String(b.t).localeCompare(String(a.t)));
  if(N.length){ algo=true; h+=`<h3 class="cad-h">Notas da visita</h3>`+N.slice(0,12).map(v=>`<div class="cad-c"><small>${esc(dPt(v.t))}</small><b>${esc(v.nome||'')}</b><span>${esc(String(v.n).slice(0,160))}</span></div>`).join(''); }
  const RU=ler('dc_ruas',[]); // «A tua rua» (26 nov 2026)
  if(RU.length){ algo=true; h+=`<h3 class="cad-h">Ruas guardadas</h3>`+RU.slice(0,20).map(r=>`<a class="cad-c" href="../rua/#${esc(r.i)}"><small>${esc(dPt(r.t))} · ${esc(r.z||'')}</small><b>${esc(r.n)}</b></a>`).join(''); }
  const nP=Object.keys(PAL).length;
  h+=`<h3 class="cad-h"${algo?'':' style="margin-top:0"'}>A minha visita</h3>
    <a class="cad-c" href="../palavras/#minhas"><b>Palavras que já conheces</b><span>${nP?pl(nP,'palavra','palavras'):'Ainda nenhuma: aprendes ao ver um monumento'}</span></a>
    <a class="cad-c" href="../palavras/#album"><b>Álbum de fotos</b><span>As tuas fotos, guardadas neste aparelho</span></a>`;
  if(!algo) h+=`<p class="note">Guarda um percurso para levar sem rede, escolhe um favorito no diário ou escreve uma nota na visita, ou guarda a tua rua em «A tua rua», e aparece aqui.</p>`;
  return h; }

// ---------- quero ver (bloco 9, R3) ----------
function querover(){
  const Q=window.DCQUERO?DCQUERO.lista():[];
  let h=`<h3 class="cad-h" style="margin-top:0">Quero ver</h3>`;
  if(!Q.length) return h+`<p class="note">Na ficha de cada sítio há o botão «＋ Quero ver»: guarda-o aqui para ir um dia. Com o GPS ligado, avisamos quando passares a menos de 3 km.</p>`;
  h+=`<p class="note">${pl(Q.length,'sítio','sítios')} para ir um dia. Com o GPS ligado, avisamos quando passares perto.</p>`;
  h+=Q.map(x=>`<div class="cad-c cad-q"><a href="${x.la?'../#ponto='+x.la+','+x.lo+','+encodeURIComponent(x.n):'../r/?s='+x.c}"><small>${esc(x.z||'')}${x.t?' · guardado '+esc(dPt(x.t)).toLowerCase():''}</small><b>${esc(x.n)}</b></a><button type="button" data-qtira="${esc(x.c)}" aria-label="Tirar da lista">✕</button></div>`).join('');
  h+=`<div class="cad-acoes" style="margin-top:12px"><a class="cad-b1" href="${esc(DCQUERO.url(Q))}" id="cqpart">Partilhar a lista</a><a class="cad-b2" href="../#ir=ab">Planear uma ida</a></div>${Q.length>30?'<p class="note">A página partilhada leva os 30 primeiros.</p>':''}`;
  return h; }
document.addEventListener('click',e=>{ const b=e.target.closest('[data-qtira]'); if(!b||!window.DCQUERO) return; DCQUERO.tira(b.dataset.qtira); b.closest('.cad-q').remove(); });

// ---------- partes ----------
const FEITO={diario,mapa,selos,querover,guardados}, ok=new Set();
const tabs=[...document.querySelectorAll('.cad-tabs [role=tab]')];
function abrir(t,foco){ if(!FEITO[t]) t='diario';
  for(const b of tabs){ const s=b.dataset.t===t; b.setAttribute('aria-selected',s); b.tabIndex=s?0:-1; $('p-'+b.dataset.t).hidden=!s; if(s&&foco) b.focus(); }
  if(!ok.has(t)){ try{ $('p-'+t).innerHTML=FEITO[t](); }catch(e){ $('p-'+t).innerHTML='<p class="note">Esta parte não abriu. Tenta mais tarde.</p>'; } ok.add(t); }
  try{ localStorage.setItem('dc_caderno_parte',t); }catch(e){}
  if(location.hash.slice(1)!==t) history.replaceState(null,'','#'+t); }
tabs.forEach((b,i)=>{ b.onclick=()=>abrir(b.dataset.t);
  b.onkeydown=e=>{ const d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0; if(!d) return; e.preventDefault(); abrir(tabs[(i+d+tabs.length)%tabs.length].dataset.t,true); }; });
const hash0=location.hash.slice(1);
let ini=location.hash.slice(1); if(!FEITO[ini]){ try{ ini=localStorage.getItem('dc_caderno_parte')||'diario'; }catch(e){ ini='diario'; } }
abrir(ini);
if(window.DCLEVAR){ DCLEVAR.ui(); if(hash0==='clevar') setTimeout(()=>$('clevar').scrollIntoView({behavior:'smooth'}),50); }
try{ const lm=sessionStorage.getItem('dc_levar_msg'); if(lm){ sessionStorage.removeItem('dc_levar_msg'); $('cmsg').textContent=lm; } }catch(e){}
addEventListener('hashchange',()=>{ const t=location.hash.slice(1); if(FEITO[t]) abrir(t); });

// ---------- partilhar ----------
$('cpart').onclick=async()=>{
  const txt=ITENS.length||concTodos.size?`O meu caderno do De Caminho: ${pl(ITENS.length,'sítio visto','sítios vistos')}, ${pl(concTodos.size,'concelho','concelhos')} e ${pl(nSelos,'selo','selos')}. Aproveita cada ida.`
    :'O De Caminho mostra o que vale a pena ver no caminho, e porquê. Aproveita cada ida.';
  const url='https://decaminho.pt/';
  try{ if(navigator.share){ await navigator.share({title:'De Caminho',text:txt,url}); return; } }catch(e){ if(e&&e.name==='AbortError') return; }
  try{ await navigator.clipboard.writeText(txt+' '+url); $('cmsg').textContent='Copiado. Cola numa mensagem para partilhar.'; }
  catch(e){ $('cmsg').textContent=txt+' '+url; } };
})();
