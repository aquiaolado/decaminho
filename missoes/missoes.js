// Missões de vila (18 nov 2026, dissecação de jogos, ponto 1): 5 a 8 paragens em fio, uma história que avança (o caderno de um
// viajante que se perdeu, página a página) e um enigma a olhar em cada paragem. Não há respostas erradas: quem encontra, marca.
// No local: com o GPS ligado, a paragem abre sozinha a menos de 40 m. Em casa: a fotografia do Commons e «Encontrei».
// A última página é uma conversa com quem é de cá (produtos da terra). Guarda o progresso em dc_missoes (só neste aparelho).
(function(){
const $=id=>document.getElementById(id), {MISSAO,CONVERSA,linha,chave,dist,esc}=MEU;
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{}, PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{};
const nome=r=>PN[r[8]]||r[0];
const thumb=(img,w)=>'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(img.replace(/ /g,'_'))+'?width='+w;
const tipo=r=>{ const s=' '+norm(r[0]+' '+r[3])+' ';
  const T=[['pelourinho',/pelourinho/],['chafariz',/chafariz|fonte|fontanario/],['cruzeiro',/cruzeiro|cruz /],['muralha',/muralha|cerca|torre|\bporta\b|castelo|fortaleza|baluarte/],['convento',/mosteiro|convento/],['igreja',/igreja|se |catedral|basilica|matriz/],['capela',/capela|ermida|santuario/],['ponte',/ponte|aqueduto/],['casa',/casa|edificio|predio|solar|palacete|palacio/],['arqueo',/anta|dolmen|menir|castro|villa|romano|ruinas|necropole/],['loja',/loja|cafe|farmacia|confeitaria|livraria/]];
  for(const [k,rx] of T) if(rx.test(s)) return k; return 'outro'; };
const ENIGMA={pelourinho:'O que está no topo: uma esfera armilar, uma cruz, uma pinha, uma gaiola de ferro ou um escudo?',chafariz:'Quantas bicas deitam (ou deitavam) água? Há uma data na pedra?',
  cruzeiro:'Que figura está do outro lado da cruz? Dá a volta.',muralha:'Conta as ameias ou as seteiras que vês daqui. Há pedras de cor ou tamanho diferente?',
  convento:'Procura o símbolo da ordem religiosa: uma cruz, um escudo, um coração, uma estrela. Onde está?',igreja:'Há uma data gravada no portal ou na fachada? Que ano é, e o que tem em cima do portal?',
  capela:'Tem alpendre, azulejos ou um sino à vista? Conta os sinos.',ponte:'Quantos arcos tem, e são redondos ou em bico?',casa:'Há um brasão na fachada? Descreve o que está lá dentro em três palavras.',
  arqueo:'Para que lado está virada a entrada, ou a pedra maior? Para o nascer do sol?',loja:'O que está escrito no letreiro, e há quanto tempo parece lá estar?',outro:'Qual é o pormenor aqui de que ninguém repara? Encontra-o.'};
const FIOS=['Na primeira página, o viajante escreveu só isto: «Comecei aqui, porque foi o primeiro sítio que me fez parar.»',
  'A segunda página tem um desenho tremido e uma nota: «Não te esqueças de olhar para cima.»',
  'Na terceira, a letra muda, como se escrevesse de pé: «Perguntei o caminho a uma senhora; mandou-me seguir as pedras mais gastas.»',
  'A quarta página está manchada de chuva: «Aqui fiquei mais tempo do que queria. Valeu.»',
  'Na quinta, só uma frase sublinhada duas vezes: «Quem fez isto não sabia que eu viria.»',
  'A sexta página tem uma flor seca entalada: «Já quase sei de cor o nome das ruas.»',
  'Na sétima, a letra é calma: «Falta pouco. Guardei o melhor para o fim, ou o fim escolheu-me a mim.»',
  'A oitava é a última com desenho: «Se encontraste estas páginas, já sabes tudo o que eu sei desta terra.»'];
const geraTexto=r=>PQ[r[8]]||((r[5]&&!/sem prote/i.test(r[5])?r[5]+'. ':'')+'Repara bem: é por sítios como este que a terra é o que é.');

// ---------- escolher a vila ----------
const V=MISSAO.vilas();
function lista(q){ const nq=norm(q).trim(); const L=nq?V.filter(v=>norm(v.nome).includes(nq)):V.slice(0,24);
  const feitas=MISSAO.feitas();
  $('mres').innerHTML=(nq?'':'<p class="note">Algumas sugestões; escreve para procurar qualquer terra.</p>')+(L.length?L.slice(0,40).map(v=>{ const id=idDe(v.lat,v.lon), f=feitas[id];
    return `<button type="button" class="vl" data-v="${V.indexOf(v)}"><span><b>${esc(v.nome)}</b><br><small>${v.n} monumentos perto</small></span><small>${f&&f.fim?'✓ feita':f?Object.keys(f.p).length+' páginas':''}</small></button>`; }).join(''):'<p class="note">Não encontrei essa terra com monumentos suficientes juntos. Experimenta o nome do concelho, ou «Perto de mim».</p>'); }
const idDe=(a,b)=>a.toFixed(3)+','+b.toFixed(3);
$('mq').oninput=()=>lista($('mq').value); lista('');
$('mres').onclick=e=>{ const b=e.target.closest('[data-v]'); if(!b) return; const v=V[+b.dataset.v]; abrir(v.lat,v.lon,v.nome); };
$('maqui').onclick=()=>{ if(!navigator.geolocation){ $('mest').textContent='Sem GPS neste aparelho.'; return; } $('mest').textContent='A procurar…';
  navigator.geolocation.getCurrentPosition(p=>{ const {latitude:la,longitude:lo}=p.coords; let best=null,bd=1e9; for(const v of V){ const d=dist(la,lo,v.lat,v.lon); if(d<bd){bd=d;best=v;} }
    if(MISSAO.gerar(la,lo)){ $('mest').textContent=''; abrir(la,lo,'à tua volta'); } else if(best){ $('mest').textContent='A missão mais perto é em '+best.nome+' ('+Math.round(bd)+' km).'; abrir(best.lat,best.lon,best.nome); } },
    ()=>{ $('mest').textContent='Não consegui saber onde estás.'; },{enableHighAccuracy:true,timeout:15000}); };

// ---------- a missão ----------
let atual=null, watch=null;
function abrir(lat,lon,titulo){ const m=MISSAO.gerar(lat,lon); if(!m){ $('mest').textContent='Aqui não há monumentos suficientes juntos para uma missão.'; return; }
  atual={id:idDe(lat,lon),lat,lon,titulo:titulo==='à tua volta'?m.conc:titulo,...m}; history.replaceState(null,'','#m='+atual.id+'&t='+encodeURIComponent(atual.titulo)); desenhar(); window.scrollTo(0,0); }
function desenhar(){ const m=atual, P=m.paragens, n=P.length, f=(MISSAO.feitas()[m.id]||{p:{}}), feitas=Object.keys(f.p).length, conv=CONVERSA.de(m.conc)[0];
  const prox=P.findIndex((_,i)=>!f.p[i]);
  let h=`<p><button type="button" class="btnp" id="mvolta">← Outras vilas</button></p>
    <div class="cab">Missão de vila · ${n} paragens · ${m.km.toLocaleString('pt-PT')} km a pé</div><h2 style="margin:4px 0">O caderno perdido de ${esc(m.titulo)}</h2>
    <p>Alguém passou por ${esc(m.titulo)} com um caderno e perdeu-o, página a página, pelo caminho. Cada paragem devolve uma página e pede-te que repares numa coisa. No fim, o caderno pede-te uma conversa.</p>
    <div class="prog"><i style="width:${Math.round(100*feitas/(n+1))}%"></i></div>
    <p><button type="button" class="btnp pri" id="mgps">${watch!=null?'GPS ligado: abro cada página quando lá chegares':'📍 Ligar o GPS (no local)'}</button> <a class="btnp" href="../guia/#m=${m.id}&t=${encodeURIComponent(m.titulo)}">🖨️ Levar em papel</a></p>`;
  P.forEach((r,i)=>{ const ok=!!f.p[i], aberta=ok||i<=prox||prox<0;
    h+=`<div class="pg${ok?' feita':''}" id="pg${i}"><div class="cab">Página ${i+1} de ${n}${ok?' · encontrada ✓':''}</div><h3>${esc(nome(r))}</h3>`;
    if(!aberta){ h+=`<p class="note">Fica a ${Math.round(dist(P[Math.max(0,i-1)][1],P[Math.max(0,i-1)][2],r[1],r[2])*1300)} m da página anterior. Abre quando lá chegares (ou quando encontrares a anterior).</p></div>`; return; }
    h+=`<p style="font-style:italic">${esc(FIOS[Math.min(i,FIOS.length-1)])}</p>${r[6]?`<img loading="lazy" src="${thumb(r[6],700)}" alt="${esc(nome(r))}">`:''}<p>${esc(geraTexto(r))}</p>
      <div class="en"><b>Enigma a olhar:</b> ${esc(ENIGMA[tipo(r)])}${(()=>{ const q=MEU.esquema(r); return q?`<br>📐 Com o esquema <a href="../ler/#${q.id}">${esc(q.nome)}</a>, procura também: ${esc(q.partes.slice(0,4).join(', ').toLowerCase())}.`:''; })()}</div>
      <p>${ok?'':`<button type="button" class="btnp pri" data-ok="${i}">Encontrei</button> `}<a class="btnp" href="../#ponto=${r[1]},${r[2]},${encodeURIComponent(nome(r))}">Ver no mapa</a></p></div>`; });
  const fim=feitas>=n;
  h+=`<div class="pg${f.fim?' feita':''}"><div class="cab">A última página</div><h3>${fim?'O caderno está completo':'Falta encontrar '+(n-feitas)+(n-feitas===1?' página':' páginas')}</h3>
    ${fim?`<p>Na última página, o viajante deixou um pedido: «${esc(conv||'Fala com alguém de cá.')}»</p><p class="note">É o fim da missão; a conversa fica como desafio no teu <a href="../meu/">diário</a>. Obrigado por aproveitares o caminho.</p>`:'<p class="note">Quando tiveres todas, o caderno diz-te o que falta fazer.</p>'}</div>`;
  $('mlista').hidden=true; const el=$('mmis'); el.hidden=false; el.innerHTML=h;
  $('mvolta').onclick=()=>{ el.hidden=true; $('mlista').hidden=false; history.replaceState(null,'',location.pathname); if(watch!=null){ navigator.geolocation.clearWatch(watch); watch=null; } };
  $('mgps').onclick=gps;
  el.querySelectorAll('[data-ok]').forEach(b=>b.onclick=()=>encontrar(+b.dataset.ok)); }
function encontrar(i){ const o=MISSAO.marcar(atual.id,i,atual.paragens.length);
  // marca também como visto no passaporte, com a data, como na página principal
  try{ const k=chave(atual.paragens[i]); const K=new Set(JSON.parse(localStorage.getItem('dc_known')||'[]')); if(!K.has(k)){ K.add(k); localStorage.setItem('dc_known',JSON.stringify([...K])); const H=JSON.parse(localStorage.getItem('dc_hist')||'{}'); H[k]=Date.now(); localStorage.setItem('dc_hist',JSON.stringify(H)); } }catch(e){}
  desenhar(); const nx=document.getElementById('pg'+(i+1)); if(nx&&!o.fim) nx.scrollIntoView({behavior:'smooth',block:'start'}); }
function gps(){ if(watch!=null||!navigator.geolocation) return;
  watch=navigator.geolocation.watchPosition(p=>{ const {latitude:la,longitude:lo}=p.coords, f=(MISSAO.feitas()[atual.id]||{p:{}});
    atual.paragens.forEach((r,i)=>{ if(!f.p[i]&&dist(la,lo,r[1],r[2])<.04) encontrar(i); }); },()=>{},{enableHighAccuracy:true,maximumAge:5000});
  desenhar(); }
// ligação direta (#m=lat,lon&t=nome)
const mh=location.hash.match(/m=([-\d.]+),([-\d.]+)(?:&t=([^&]*))?/); if(mh) abrir(+mh[1],+mh[2],mh[3]?decodeURIComponent(mh[3]):'esta terra');
})();
