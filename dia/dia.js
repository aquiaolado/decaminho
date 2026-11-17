// Jogos do dia (17 nov 2026, ideias 2.2, 2.3 e 2.3b do relatório «ideias de outros mundos»).
// Regras do Paulo para os jogos: sem esforço, com pistas, nada que castigue, curtos, sair «com boa onda».
// Tudo corre no aparelho: o jogo do dia é igual para todos (escolhido pela data) e a posição não sai do telemóvel.
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const rad=x=>x*Math.PI/180, dist=(a,b,c,d)=>{const x=rad(c-a),y=rad(d-b),h=Math.sin(x/2)**2+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2;return 12742*Math.asin(Math.sqrt(h));};
const bearing=(a,b,c,d)=>{const y=Math.sin(rad(d-b))*Math.cos(rad(c)),x=Math.cos(rad(a))*Math.sin(rad(c))-Math.sin(rad(a))*Math.cos(rad(c))*Math.cos(rad(d-b));return (Math.atan2(y,x)*180/Math.PI+360)%360;};
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const kmTxt=d=>d<1?Math.round(d*1000)+' m':(d<10?d.toFixed(1).replace('.',','):Math.round(d))+' km';
const M=RAW.d.map(r=>({nome:r[0],lat:r[1],lon:r[2],tipo:r[3],conc:r[4],classif:r[5],img:r[6],wp:r[7],qid:r[8],freg:r[11]||'',idx:+r[20]||0}));
const PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{}, PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{};
const nomeVis=m=>PN[m.qid]||m.nome;
const thumb=(img,w)=>'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(img.replace(/ /g,'_'))+'?width='+w;
const d0=new Date(), HOJE=d0.getFullYear()+'-'+String(d0.getMonth()+1).padStart(2,'0')+'-'+String(d0.getDate()).padStart(2,'0');
const DIA_TXT=d0.toLocaleDateString('pt-PT',{day:'numeric',month:'long'});
function hash(s){ let h=2166136261; for(const c of s){ h^=c.charCodeAt(0); h=Math.imul(h,16777619); } return h>>>0; }
function rng(seed){ let a=seed>>>0; return ()=>{ a=(a+0x6D2B79F5)>>>0; let t=a; t=Math.imul(t^t>>>15,t|1); t^=t+Math.imul(t^t>>>7,t|61); return ((t^t>>>14)>>>0)/4294967296; }; }
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
function valor(m){ const c=norm(m.classif); let s=/mundial/.test(c)?12:/monumento nacional/.test(c)?10:/vias/.test(c)?2.5:/interesse publico/.test(c)?6:/municipal/.test(c)?4:3;
  if(m.img)s+=2; if(m.wp)s+=2.5; if(/^(casa|edificio|predio|imovel|moradia|edificios)/.test(norm(m.nome)))s-=1.5; if(m.idx) s+=.8+.4*Math.min(m.idx,4); return Math.max(s,.5); }
const RUMO=['norte','nordeste','este','sudeste','sul','sudoeste','oeste','noroeste'];
const rumo=b=>RUMO[Math.round(b/45)%8];
function partilhar(txt,btn){ if(navigator.share){ navigator.share({text:txt}).catch(()=>{}); return; }
  try{ navigator.clipboard.writeText(txt).then(()=>{ btn.textContent='Copiado!'; setTimeout(()=>btn.textContent='Partilhar',2000); }); }catch(e){} }
const ESTADO=ler('dc_dia',{}); if(!ESTADO[HOJE]) ESTADO[HOJE]={};
for(const k of Object.keys(ESTADO)) if(k<HOJE.slice(0,8)+'01'&&k!==HOJE&&Object.keys(ESTADO).length>60) delete ESTADO[k];
const guardar=()=>gravar('dc_dia',ESTADO);
function mapa(id,z){ const m=L.map(id,{zoomControl:true,attributionControl:true}).setView([39.6,-8.0],z||6);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:17,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(m); return m; }

// ---------- Onde é isto? ----------
(function(){
  const C=M.filter(m=>m.img&&PQ[m.qid]&&/monumento nacional|mundial|interesse p/i.test(m.classif)&&m.lat>36.9&&m.lat<42.2&&m.lon>-9.6&&m.lon<-6.1);
  if(!C.length){ $('onde').hidden=true; return; }
  C.sort((a,b)=>a.qid<b.qid?-1:1);
  const m=C[hash('onde'+HOJE)%C.length], E=ESTADO[HOJE];
  $('odata').textContent='Jogo de '+DIA_TXT+'.';
  $('oimg').src=thumb(m.img,900); $('oimg').onerror=()=>{ $('oimg').hidden=true; };
  $('ocred').innerHTML='Fotografia: <a target="_blank" rel="noopener" href="https://commons.wikimedia.org/wiki/File:'+encodeURIComponent(m.img.replace(/ /g,'_'))+'">Wikimedia Commons</a> (autor e licença na página da imagem).';
  const map=mapa('omapa',6), tent=E.onde||[], marcas=L.layerGroup().addTo(map);
  const pistas=[
    ()=>{ const t=m.tipo.toLowerCase(); if(!t||/patrim|outro|im[oó]vel|conjunto/.test(t)) return 'Fica '+(m.lat>40.3?'a norte':m.lat>38.7?'no centro':'a sul')+' do país.'; return 'É '+(/a$|dade$|gem$|ção$/.test(t.split(' ')[0])?'uma ':'um ')+esc(t)+'.'; },
    ()=>'O concelho começa por «'+esc(m.conc.charAt(0))+'».',
    ()=>'O concelho é <b>'+esc(m.conc)+'</b>.',
    ()=>esc(PQ[m.qid].replace(new RegExp(nomeVis(m).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'),'…'))
  ];
  const cor=d=>d<=15?'🟩':d<=50?'🟨':d<=150?'🟧':'⬜';
  function fim(){
    const ok=tent.length&&tent[tent.length-1]<=15, melhor=Math.min(...tent);
    L.marker([m.lat,m.lon]).addTo(marcas).bindTooltip(esc(nomeVis(m)),{permanent:true});
    map.setView([m.lat,m.lon],8);
    const res='De Caminho · Onde é isto? · '+DIA_TXT+'\n'+tent.map(cor).join('')+(ok?' 🎯':'')+'\nhttps://decaminho.pt/dia/';
    $('ofim').innerHTML=`<p><b>${ok?(tent.length===1?'À primeira! ':'Acertaste! '):'Ficaste a '+kmTxt(melhor)+'. Boa! '}</b>Era <b>${esc(nomeVis(m))}</b>, em ${esc([m.freg,m.conc].filter(Boolean).join(', '))}.</p>
      <p>${esc(PQ[m.qid])}</p><p><a class="btn" href="../#ver=${m.lat},${m.lon}">Ver no mapa e o que há perto</a> <button type="button" class="vbtn sec" id="opart">Partilhar</button></p>
      <p class="note">${tent.map(cor).join(' ')} · Amanhã há outro.</p>`;
    $('ofim').hidden=false; $('oinst').hidden=true; $('opart').onclick=e=>partilhar(res,e.target);
  }
  function mostrarTent(){
    marcas.clearLayers();
    tent.forEach((d,i)=>{ const p=E.ondeP&&E.ondeP[i]; if(p) L.circleMarker(p,{radius:7,color:'#fff',weight:2,fillColor:'#7a2e1f',fillOpacity:.9}).addTo(marcas).bindTooltip(String(i+1)); });
    if(!tent.length){ $('omsg').innerHTML=''; return; }
    const i=tent.length-1, d=tent[i], p=E.ondeP[i], b=bearing(p[0],p[1],m.lat,m.lon);
    let h=d<=15?'<b>Em cheio!</b>':`<b>${cor(d)} A ${kmTxt(d)}.</b> Fica mais para <b>${rumo(b)}</b>.`;
    if(d>15&&tent.length<5) h+='<div class="dica">Pista: '+pistas[Math.min(tent.length-1,pistas.length-1)]()+'</div>';
    $('omsg').innerHTML=h;
  }
  map.on('click',ev=>{ if(tent.length>=5||(tent.length&&tent[tent.length-1]<=15)) return;
    const d=dist(ev.latlng.lat,ev.latlng.lng,m.lat,m.lon); tent.push(Math.round(d*10)/10); E.onde=tent; (E.ondeP=E.ondeP||[]).push([+ev.latlng.lat.toFixed(4),+ev.latlng.lng.toFixed(4)]); guardar();
    mostrarTent(); if(d<=15||tent.length>=5) fim(); });
  mostrarTent(); if(tent.length&&(tent[tent.length-1]<=15||tent.length>=5)) fim();
})();

// ---------- De concelho em concelho (Travle): concelhos.js, gerado de ferramentas/limites_site.py ----------
window.DIA={M,valor,hash,rng,HOJE,DIA_TXT,ESTADO,guardar,mapa,partilhar,kmTxt,esc,norm,dist,nomeVis};

function decPoly(t){ const out=[]; let i=0,la=0,lo=0; while(i<t.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=t.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } out.push([la/1e4,lo/1e4]); } return out; }
(function(){
  const el=$('vjogo'); if(typeof CONCELHOS==='undefined'){ el.innerHTML='<p class="note">O mapa dos concelhos não carregou. Tenta mais tarde.</p>'; return; }
  const C=CONCELHOS.c, N=C.length, cont=i=>C[i][2]>36.8&&C[i][3]>-9.8;   // só o continente (as ilhas não têm vizinhos por terra)
  function bfs(a){ const d=new Array(N).fill(-1); d[a]=0; const q=[a]; while(q.length){ const x=q.shift(); for(const y of C[x][4]) if(d[y]<0){ d[y]=d[x]+1; q.push(y); } } return d; }
  const r=rng(hash('viz'+HOJE)); let A=-1,B=-1,dA=null;
  for(let t=0;t<200&&B<0;t++){ const a=Math.floor(r()*N); if(!cont(a)) continue; const d=bfs(a); const op=[]; for(let i=0;i<N;i++) if(d[i]>=5&&d[i]<=7&&cont(i)) op.push(i); if(op.length){ A=a; B=op[Math.floor(r()*op.length)]; dA=d; } }
  if(B<0){ el.innerHTML='<p class="note">Hoje não há jogo. Volta amanhã!</p>'; return; }
  const dB=bfs(B), D=dA[B], E=ESTADO[HOJE], palp=E.viz||[], ajud=E.vizA||[];
  const idx=new Map(C.map((c,i)=>[norm(c[0]),i]));
  el.innerHTML=`<p>Hoje: de <b>${esc(C[A][0])}</b> a <b>${esc(C[B][0])}</b>, só por concelhos vizinhos. Dá para fazer com ${D-1} pelo meio. Escreve os concelhos por onde passarias, pela ordem que quiseres.</p>
    <div class="vrow"><input id="vin" list="vlista" placeholder="Um concelho vizinho…" autocomplete="off" aria-label="Concelho"><button type="button" id="vok">Juntar</button><button type="button" class="vbtn sec" id="vaj">Uma ajuda</button></div>
    <datalist id="vlista">${C.map((c,i)=>cont(i)?'<option value="'+esc(c[0])+'">':'').join('')}</datalist>
    <p id="vmsg" aria-live="polite"></p><div class="vcad" id="vcad"></div><div id="vmapa" class="vmapa" role="img" aria-label="Mapa dos concelhos do jogo"></div><div id="vfim" hidden></div>`;
  const map=mapa('vmapa',7), lay=L.layerGroup().addTo(map), poli=new Map();
  function forma(i,st){ if(!poli.has(i)) poli.set(i,C[i][5].map(decPoly)); return L.polygon(poli.get(i),st); }
  // contornos de todos, levezinhos: ajuda quem não sabe de cor onde fica cada um
  const base=L.layerGroup().addTo(map);
  for(let i=0;i<N;i++) if(cont(i)) forma(i,{color:'#9a8f80',weight:.6,fill:false,interactive:false}).addTo(base);
  const cor=i=>dA[i]+dB[i]===D?'ok':(dA[i]+dB[i]<=D+2?'lado':'');
  const sq=i=>ajud.includes(i)?'💡':cor(i)==='ok'?'🟩':cor(i)==='lado'?'🟨':'⬜';
  function ligado(){ const S=new Set([A,B,...palp,...ajud]), d=new Map([[A,null]]), q=[A];
    while(q.length){ const x=q.shift(); if(x===B){ const c=[]; let y=B; while(y!=null){ c.unshift(y); y=d.get(y); } return c; } for(const y of C[x][4]) if(S.has(y)&&!d.has(y)){ d.set(y,x); q.push(y); } } return null; }
  function desenhar(){
    lay.clearLayers();
    [A,B].forEach(i=>forma(i,{color:'#7a2e1f',weight:2,fillColor:'#7a2e1f',fillOpacity:.55}).bindTooltip(esc(C[i][0]),{permanent:true,direction:'center',className:'vtt'}).addTo(lay));
    palp.concat(ajud).forEach(i=>{ const c=cor(i); forma(i,{color:'#fff',weight:1,fillColor:c==='ok'?'#2f6b3f':c==='lado'?'#b88a2b':'#8c8c8c',fillOpacity:.7}).bindTooltip(esc(C[i][0])).addTo(lay); });
    $('vcad').innerHTML=palp.concat(ajud).map(i=>`<span class="${cor(i)}">${ajud.includes(i)?'💡 ':''}${esc(C[i][0])}</span>`).join('');
    const c=ligado(); if(c) fim(c);
  }
  function fim(c){
    $('vin').disabled=$('vok').disabled=$('vaj').disabled=true;
    const ver=c.map(i=>{ const L2=M.filter(m=>norm(m.conc)===norm(C[i][0])); L2.sort((a,b)=>valor(b)-valor(a)); return [i,L2[0]]; });
    const res='De Caminho · De concelho em concelho · '+DIA_TXT+'\n'+C[A][0]+' → '+C[B][0]+'\n'+palp.concat(ajud).map(sq).join('')+'\nhttps://decaminho.pt/dia/';
    const n=palp.length+ajud.length;
    $('vfim').innerHTML=`<p><b>${ajud.length>palp.length?'Chegaste! Com umas ajudas, também conta.':n<=D-1?'Perfeito, pelo caminho mais curto!':'Chegaste!'}</b> ${esc(c.map(i=>C[i][0]).join(' → '))}.</p><p>O que havia para ver pelo caminho:</p><ul>`+
      ver.map(([i,m])=>`<li><b>${esc(C[i][0])}</b>${m?': <a href="../#ver='+m.lat+','+m.lon+'">'+esc(nomeVis(m))+'</a>':''}</li>`).join('')+
      `</ul><p><button type="button" class="vbtn sec" id="vpart">Partilhar</button> <span class="note">${palp.concat(ajud).map(sq).join('')} · Amanhã há outro.</span></p>`;
    $('vfim').hidden=false; $('vpart').onclick=e=>partilhar(res,e.target);
    map.fitBounds(L.latLngBounds(c.flatMap(i=>poli.get(i)?poli.get(i).flat():[[C[i][2],C[i][3]]])),{padding:[20,20]});
  }
  function juntar(){ const v=norm($('vin').value.trim()); if(!v) return; let i=idx.get(v);
    if(i==null){ const c=[...idx.keys()].filter(k=>k.startsWith(v)); if(c.length===1) i=idx.get(c[0]); }
    if(i==null||!cont(i)){ $('vmsg').textContent='Não encontrámos esse concelho. Escolhe um da lista.'; return; }
    $('vin').value='';
    if(i===A||i===B||palp.includes(i)||ajud.includes(i)){ $('vmsg').textContent='Esse já lá está.'; return; }
    palp.push(i); E.viz=palp; guardar();
    const c=cor(i); $('vmsg').textContent=c==='ok'?C[i][0]+': está num dos caminhos mais curtos.':c==='lado'?C[i][0]+': quase, fica um bocadinho ao lado.':C[i][0]+': esse fica longe do caminho, mas conta na mesma.';
    desenhar(); }
  $('vok').onclick=juntar; $('vin').onkeydown=e=>{ if(e.key==='Enter'){ e.preventDefault(); juntar(); } };
  $('vaj').onclick=()=>{ // o próximo concelho de um caminho mais curto, a partir do que já está ligado a A
    const S=new Set([A,...palp,...ajud]), vis=new Set([A]), q=[A];
    while(q.length){ const x=q.shift(); for(const y of C[x][4]) if(S.has(y)&&!vis.has(y)){ vis.add(y); q.push(y); } }
    let best=null; for(const x of vis) for(const y of C[x][4]) if(!S.has(y)&&y!==B&&dA[y]+dB[y]===D&&(best==null||dB[y]<dB[best])) best=y;
    if(best==null){ for(let y=0;y<N;y++) if(!S.has(y)&&y!==B&&dA[y]+dB[y]===D&&dA[y]===1){ best=y; break; } }
    if(best==null) return; ajud.push(best); E.vizA=ajud; guardar(); $('vmsg').textContent='Experimenta '+C[best][0]+'.'; desenhar(); };
  desenhar(); map.fitBounds(L.latLngBounds([[C[A][2],C[A][3]],[C[B][2],C[B][3]]]),{padding:[40,40]});
})();

// ---------- O monumento do dia, a pé ----------
(function(){
  let R=3, aqui=null;
  document.querySelectorAll('.actl [data-r]').forEach(b=>b.onclick=()=>{ R=+b.dataset.r; document.querySelectorAll('.actl [data-r]').forEach(x=>x.classList.toggle('on',x===b)); if(aqui) escolher(); });
  const MISS={pelourinho:'Fotografa o remate do topo: uma esfera armilar, umas armas, uma ferragem?',chafariz:'Encontra as bicas e uma data gravada na pedra, e fotografa-as.',cruzeiro:'Fotografa as figuras de cada lado da cruz: muitas vezes Cristo de um lado e a Senhora do outro.',
    muralha:'Procura duas maneiras diferentes de assentar as pedras no mesmo muro e fotografa o sítio onde se encontram.',convento:'Encontra o símbolo da ordem religiosa numa porta ou fachada e fotografa-o.',igreja:'Fotografa o portal: colunas, figuras e, às vezes, uma data na pedra de cima.',
    capela:'Fotografa o alpendre ou os azulejos, e procura o santo a quem é dedicada.',ponte:'Conta os arcos e fotografa um de perto: redondo ou bicudo?',casa:'Procura um brasão, as cantarias das janelas ou os ferros da varanda, e fotografa o que mais te chamar a atenção.',
    arqueo:'Fotografa o sítio com a paisagem à volta: o que terá feito alguém escolher este lugar?',outro:'Encontra o pormenor que o distingue do que está à volta e fotografa-o.'};
  const TIP=[['pelourinho',/pelourinho/],['chafariz',/chafariz|fonte|fontanario/],['cruzeiro',/cruzeiro|cruz /],['muralha',/muralha|cerca|torre|\bporta\b|castelo|fortaleza|baluarte/],['convento',/mosteiro|convento/],['igreja',/igreja|se |catedral|basilica|matriz/],['capela',/capela|ermida|santuario|alminha/],['ponte',/ponte|aqueduto/],['casa',/casa|edificio|predio|imovel|moradia|solar|palacete|palacio|habitacao/],['arqueo',/anta|dolmen|menir|castro|villa|romano|ruinas|necropole/]];
  const tipoDe=m=>{ const s=' '+norm(m.nome+' '+m.tipo)+' '; for(const [k,r] of TIP) if(r.test(s)) return k; return 'outro'; };
  const vistos=new Set(); try{ const c=JSON.parse(localStorage.getItem('dc_colecoes')||'{}'); for(const k in c) for(const p in c[k]) vistos.add(p); }catch(e){}
  const SEQ=ler('dc_dia_ape',{ult:'',seq:0,tot:0,feitos:[]});
  const ontem=(()=>{ const d=new Date(d0); d.setDate(d.getDate()-1); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); })();
  function seqTxt(){ const s=SEQ.ult===HOJE||SEQ.ult===ontem?SEQ.seq:0; $('aseq').textContent=SEQ.tot?`Já foste a ${SEQ.tot} ${SEQ.tot===1?'monumento do dia':'monumentos do dia'}${s>1?', '+s+' dias seguidos':''}. Fica guardado só neste aparelho.`:''; }
  seqTxt();
  let ART=null;
  function artigo(m){ if(typeof ARTIGOS!=='undefined') return Promise.resolve(ARTIGOS[m.qid]);
    ART=ART||new Promise(ok=>{ const s=document.createElement('script'); s.src='../artigos.js'; s.onload=()=>ok(); s.onerror=()=>ok(); document.head.appendChild(s); });
    return ART.then(()=>typeof ARTIGOS!=='undefined'?ARTIGOS[m.qid]:null); }
  function noCaminho(a,b){ // os nossos sítios a menos de 120 m da linha reta até lá
    const k=Math.cos(rad(a.lat)), out=[];
    const ax=a.lon*k, ay=a.lat, bx=b.lon*k, by=b.lat, dx=bx-ax, dy=by-ay, l2=dx*dx+dy*dy||1e-12;
    for(const m of M){ if(m===b||m.lat<Math.min(a.lat,b.lat)-.01||m.lat>Math.max(a.lat,b.lat)+.01||m.lon<Math.min(a.lon,b.lon)-.01||m.lon>Math.max(a.lon,b.lon)+.01) continue;
      const px=m.lon*k, py=m.lat, t=((px-ax)*dx+(py-ay)*dy)/l2; if(t<.05||t>.95) continue; const d=Math.hypot(px-ax-t*dx,py-ay-t*dy)*111.2; if(d<.12) out.push({m,t}); }
    return out.sort((x,y)=>valor(y.m)-valor(x.m)).slice(0,3).sort((x,y)=>x.t-y.t).map(x=>x.m);
  }
  function escolher(){
    const C=[];
    for(const m of M){ if(Math.abs(m.lat-aqui.lat)>R/90||Math.abs(m.lon-aqui.lon)>R/70) continue; const d=dist(aqui.lat,aqui.lon,m.lat,m.lon); if(d>R||d<.15) continue;
      let v=valor(m)+(PQ[m.qid]?3:0)-(vistos.has(m.lat+','+m.lon)?6:0)-(SEQ.feitos.includes(m.qid||m.nome)?8:0); C.push({m,d,v}); }
    if(!C.length){ $('aest').textContent='Não encontrámos nada a menos de '+R+' km. Experimenta uma distância maior.'; $('ares').innerHTML=''; return; }
    C.sort((a,b)=>b.v-a.v); const top=C.slice(0,8), r=rng(hash('ape'+HOJE+Math.round(aqui.lat*50)+','+Math.round(aqui.lon*50)));
    const x=top[Math.floor(r()*top.length)], m=x.m, min=Math.round(x.d*1.25/4.5*60);
    $('aest').textContent='';
    const pass=noCaminho(aqui,m), feito=ESTADO[HOJE].ape===(m.qid||m.nome);
    const lugar=[m.freg,m.conc].filter(Boolean).join(', ');
    let vai=`Vá até ${/^(igreja|capela|ermida|torre|casa|fonte|ponte|muralha|cerca|anta|villa|necr)/i.test(m.nome)?'à':'ao'} <b>${esc(nomeVis(m))}</b>, a ${kmTxt(x.d)} daqui, uns ${min} minutos a pé.`;
    const base=PQ[m.qid]?' '+esc(PQ[m.qid]):'';
    const cam=pass.length?` No caminho passa perto de ${pass.map(p=>esc(nomeVis(p))).join(', ').replace(/, ([^,]*)$/,' e $1')}.`:'';
    $('ares').innerHTML=`<p class="vai">${vai}${base}${cam}</p>
      <div id="aart"></div>
      <div class="miss"><b>Missão de foto.</b> ${esc(MISS[tipoDe(m)])}</div>
      <p class="note">${esc(m.tipo)} · ${esc(lugar)} · ${esc(m.classif)}</p>
      <p><a class="btn" href="../#ver=${m.lat},${m.lon}">Abrir no mapa</a> ${window.Voz&&Voz.disponivel?'<button type="button" class="vbtn sec" id="aouvir">▶ Ouvir</button>':''} <button type="button" class="vbtn${feito?' sec':''}" id="afeito">${feito?'✓ Feito hoje':'Fui lá e fotografei'}</button></p>
      ${m.img?'':'<p class="note">Este sítio ainda não tem fotografia livre. A tua pode ser a primeira: <a href="../fotografar/">publica-a no Commons</a>.</p>'}`;
    artigo(m).then(a=>{ if(a&&a[0]&&$('aart')){ const p=a[0].split('\n\n'); $('aart').innerHTML='<p>'+esc(p[p.length>2?2:0])+'</p>'; } });
    if($('aouvir')) $('aouvir').onclick=()=>{ if(Voz.aFalar()){ Voz.calar(); return; } Voz.falar($('ares').querySelector('.vai').textContent+' '+($('aart').textContent||'')+' Missão de foto: '+MISS[tipoDe(m)]); };
    $('afeito').onclick=()=>{ if(ESTADO[HOJE].ape) return; ESTADO[HOJE].ape=m.qid||m.nome; guardar();
      if(SEQ.ult!==HOJE){ SEQ.seq=SEQ.ult===ontem?SEQ.seq+1:1; SEQ.tot++; SEQ.ult=HOJE; } SEQ.feitos=(SEQ.feitos||[]).concat(m.qid||m.nome).slice(-300); gravar('dc_dia_ape',SEQ);
      $('afeito').textContent='✓ Feito hoje'; $('afeito').classList.add('sec'); seqTxt(); };
  }
  $('aaqui').onclick=()=>{ if(!navigator.geolocation){ $('aest').textContent='Este aparelho não dá a posição.'; return; }
    $('aest').textContent='A procurar a tua posição…';
    navigator.geolocation.getCurrentPosition(p=>{ aqui={lat:p.coords.latitude,lon:p.coords.longitude}; escolher(); },()=>{ $('aest').textContent='Não foi possível saber onde estás. Podes experimentar a partir de um sítio: escreve #em=Tomar no fim do endereço.'; },{timeout:15000,maximumAge:60000}); };
  // em casa: #em=Terra (o centro com mais património dessa terra) ou #em=lat,lon
  const h=decodeURIComponent((location.hash.match(/#em=([^&]+)/)||[])[1]||'');
  if(h){ const c=h.match(/^(-?\d+\.?\d*),(-?\d+\.?\d*)$/); if(c) aqui={lat:+c[1],lon:+c[2]};
    else { const L2=M.filter(m=>norm(m.conc)===norm(h)); if(L2.length){ L2.sort((a,b)=>valor(b)-valor(a)); aqui={lat:L2[0].lat+.004,lon:L2[0].lon+.004}; } }
    if(aqui){ $('aest').textContent='A partir de '+h+'.'; escolher(); } }
})();
})();
