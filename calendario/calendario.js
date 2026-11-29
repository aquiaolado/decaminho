// Calendário do caminho (18 nov 2026, relatório de posicionamento, 5.7): razões datadas para voltar, à maneira dos eventos do
// Pokémon Go mas sem pressa nem castigo. Dias do património com data fixa, as épocas de mais.js (MAIS.EPOCA) e o que o site faz
// em cada altura (O teu ano em dezembro, dia de cuidar). Começa no mês atual e mostra os 12 seguintes.
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const ultimoSab=(a,m)=>{ const d=new Date(a,m+1,0); while(d.getDay()!==6) d.setDate(d.getDate()-1); return d.getDate(); };
// [mês 0-11, dia ou função(ano), ícone, título, texto, ligação]
const DIAS=[
  [0,1,'🎆','Ano novo, mapa novo','O teu ano anterior fica guardado; o Mapa por descobrir continua a encher.','../descobrir/'],
  [3,18,'🏛️','Dia Internacional dos Monumentos e Sítios','Muitos monumentos abrem de graça ou com visitas especiais. É também o nosso dia de cuidar o património.','../cuidar/'],
  [0,3,'🗝️','Fuga de Peniche (1960)','Dez presos fugiram da fortaleza. O dia do Caminho da Resistência.','../caminho-da-resistencia/'],
  [3,25,'🌹','25 de Abril','Os lugares da revolução, de Santarém ao Largo do Carmo.','../caminho-da-liberdade/'],
  [3,27,'🕊️','Libertação dos presos de Peniche (1974)','O fim do Caminho da Resistência, do Aljube a Peniche.','../caminho-da-resistencia/'],
  [7,26,'💥','Explosão de Almeida (1810)','O dia do Caminho da Raia, de Castelo Rodrigo a Sortelha.','../caminho-da-raia/'],
  [9,9,'🛡️','As Linhas de Torres (1810)','A 9 de outubro as tropas entraram nas Linhas. O dia do caminho da foz do Sizandro a Alhandra.','../caminho-das-linhas-de-torres/'],
  [4,18,'🖼️','Dia Internacional dos Museus','Museus abertos, muitas vezes à noite e de graça.',''],
  [5,10,'🇵🇹','Dia de Portugal','Um bom dia para uma das 100 paragens da história do país.','../paragens/'],
  [8,a=>ultimoSab(a,8)-1,'🗝️','Jornadas Europeias do Património','Três dias de portas abertas em sítios que quase nunca se visitam (fim de semana de fim de setembro; confirma as datas).','../cuidar/'],
  [10,11,'🌰','São Martinho','Magustos, castanha assada e água-pé.',''],
  [11,1,'🛡️','Restauração da Independência','Castelos e praças-fortes da raia da Guerra da Restauração.','../series/'],
  [11,15,'🎁','O teu ano no De Caminho','O resumo do teu ano, para guardar ou partilhar.','../ano/']];
const h=new Date(); h.setHours(0,0,0,0);
const EP=(window.MAIS&&MAIS.EPOCA)||[];
// agora
const mesA=h.getMonth()+1, agora=EP.filter(e=>e[2].includes(mesA));
$('cagora').innerHTML=agora.length?`<div class="agora"><b>Agora é época de</b> ${esc(agora.map(e=>e[5]+' '+e[1].toLowerCase()).join(' · '))}.</div>`:'';
let out='';
for(let i=0;i<12;i++){ const d=new Date(h.getFullYear(),h.getMonth()+i,1), a=d.getFullYear(), m=d.getMonth();
  const dias=DIAS.filter(x=>x[0]===m).map(x=>({dia:typeof x[1]==='function'?x[1](a):x[1],x})).filter(o=>i>0||o.dia>=h.getDate()).sort((p,q)=>p.dia-q.dia);
  const eps=EP.filter(e=>e[2].includes(m+1)&&(i===0||!e[2].includes(((m+11)%12)+1)));  // as épocas aparecem no mês em que começam (e todas no mês atual)
  if(!dias.length&&!eps.length) continue;
  out+=`<div class="mes"><h3>${MESES[m]}${a!==h.getFullYear()?' de '+a:''}</h3>`
    +dias.map(o=>`<div class="ev"><div class="i">${o.x[2]}</div><div><span class="dt">${o.dia} de ${MESES[m]}</span><b>${o.x[5]?`<a href="${o.x[5]}">${esc(o.x[3])}</a>`:esc(o.x[3])}</b><small>${esc(o.x[4])}</small></div></div>`).join('')
    +eps.map(e=>`<div class="ev"><div class="i">${e[5]}</div><div><span class="dt">${e[2].map(x=>MESES[x-1]).join(', ')}</span><b>${esc(e[1])}</b><small>${esc(e[3])} Onde: ${esc(e[4].slice(0,5).join(', '))}.</small></div></div>`).join('')+'</div>'; }
$('cmeses').innerHTML=out;
// 28 nov 2026: as tradições do ano (../tradicoes.js), com as datas móveis da Páscoa contadas para cada ano
if(typeof TRAD!=='undefined'){
  const pasc=y=>{ const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),hh=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-hh-k)%7,mm=Math.floor((a+11*hh+22*l)/451),me=Math.floor((hh+l-7*mm+114)/31); return new Date(y,me-1,((hh+l-7*mm+114)%31)+1); };
  const ini=(q,y)=>q.tipo==='pascoa'?new Date(+pasc(y)+q.de*864e5+36e5*3):q.tipo==='fixa'?new Date(y,q.de[0]-1,q.de[1]):null;
  const blocos=[...document.querySelectorAll('#cmeses .mes')];
  const porMes={};
  for(let i=0;i<12;i++){ const d=new Date(h.getFullYear(),h.getMonth()+i,1);
    TRAD.t.forEach(t=>{ const x=ini(t[3],d.getFullYear()); if(x&&x.getMonth()===d.getMonth()&&(i>0||x>=h)) (porMes[i]=porMes[i]||[]).push([x,t]); }); }
  let html='';
  for(let i=0;i<12;i++){ if(!porMes[i]) continue; const d=new Date(h.getFullYear(),h.getMonth()+i,1);
    html+=`<div class="mes"><h3>${MESES[d.getMonth()]}${d.getFullYear()!==h.getFullYear()?' de '+d.getFullYear():''} · tradições</h3>`+porMes[i].sort((p,q)=>p[0]-q[0]).map(([x,t])=>
      `<div class="ev"><div class="i">${t[2]}</div><div><span class="dt">${x.getDate()} de ${MESES[x.getMonth()]}</span><b><a href="../tradicoes/#t-${t[0]}">${esc(t[1])}</a></b><small>${esc(t[4])}.</small></div></div>`).join('')+'</div>'; }
  if(html) $('cmeses').insertAdjacentHTML('beforeend','<h3 style="margin-top:28px">As tradições do ano</h3><p class="note">Do Entrudo ao Natal, com as terras onde se faziam e onde ainda se fazem: <a href="../tradicoes/">Tradições do ano</a>.</p>'+html);
}
})();
