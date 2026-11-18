// Relatório legível das visitas agregadas (18 nov 2026). Lê contar.php?ver=lugares&mes=AAAA-MM (só totais por código de sítio,
// «<10» quando são menos de 10) e põe-lhes nome, tipo, freguesia e concelho a partir do locais.js. Códigos: Q… (Wikidata) ou
// S… (SIPA) para chegadas a pé; com C antes (CQ…, CS…) para paragens de carro («Parei aqui»).
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const POR=new Map(); for(const r of RAW.d){ if(r[8]) POR.set(r[8],r); if(r[13]) POR.set('S'+r[13],r); }
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const h=new Date(); const meses=[]; for(let i=0;i<12;i++){ const d=new Date(h.getFullYear(),h.getMonth()-i,1); if(d<new Date(2026,10,1)) break; meses.push(d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')); }
$('vmes').innerHTML=meses.map(m=>`<option value="${m}">${MESES[+m.slice(5)-1]} de ${m.slice(0,4)}</option>`).join('');
let LIN=[];
const num=v=>v==='<10'?5:+v||0, txt=v=>v==='<10'?'menos de 10':v?String(v):'';
async function carregar(){ $('vest').textContent='A carregar…';
  let j={visitas:{}}; try{ const r=await fetch('../contar.php?ver=lugares&mes='+$('vmes').value,{cache:'no-store'}); if(r.ok) j=await r.json(); }catch(e){ $('vest').textContent='Não consegui ler os totais (só funciona em decaminho.pt).'; }
  const S=new Map(); for(const [k,v] of Object.entries(j.visitas||{})){ const carro=k[0]==='C', id=carro?k.slice(1):k; const o=S.get(id)||{id,pe:'',carro:''}; o[carro?'carro':'pe']=v; S.set(id,o); }
  LIN=[...S.values()].map(o=>{ const r=POR.get(o.id); return {...o,nome:r?r[0]:'(sítio '+o.id+')',tipo:r?r[3]:'',freg:r?r[11]:'',conc:r?r[4]:'',classif:r?r[5]:'',tot:num(o.pe)+num(o.carro)}; }).sort((a,b)=>b.tot-a.tot||a.nome.localeCompare(b.nome,'pt'));
  const cs=[...new Set(LIN.map(x=>x.conc).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'pt')), cur=$('vconc').value;
  $('vconc').innerHTML='<option value="">todos</option>'+cs.map(c=>`<option${c===cur?' selected':''}>${esc(c)}</option>`).join('');
  mostrar(); }
function filtradas(){ const c=$('vconc').value; return LIN.filter(x=>!c||x.conc===c); }
function mostrar(){ const L=filtradas(), c=$('vconc').value;
  $('vest').textContent=L.length?'':'Ainda não há visitas contadas '+(c?'em '+c+' ':'')+'neste mês.';
  const exato=v=>v==='<10'?0:+v||0, pe=L.reduce((s,x)=>s+exato(x.pe),0), ca=L.reduce((s,x)=>s+exato(x.carro),0);
  const porC={}; for(const x of L) if(x.conc) porC[x.conc]=(porC[x.conc]||0)+x.tot;
  const top=Object.entries(porC).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k])=>k);
  $('vresumo').innerHTML=L.length?`<div class="res"><div><b>${L.length}</b>sítios visitados</div><div><b>${pe||'—'}</b>chegadas a pé (só os com 10 ou mais)</div><div><b>${ca||'—'}</b>paragens de carro (idem)</div>${!c&&top.length?`<div><b style="font-size:18px">${esc(top.join(', '))}</b>concelhos com mais visitas</div>`:''}</div>`:'';
  $('vtab').innerHTML=L.length?'<tr><th>Sítio</th><th>Concelho</th><th class="n">A pé</th><th class="n">De carro</th></tr>'+L.slice(0,500).map(x=>`<tr><td>${esc(x.nome)}<br><small class="note">${esc([x.tipo,x.freg&&x.freg.length<45?x.freg:''].filter(Boolean).join(' · '))}</small></td><td>${esc(x.conc)}</td><td class="n">${txt(x.pe)}</td><td class="n">${txt(x.carro)}</td></tr>`).join(''):''; }
$('vmes').onchange=carregar; $('vconc').onchange=mostrar;
$('vcsv').onclick=()=>{ const L=filtradas(), q=s=>'"'+String(s||'').replace(/"/g,'""')+'"';
  const csv='﻿sítio;tipo;freguesia;concelho;classificação;código;a pé;de carro\n'+L.map(x=>[x.nome,x.tipo,x.freg,x.conc,x.classif,x.id,txt(x.pe),txt(x.carro)].map(q).join(';')).join('\n');
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'})); a.download='visitas-decaminho-'+$('vmes').value+($('vconc').value?'-'+$('vconc').value:'')+'.csv'; document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); },1500); };
carregar();
})();
