// Guia em papel (18 nov 2026, dissecação de jogos, ponto 10). Faz-se a partir de uma vila (#m=lat,lon&t=nome, o mesmo das
// missões de vila) ou de um concelho (#c=Nome: as 12 paragens que mais valem, pela ordem a pé). Imprime-se do próprio navegador.
(function(){
const $=id=>document.getElementById(id), {MISSAO,CONVERSA,dist,esc}=MEU;
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{}, PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{};
const nome=r=>PN[r[8]]||r[0];
const CONCS=[...new Set(RAW.d.map(r=>r[4]).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'pt'));
const ORDEM=rs=>{ if(!rs.length) return rs; let cur=rs.slice().sort((a,b)=>a[1]-b[1])[rs.length-1]; const out=[cur], resto=new Set(rs); resto.delete(cur);
  while(resto.size){ let best=null,bd=1e9; for(const c of resto){ const d=dist(cur[1],cur[2],c[1],c[2]); if(d<bd){bd=d;best=c;} } out.push(best); resto.delete(best); cur=best; } return out; };
function doConcelho(c){ const rs=RAW.d.filter(r=>r[4]===c&&!(r[16]&&/concelho|freguesia/.test(r[16]))).map(r=>({r,v:MISSAO.valor(r)})).sort((a,b)=>b.v-a.v).slice(0,12).map(x=>x.r); return ORDEM(rs); }
const procurar=q=>{ const n=norm(q).trim(); if(!n) return []; return CONCS.filter(c=>norm(c).includes(n)).slice(0,12); };
$('gq').oninput=()=>{ const L=procurar($('gq').value); $('gres').innerHTML=L.map(c=>`<button type="button" class="vl" data-c="${esc(c)}">${esc(c)}</button>`).join('')||($('gq').value?'<p class="note">Não encontrei esse concelho.</p>':''); };
$('gres').onclick=e=>{ const b=e.target.closest('[data-c]'); if(b){ history.replaceState(null,'','#c='+encodeURIComponent(b.dataset.c)); fazer(b.dataset.c,doConcelho(b.dataset.c),'concelho'); } };
$('gimp').onclick=()=>window.print();
const O_QUE={pelourinho:'Procura o remate do topo.',igreja:'Procura uma data no portal.',capela:'Repara no alpendre e nos azulejos.',ponte:'Conta os arcos.',muralha:'Repara nas pedras de épocas diferentes.',casa:'Procura o brasão.',chafariz:'Procura as bicas e uma data.'};
const tipoCurto=r=>{ const s=norm(r[0]+' '+r[3]); for(const k of Object.keys(O_QUE)) if(s.includes(k==='muralha'?'castelo':k)) return k; return ''; };
function fazer(titulo,rs,modo){ if(!rs||!rs.length){ $('guia').innerHTML='<p class="note">Sem paragens para este guia.</p>'; return; }
  const conv=CONVERSA.de(rs[0][4]).slice(0,2); let km=0; for(let i=1;i<rs.length;i++) km+=dist(rs[i-1][1],rs[i-1][2],rs[i][1],rs[i][2])*1.3;
  const hoje=new Date().toLocaleDateString('pt-PT',{day:'numeric',month:'long',year:'numeric'});
  $('guia').innerHTML=`<h2>${esc(titulo)}: o que vale a pena ver</h2><p class="sub">${rs.length} paragens · ${km<15?'cerca de '+km.toLocaleString('pt-PT',{maximumFractionDigits:1})+' km a pé':'de carro entre elas'} · De Caminho, ${hoje}</p>`
    +rs.map((r,i)=>{ const t=PQ[r[8]]||((r[5]&&!/sem prote/i.test(r[5]))?r[5]+'.':''), o=O_QUE[tipoCurto(r)]||'';
      return `<div class="gp"><div class="nr">${i+1}</div><div><b>${esc(nome(r))}</b><p class="o">${esc([r[3],r[11]&&r[11].length<40?r[11]:''].filter(Boolean).join(' · '))}</p>${t?`<p>${esc(t)}</p>`:''}${o?`<p class="o">👁 ${esc(o)}</p>`:''}${(()=>{ const q=MEU.esquema(r); return q?`<p class="o">📐 ${esc(q.nome)}: procura ${esc(q.partes.slice(0,5).join(', ').toLowerCase())}.</p>`:''; })()}</div><div class="q" data-q="${esc('https://decaminho.pt/#ponto='+r[1]+','+r[2]+','+encodeURIComponent(nome(r)))}"></div></div>`; }).join('')
    +`<div class="gfim">${conv.length?'<b>Fala com quem é de cá:</b> '+esc(conv.join(' ')):''}<br>O código de cada paragem abre a ficha no telemóvel, com a voz. Mais em decaminho.pt · Aproveita cada ida.</div>`;
  if(window.QRCode) document.querySelectorAll('#guia [data-q]').forEach(el=>{ new QRCode(el,{text:el.dataset.q,width:168,height:168,correctLevel:QRCode.CorrectLevel.L}); });
  $('gacoes').hidden=false; }
const mh=location.hash.match(/m=([-\d.]+),([-\d.]+)(?:&t=([^&]*))?/), ch=location.hash.match(/c=([^&]+)/);
if(mh){ const m=MISSAO.gerar(+mh[1],+mh[2]); fazer(mh[3]?decodeURIComponent(mh[3]):(m&&m.conc)||'Esta vila',m&&m.paragens,'vila'); }
else if(ch){ const c=decodeURIComponent(ch[1]); $('gq').value=c; fazer(c,doConcelho(c),'concelho'); }
})();
