// Mapa por descobrir (17 nov 2026, ideia 2.1 do relatório «ideias de outros mundos»): o mapa começa em branco e cada concelho
// e freguesia ganha cor quando se passa por lá (GPS ligado, localStorage dc_rasto, gravado pelo index.html) e mais cor
// quando se para (carimbos do passaporte, dc_colecoes) ou se marca «Já lá estive» (dc_descobrir). Tudo neste aparelho.
// Em casa também serve: marcar as viagens de antes, escolher o concelho onde se vive e ver as freguesias que faltam.
// 18 nov 2026 (modelo do mapa dos estados do Atlas Obscura): um toque marca ou tira o concelho, total sempre à vista,
// imagem do mapa pintado para partilhar (canvas, feito no aparelho).
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const slug=s=>norm(s).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const gravar=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
if(typeof CONCELHOS==='undefined'){ $('dres').textContent='O mapa dos concelhos não carregou. Tenta mais tarde.'; return; }
function decPoly(t){ const out=[]; let i=0,la=0,lo=0; while(i<t.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=t.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } out.push([la/1e4,lo/1e4]); } return out; }
function prep(lista,ia){ return lista.map(r=>{ const an=r[ia].map(decPoly); let a=90,b=180,c=-90,d=-180; for(const x of an) for(const [la,lo] of x){ if(la<a)a=la; if(lo<b)b=lo; if(la>c)c=la; if(lo>d)d=lo; } return {r,an,bb:[a,b,c,d]}; }); }
function dentro(la,lo,an){ let c=false; for(const x of an) for(let i=0,j=x.length-1;i<x.length;j=i++){ const [a,b]=x[i],[cc,d]=x[j]; if((a>la)!==(cc>la)&&lo<(d-b)*(la-a)/(cc-a)+b) c=!c; } return c; }
function onde(P,la,lo){ for(let i=0;i<P.length;i++){ const [a,b,c,d]=P[i].bb; if(la<a||la>c||lo<b||lo>d) continue; if(dentro(la,lo,P[i].an)) return i; } return -1; }

const C=prep(CONCELHOS.c,5);
// pontos: por onde passei (quadrículas de ~1 km) e onde parei (carimbos)
const rasto=Object.keys(ler('dc_rasto',{})).map(k=>k.split(',').map(x=>+x/100));
const paragens=[]; { const c=ler('dc_colecoes',{}); for(const k in c) for(const p in c[k]){ const [a,b]=p.split(',').map(Number); if(!isNaN(a)&&!isNaN(b)) paragens.push([a,b]); } }
const MAN=ler('dc_descobrir',{c:{},f:{}}); MAN.c=MAN.c||{}; MAN.f=MAN.f||{};
const nivC=new Array(C.length).fill(0);
for(const [la,lo] of rasto){ const i=onde(C,la,lo); if(i>=0&&nivC[i]<1) nivC[i]=1; }
for(const [la,lo] of paragens){ const i=onde(C,la,lo); if(i>=0) nivC[i]=2; }
const nivel=i=>MAN.c[CONCELHOS.c[i][0]]?2:nivC[i];
const COR=['#d9d3c7','#e3b27a','#7a2e1f'];
// Desafiar um amigo (19 nov 2026, «ideias para um site incontornável», 5): os concelhos conhecidos vão dentro da própria
// ligação (um bit por concelho, ~52 letras); quem a abre vê o mapa dos dois. Nada passa por um servidor.
const b64=u=>btoa(String.fromCharCode(...u)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const deb64=t=>{ try{ const s=atob(t.replace(/-/g,'+').replace(/_/g,'/')); return Uint8Array.from(s,c=>c.charCodeAt(0)); }catch(e){ return null; } };
const COR_D={ambos:'#7a2e1f',amigo:'#3b6ea5',eu:'#e3b27a',nada:'#d9d3c7'};
let AMIGO=null, AMIGO_N='';
{ const h=location.hash.match(/^#d=([\w-]+)(?:&n=([^&]*))?/); if(h){ const u=deb64(h[1]); if(u){ AMIGO=CONCELHOS.c.map((_,i)=>!!(u[i>>3]&(1<<(i&7)))); try{ AMIGO_N=decodeURIComponent(h[2]||'').slice(0,30); }catch(e){} } } }
function corDesafio(i){ const eu=nivel(i)===2, ele=AMIGO[i]; return eu&&ele?COR_D.ambos:ele?COR_D.amigo:eu?COR_D.eu:COR_D.nada; }
function comparar(){ const box=$('ddes'); let a=0,e=0,c=0; const soEle=[];
  for(let i=0;i<C.length;i++){ const eu=nivel(i)===2, ele=AMIGO[i]; if(ele) a++; if(eu) e++; if(eu&&ele) c++; if(ele&&!eu) soEle.push(CONCELHOS.c[i][0]); }
  const quem=AMIGO_N?esc(AMIGO_N):'O teu amigo';
  box.hidden=false;
  box.innerHTML=`<p><b>${quem} conhece ${a} concelhos; tu conheces ${e}.</b> ${c?`Têm ${c} em comum.`:'Ainda não têm nenhum em comum.'} ${e>a?'Vais à frente!':e===a?'Estão empatados.':`Falta${a-e>1?'m':''}-te ${a-e} para ${AMIGO_N?'apanhares '+esc(AMIGO_N):'o apanhares'}.`}</p>
    ${soEle.length?`<p>Onde ${AMIGO_N?esc(AMIGO_N):'ele ou ela'} já esteve e tu não: ${soEle.slice(0,8).map(n=>`<a href="../terras/${slug(n)}/">${esc(n)}</a>`).join(', ')}${soEle.length>8?` e mais ${soEle.length-8}`:''}.</p>`:''}
    <p class="lg"><span><i style="background:${COR_D.ambos}"></i>os dois</span><span><i style="background:${COR_D.amigo}"></i>só ${quem.toLowerCase()==='o teu amigo'?'o amigo':quem}</span><span><i style="background:${COR_D.eu}"></i>só tu</span></p>
    <p><button type="button" class="dbtn" id="ddesv">Responder com o meu mapa</button> <button type="button" class="dlink" id="ddesx">Ver só o meu</button></p>`;
  $('ddesv').onclick=desafiar; $('ddesx').onclick=()=>{ AMIGO=null; box.hidden=true; try{ history.replaceState(null,'',location.pathname); }catch(e){} pintar(); }; }
function desafiar(){ const b=$('dtoque'); let nome=''; try{ nome=(localStorage.getItem('dc_desafio_nome')||''); }catch(e){}
  b.hidden=false; b.innerHTML='<label>O teu nome, para o amigo saber quem o desafia (podes deixar em branco): <input id="ddesn" maxlength="30" style="padding:6px 8px;border:1px solid var(--line);border-radius:6px;font:inherit"></label> <button type="button" class="dbtn" id="ddesgo">Enviar desafio</button>';
  $('ddesn').value=nome; $('ddesgo').onclick=()=>enviarDesafio($('ddesn').value); }
async function enviarDesafio(n){ const u=new Uint8Array(Math.ceil(C.length/8)); for(let i=0;i<C.length;i++) if(nivel(i)===2) u[i>>3]|=1<<(i&7);
  const nome=String(n||'').trim().slice(0,30); try{ localStorage.setItem('dc_desafio_nome',nome); }catch(e){}
  const url='https://decaminho.pt/descobrir/#d='+b64(u)+(nome?'&n='+encodeURIComponent(nome):''), [n2]=contas(), txt=`Conheço ${n2} dos ${C.length} concelhos de Portugal. E tu? Vê os nossos mapas lado a lado:`;
  try{ if(navigator.share){ await navigator.share({title:'De Caminho',text:txt,url}); return; } }catch(e){ if(e&&e.name==='AbortError') return; }
  try{ await navigator.clipboard.writeText(txt+' '+url); alertar('Ligação copiada. Cola-a numa mensagem ao teu amigo.'); }catch(e){ alertar(url); } }
function alertar(t){ const b=$('dtoque'); b.hidden=false; b.textContent=t; }

const map=L.map('dmapa',{zoomControl:true,keyboard:false}).setView([39.6,-8.0],7);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:15,opacity:.5,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
const camC=L.layerGroup().addTo(map), formas=[];
function contas(){ let n2=0,n1=0; for(let i=0;i<C.length;i++){ const v=nivel(i); if(v===2) n2++; else if(v===1) n1++; } return [n2,n1]; }
function resumo(){ const [n2,n1]=contas();
  $('dnum').innerHTML=`<b>${n2}</b><span> de ${C.length}</span>`;
  $('dres').innerHTML=n2||n1?`Já conheces <b>${n2}</b> dos ${C.length} concelhos${n1?` e passaste por mais <b>${n1}</b>`:''}. ${n2+n1<C.length/10?'Há muito por descobrir!':n2+n1<C.length/2?'Bom caminho!':'Já conheces bem o país!'}`:
    `Toca nos concelhos onde já estiveste.`;
  $('dpart').style.visibility=$('ddesb').style.visibility=n2?'visible':'hidden'; info(); if(AMIGO) comparar(); }
function pintar(){ camC.clearLayers(); formas.length=0;
  C.forEach((c,i)=>{ const v=nivel(i), cor=AMIGO?corDesafio(i):COR[v], p=L.polygon(c.an,{color:'#fff',weight:.7,fillColor:cor,fillOpacity:v||(AMIGO&&AMIGO[i])?.75:.55});
    p.bindTooltip(esc(c.r[0]),{sticky:true}); p.on('click',()=>popup(i)); p.addTo(camC); formas[i]=p; });
  resumo(); }
// um toque: marca ou tira «Já lá estive»; por baixo do mapa fica o concelho tocado, com ligações e «Desfazer»
let ultimo=null;
function popup(i,p){ const nome=CONCELHOS.c[i][0];
  if(nivC[i]<2){ if(MAN.c[nome]) delete MAN.c[nome]; else MAN.c[nome]=new Date().toISOString().slice(0,10); gravar('dc_descobrir',MAN); }
  ultimo=i; pintar(); }
function info(){ const box=$('dtoque'); if(ultimo==null){ box.hidden=true; return; } const i=ultimo, nome=CONCELHOS.c[i][0], v=nivel(i), man=!!MAN.c[nome];
  box.hidden=false;
  box.innerHTML=`<b>${esc(nome)}</b>: ${nivC[i]===2?'já paraste aqui.':man?'marcado, já lá estiveste.':v===1?'já passaste por aqui.':'por descobrir.'}
    ${nivC[i]<2?`<button type="button" class="dlink" data-m>${man?'Desfazer':'Marcar'}</button>`:''} · <a href="../terras/${slug(nome)}/">O que ver em ${esc(nome)}</a> · <button type="button" class="dlink" data-f>Freguesias</button>`;
  const m=box.querySelector('[data-m]'); if(m) m.onclick=()=>popup(i);
  box.querySelector('[data-f]').onclick=()=>{ $('dmeu').value=nome; freguesias(nome,true); $('dconc').scrollIntoView({behavior:'smooth'}); }; }
// freguesias: só se carregam quando são precisas (ficheiro maior)
let F=null, FL=null, camF=null;
function carregarF(){ FL=FL||new Promise((ok,ko)=>{ const s=document.createElement('script'); s.src='../freguesias.js?v=f94dea9322'; s.onload=()=>{ F=prep(FREGUESIAS.f,5); ok(); }; s.onerror=ko; document.head.appendChild(s); }); return FL; }
function freguesias(nome,zoom){
  gravar('dc_meu_conc',nome); const ci=CONCELHOS.c.findIndex(c=>c[0]===nome); if(ci<0) return;
  $('dfreg').innerHTML='<p class="note">A carregar as freguesias…</p>';
  carregarF().then(()=>{
    const idx=[]; F.forEach((f,i)=>{ if(f.r[2]===ci) idx.push(i); });
    const niv=new Map(idx.map(i=>[i,MAN.f[F[i].r[0]+'|'+nome]?2:0]));
    const sub=idx.map(i=>F[i]);
    for(const [la,lo] of rasto){ const [a,b,c,d]=C[ci].bb; if(la<a||la>c||lo<b||lo>d) continue; const k=onde(sub,la,lo); if(k>=0&&niv.get(idx[k])<1) niv.set(idx[k],1); }
    for(const [la,lo] of paragens){ const k=onde(sub,la,lo); if(k>=0) niv.set(idx[k],2); }
    if(camF) map.removeLayer(camF); camF=L.layerGroup().addTo(map);
    idx.forEach(i=>{ const v=niv.get(i), p=L.polygon(F[i].an,{color:'#23201b',weight:.8,fillColor:COR[v],fillOpacity:v?.8:.35}); p.bindTooltip(esc(F[i].r[0]),{sticky:true});
      p.on('click',()=>{ const k=F[i].r[0]+'|'+nome; if(MAN.f[k]) delete MAN.f[k]; else MAN.f[k]=1; gravar('dc_descobrir',MAN); freguesias(nome,false); }); p.addTo(camF); });
    const ok=idx.filter(i=>niv.get(i)===2).length, pass=idx.filter(i=>niv.get(i)===1).length, falta=idx.length-ok;
    $('dfreg').innerHTML=`<p>${falta?`Conheces <b>${ok}</b> de ${idx.length} freguesias de ${esc(nome)}${pass?` (e passaste por mais ${pass})`:''}. Falta${falta===1?'':'m'}-te <b>${falta}</b>.`:`Conheces as ${idx.length} freguesias de ${esc(nome)}. Parabéns!`}</p>
      <p class="note">No mapa, toca numa freguesia para a marcares como conhecida (ou tirares a marca).</p>
      <ul class="dfl">${idx.map(i=>`<li class="${niv.get(i)===2?'ok':niv.get(i)===1?'p1':''}">${niv.get(i)===2?'✓ ':''}${esc(F[i].r[0])}</li>`).join('')}</ul>`;
    if(zoom) map.fitBounds(L.latLngBounds([[C[ci].bb[0],C[ci].bb[1]],[C[ci].bb[2],C[ci].bb[3]]]),{padding:[20,20]});
  }).catch(()=>{ $('dfreg').innerHTML='<p class="note">As freguesias não carregaram. Tenta mais tarde.</p>'; });
}

// imagem para partilhar: o continente grande, Madeira e Açores em caixas pequenas, e o total
function imagem(){ const W=1080,H=1350,c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d');
  x.fillStyle='#f4efe4'; x.fillRect(0,0,W,H);
  const caixas=[{bb:[36.9,-9.6,42.2,-6.15],r:[470,190,560,1000]},{bb:[32.35,-17.35,33.15,-16.2],r:[60,1000,260,150]},{bb:[36.9,-31.4,39.8,-24.9],r:[60,720,370,220]}];
  for(const k of caixas){ const [a,b,cc,d]=k.bb, [rx,ry,rw,rh]=k.r, kx=Math.min(rw/(d-b),rh/(cc-a)/1.25);
    const px=lo=>rx+(lo-b)*kx, py=la=>ry+(cc-la)*kx*1.25;
    if(k!==caixas[0]){ x.strokeStyle='#d9cdb8'; x.lineWidth=2; x.strokeRect(rx-8,ry-8,(d-b)*kx+16,(cc-a)*kx*1.25+16); }
    C.forEach((cn,i)=>{ const [la0,lo0,la1,lo1]=cn.bb; if(la1<a||la0>cc||lo1<b||lo0>d) return;
      x.beginPath(); for(const anel of cn.an){ anel.forEach(([la,lo],j)=>j?x.lineTo(px(lo),py(la)):x.moveTo(px(lo),py(la))); x.closePath(); }
      x.fillStyle=COR[nivel(i)]; x.fill('evenodd'); x.strokeStyle='#fff'; x.lineWidth=1; x.stroke(); }); }
  const [n2]=contas();
  x.fillStyle='#7a2e1f'; x.font='600 64px "Familjen Grotesk",Inter,sans-serif'; x.fillText('Já conheço '+n2+' dos '+C.length,60,100);
  x.fillStyle='#665e52'; x.font='36px Inter,sans-serif'; x.fillText('concelhos de Portugal',60,150);
  x.fillStyle='#23201b'; x.font='600 34px Inter,sans-serif'; x.fillText('Quantos conheces tu?',60,H-110);
  x.fillStyle='#7a2e1f'; x.font='32px Inter,sans-serif'; x.fillText('decaminho.pt/descobrir',60,H-60);
  return c; }
$('ddesb').onclick=desafiar;
$('dpart').onclick=async()=>{ const c=imagem(), [n2]=contas(), txt=`Já conheço ${n2} dos ${C.length} concelhos de Portugal. Quantos conheces tu? https://decaminho.pt/descobrir/`;
  const blob=await new Promise(ok=>c.toBlob(ok,'image/png')); const f=new File([blob],'o-meu-mapa-de-caminho.png',{type:'image/png'});
  if(navigator.canShare&&navigator.canShare({files:[f]})){ try{ await navigator.share({files:[f],text:txt}); return; }catch(e){ if(e&&e.name==='AbortError') return; } }
  const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=f.name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href),5000); };
CONCELHOS.c.map(c=>c[0]).sort((a,b)=>a.localeCompare(b,'pt')).forEach(n=>{ const o=document.createElement('option'); o.value=o.textContent=n; $('dmeu').appendChild(o); });
$('dmeu').onchange=()=>{ if($('dmeu').value) freguesias($('dmeu').value,true); };
pintar();
const meu=ler('dc_meu_conc',''); if(meu&&CONCELHOS.c.some(c=>c[0]===meu)){ $('dmeu').value=meu; freguesias(meu,false); }
})();
