// Painel semanal «para o Paulo» (24 nov 2026, estratégia de crescimento, bloco 9, secção 8).
// Lê contar.php?ver=1 (totais por dia e por acontecimento, 90 dias) e contar.php?ver=qr (leituras do autocolante no mês)
// e junta-os por semana (segunda a domingo). Só números somados de todos, nunca dados de pessoas.
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const NOMES={visita:'Visitas à entrada',viagem:'GPS da estrada ligado',passeio:'Passeios a pé calculados',ida:'Idas de A a B calculadas',paragem:'«Parei aqui» de carro',
  selo:'Selos ganhos',partilha:'Partilhas',ouvir:'«Ouvir»',rua:'Ruas com história ouvidas',epoca:'Épocas abertas',palavra:'Palavras abertas',santos:'Santos',percurso:'«Fazer este percurso»',
  conto:'Histórias abertas',vidafe:'«Como se vivia» e «Fé»','seg-perto':'Daqui segue: perto','seg-combina':'Daqui segue: combina','seg-continua':'Daqui segue: continua','seg-falta':'Daqui segue: o que te falta',
  'chega-f':'Chegadas por «Fui ali»','chega-r':'Chegadas por roteiro','chega-s':'Chegadas por selo','chega-c':'Chegadas por postal','chega-q':'Chegadas por autocolante QR','chega-k':'Chegadas pelo kit',
  escola:'Visitas de estudo montadas',fuiali:'Cartões «Fui ali»',instalar:'Instalações como app','regresso-1':'Aparelhos na 1.ª semana','regresso-2':'Aparelhos na 2.ª a 4.ª semana','regresso-5':'Aparelhos na 5.ª semana ou mais'};
// indicadores da secção 8: [título, pergunta, acontecimentos somados]
const IND=[
  ['Paragens descobertas','O site faz parar?',['paragem','percurso','selo']],
  ['Passagem para a seguinte','A ficha leva a outra?',['seg-perto','seg-combina','seg-continua','seg-falta']],
  ['Partilhas','Fala-se do site?',['partilha','fuiali']],
  ['Chegadas por partilha','As partilhas trazem gente?',['chega-f','chega-r','chega-s','chega-c','chega-q','chega-k']],
  ['Instalações como app','Querem ficar com ele?',['instalar']],
  ['Percursos planeados','Usam para planear?',['ida','passeio','viagem','escola']],
  ['Ouvir','Ouvem as histórias?',['ouvir','rua','conto']],
  ['Regresso semanal','Voltam ao site?',['regresso-1','regresso-2','regresso-5']],
  ['Visitas à entrada','Quantas vezes abrem o site?',['visita']]
];
const segunda=d=>{ const x=new Date(d+'T12:00:00Z'), w=(x.getUTCDay()+6)%7; x.setUTCDate(x.getUTCDate()-w); return x.toISOString().slice(0,10); };
const fmt=iso=>{ const [a,m,d]=iso.split('-').map(Number); return new Date(a,m-1,d).toLocaleDateString('pt-PT',{day:'numeric',month:'short'}).replace('.',''); };
let SEM=[], TAB={}, QR=null;
async function ler(u){ try{ const r=await fetch(u,{cache:'no-store'}); if(r.ok) return await r.json(); }catch(e){} return null; }
async function carregar(){
  const j=await ler('../../contar.php?ver=1'); QR=await ler('../../contar.php?ver=qr');
  if(!j){ $('sest').textContent='Não consegui ler os totais (só funciona em decaminho.pt).'; return; }
  TAB={}; for(const [d,o] of Object.entries(j.por_dia||{})){ const s=segunda(d); TAB[s]=TAB[s]||{}; for(const [k,v] of Object.entries(o)) TAB[s][k]=(TAB[s][k]||0)+(+v||0); }
  mostrar(); }
function mostrar(){
  const n=+$('sn').value, hoje=segunda(new Date().toISOString().slice(0,10)); SEM=[];
  for(let i=n-1;i>=0;i--){ const x=new Date(hoje+'T12:00:00Z'); x.setUTCDate(x.getUTCDate()-7*i); SEM.push(x.toISOString().slice(0,10)); }
  const soma=(s,ks)=>ks.reduce((t,k)=>t+((TAB[s]||{})[k]||0),0);
  const ult=SEM[SEM.length-1], ant=SEM[SEM.length-2];
  $('sest').textContent=Object.keys(TAB).length?`Semana de ${fmt(ult)} (ainda a decorrer) comparada com a anterior.`:'Ainda não há nada contado.';
  const spark=v=>{ const mx=Math.max(1,...v), w=100/(v.length-1||1); return `<svg viewBox="0 0 100 34" preserveAspectRatio="none" aria-hidden="true"><polyline fill="none" stroke="currentColor" stroke-width="2" points="${v.map((y,i)=>(i*w).toFixed(1)+','+(32-y/mx*30).toFixed(1)).join(' ')}"/></svg>`; };
  let h='<div class="ind">'+IND.map(([t,p,ks])=>{ const v=SEM.map(s=>soma(s,ks)), a=v[v.length-1], b=v[v.length-2]||0, d=a-b;
    return `<div><small>${esc(p)}</small><b>${a.toLocaleString('pt-PT')}</b>${esc(t)} esta semana<small class="${d>0?'up':d<0?'dn':''}">${d>0?'+':''}${d} que a anterior (${b})</small>${spark(v)}</div>`; }).join('');
  // razões úteis: «1 em cada 4 fichas leva a outra» não se sabe (as fichas abertas não se contam); mostra-se chegadas por cada 3 partilhas
  const pa=SEM.slice(-4).reduce((t,s)=>t+soma(s,['partilha','fuiali']),0), ch=SEM.slice(-4).reduce((t,s)=>t+soma(s,IND[3][2]),0);
  h+=`<div><small>Meta: 1 chegada por cada 3 partilhas</small><b>${pa?(ch/pa*3).toFixed(1):'—'}</b>chegadas por cada 3 partilhas (4 semanas)</div>`;
  if(QR){ const L=Object.values(QR.leituras||{}); const tot=L.reduce((t,x)=>t+(typeof x==='object'?x.n:0),0);
    h+=`<div><small>Autocolantes QR, este mês</small><b>${L.length}</b>sítios lidos (${tot} leituras nos sítios com 10 ou mais)</div>`; }
  $('sres').innerHTML=h+'</div>';
  const ks=Object.keys(NOMES).filter(k=>SEM.some(s=>(TAB[s]||{})[k]));
  $('stab').innerHTML=ks.length?`<tr><th>Acontecimento</th>${SEM.map(s=>`<th class="n">${fmt(s)}</th>`).join('')}</tr>`+ks.map(k=>`<tr><td>${esc(NOMES[k])}</td>${SEM.map(s=>`<td class="n">${(TAB[s]||{})[k]||''}</td>`).join('')}</tr>`).join(''):''; }
$('sn').onchange=mostrar;
$('scsv').onclick=()=>{ const ks=Object.keys(NOMES); const csv='﻿acontecimento;'+SEM.join(';')+'\n'+ks.map(k=>[NOMES[k],...SEM.map(s=>(TAB[s]||{})[k]||0)].join(';')).join('\n');
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'})); a.download='semana-decaminho-'+SEM[SEM.length-1]+'.csv'; document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); },1500); };
carregar();
})();
