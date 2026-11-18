// Dia de cuidar o património do concelho (18 nov 2026, dissecação de jogos, ponto 11). As tarefas saem dos próprios dados:
// sítios sem fotografia, com a posição aproximada, sem texto «porquê parar», e os classificados (para ver como estão).
// O que se marca fica em dc_cuidar {concelho: {chave: data}}. Datas sugeridas: 18 de abril (Dia Internacional dos Monumentos e
// Sítios) e as Jornadas Europeias do Património (fim de semana de fim de setembro).
(function(){
const $=id=>document.getElementById(id), {ler,grava,dist,esc}=MEU;
const PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{}, PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{};
const nome=r=>PN[r[8]]||r[0], chave=r=>r[0]+'|'+r[1];
// próximas datas
(function(){ const h=new Date(); h.setHours(0,0,0,0); const y=h.getFullYear();
  const abr=a=>new Date(a,3,18), set=a=>{ const d=new Date(a,8,30); while(d.getDay()!==6) d.setDate(d.getDate()-1); return d; };
  const L=[{d:abr(y),n:'Dia Internacional dos Monumentos e Sítios'},{d:set(y),n:'Jornadas Europeias do Património'},{d:abr(y+1),n:'Dia Internacional dos Monumentos e Sítios'},{d:set(y+1),n:'Jornadas Europeias do Património'}].filter(x=>x.d>=h).sort((a,b)=>a.d-b.d);
  const p=L[0], dias=Math.round((p.d-h)/864e5);
  $('cdia').innerHTML=`<div>O próximo dia de cuidar</div><b>${p.d.toLocaleDateString('pt-PT',{weekday:'long',day:'numeric',month:'long'})}</b><div>${esc(p.n)} · ${dias===0?'é hoje':'faltam '+dias+' dias'}. Mas qualquer dia serve.</div>`; })();
const CONCS=[...new Set(RAW.d.map(r=>r[4]).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'pt'));
$('cc').innerHTML+=CONCS.map(c=>`<option>${esc(c)}</option>`).join('');
const classif=r=>r[5]&&!/sem prote/i.test(r[5]);
function tarefas(c){ const rs=RAW.d.filter(r=>r[4]===c), feito=(ler('dc_cuidar',{})[c])||{};
  const T=[
    ['📷 Fotografar o que não tem fotografia','Da rua, de dia, o edifício inteiro e um pormenor. Envia para o Wikimedia Commons (ou para nós).',rs.filter(r=>!r[6]).sort((a,b)=>classif(b)-classif(a)),'../fotografar/'],
    ['📍 Confirmar onde fica','A posição destes é aproximada. No local, abre a ficha e diz-nos se o ponto está certo.',rs.filter(r=>r[16]&&/aproximada/i.test(r[16])),'../contribuir/'],
    ['🛡 Ver como estão os classificados','Estão bem tratados? Há estragos, lixo, grafitos, telhados caídos? Uma fotografia ajuda a pedir obras.',rs.filter(r=>classif(r)&&!/vias de/i.test(r[5])),''],
    ['✍️ Contar o que se sabe','Ainda não temos o «porquê parar» destes. Se sabes a história, ou conheces quem saiba, escreve-nos.',rs.filter(r=>r[8]&&!PQ[r[8]]&&classif(r)),'../contribuir/']];
  let h=''; T.forEach(([t,d,L,url],ti)=>{ if(!L.length) return; const n=L.filter(r=>feito[chave(r)]).length;
    h+=`<div class="tar"><h3>${t} (${n} de ${L.length})</h3><p class="note">${d}${url?` <a href="${url}">Como fazer</a>`:''}</p>`
      +L.slice(0,25).map(r=>`<label class="chk"><input type="checkbox" data-k="${esc(chave(r))}" ${feito[chave(r)]?'checked':''}><span>${esc(nome(r))} <small>${esc([r[3],r[11]&&r[11].length<40?r[11]:''].filter(Boolean).join(' · '))}</small></span></label>`).join('')
      +(L.length>25?`<p class="note">E mais ${L.length-25}.</p>`:'')+'</div>'; });
  const total=Object.keys(feito).length;
  $('cres').innerHTML=(h?`<p class="note">${total?'Já cuidaste de '+total+(total===1?' sítio':' sítios')+' em '+esc(c)+'. Obrigado.':'Escolhe por onde começar. Não é preciso fazer tudo.'}</p>`+h
    +`<p><a class="btnp pri" href="mailto:estamos@decaminho.pt?subject=${encodeURIComponent('Dia de cuidar: '+c)}&body=${encodeURIComponent(relatorio(c))}">✉️ Enviar o que fiz</a> <button type="button" class="btnp" onclick="print()">🖨️ Imprimir as tarefas</button></p>`:'<p class="note">Neste concelho está tudo em dia. Escolhe outro, ou vai visitar.</p>');
  $('cres').onchange=e=>{ const i=e.target.closest('[data-k]'); if(!i) return; const C=ler('dc_cuidar',{}); C[c]=C[c]||{}; if(i.checked) C[c][i.dataset.k]=new Date().toISOString().slice(0,10); else delete C[c][i.dataset.k]; grava('dc_cuidar',C); }; }
function relatorio(c){ const f=(ler('dc_cuidar',{})[c])||{}; return 'Dia de cuidar o património em '+c+'.\n\nO que vi:\n'+Object.keys(f).map(k=>'- '+k.split('|')[0]).join('\n')+'\n\n(Junta as fotografias ou as ligações do Commons e o que notaste em cada sítio.)\n'; }
$('cc').onchange=()=>{ if($('cc').value){ history.replaceState(null,'','#c='+encodeURIComponent($('cc').value)); tarefas($('cc').value); } };
$('caqui').onclick=()=>navigator.geolocation&&navigator.geolocation.getCurrentPosition(p=>{ let best=null,bd=1e9; for(const r of RAW.d){ const d=dist(p.coords.latitude,p.coords.longitude,r[1],r[2]); if(d<bd){bd=d;best=r;} } if(best){ $('cc').value=best[4]; $('cc').onchange(); } });
const ch=location.hash.match(/c=([^&]+)/); if(ch){ $('cc').value=decodeURIComponent(ch[1]); if($('cc').value) tarefas($('cc').value); }
})();
