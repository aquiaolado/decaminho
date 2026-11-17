// Mapa por descobrir (17 nov 2026, ideia 2.1 do relatório «ideias de outros mundos»): o mapa começa em branco e cada concelho
// e freguesia ganha cor quando se passa por lá (GPS ligado, localStorage dc_rasto, gravado pelo index.html) e mais cor
// quando se para (carimbos do passaporte, dc_colecoes) ou se marca «Já lá estive» (dc_descobrir). Tudo neste aparelho.
// Em casa também serve: marcar as viagens de antes, escolher o concelho onde se vive e ver as freguesias que faltam.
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

const map=L.map('dmapa',{zoomControl:true}).setView([39.6,-8.0],7);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:15,opacity:.5,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
const camC=L.layerGroup().addTo(map), formas=[];
function resumo(){ let n2=0,n1=0; for(let i=0;i<C.length;i++){ const v=nivel(i); if(v===2) n2++; else if(v===1) n1++; }
  $('dres').innerHTML=n2||n1?`Conheces <b>${n2}</b> de ${C.length} concelhos${n1?` e já passaste por mais <b>${n1}</b>`:''}. ${n2+n1<C.length/10?'Há muito por descobrir!':n2+n1<C.length/2?'Bom caminho!':'Já conheces bem o país!'}`:
    `Ainda não conheces nenhum concelho no De Caminho. Liga a viagem, carimba sítios no passaporte, ou toca num concelho e marca «Já lá estive».`; }
function pintar(){ camC.clearLayers(); formas.length=0;
  C.forEach((c,i)=>{ const v=nivel(i), p=L.polygon(c.an,{color:'#fff',weight:.7,fillColor:COR[v],fillOpacity:v?.75:.55});
    p.bindTooltip(esc(c.r[0]),{sticky:true}); p.on('click',()=>popup(i,p)); p.addTo(camC); formas[i]=p; });
  resumo(); }
function popup(i,p){ const nome=CONCELHOS.c[i][0], v=nivel(i), man=!!MAN.c[nome];
  const div=document.createElement('div');
  div.innerHTML=`<b>${esc(nome)}</b><br>${v===2?(man&&!nivC[i]?'Marcaste que já lá estiveste.':'Já paraste aqui.'):v===1?'Já passaste por aqui.':'Por descobrir.'}<br>
    <button type="button" class="dbtn" data-m>${man?'Tirar a marca':'Já lá estive'}</button> <button type="button" class="dbtn" data-f>Freguesias</button><br><a href="../terras/${slug(nome)}/">O que ver em ${esc(nome)}</a>`;
  div.querySelector('[data-m]').onclick=()=>{ if(man) delete MAN.c[nome]; else MAN.c[nome]=new Date().toISOString().slice(0,10); gravar('dc_descobrir',MAN); map.closePopup(); pintar(); };
  div.querySelector('[data-f]').onclick=()=>{ map.closePopup(); $('dmeu').value=nome; freguesias(nome,true); };
  p.bindPopup(div).openPopup(); }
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
CONCELHOS.c.map(c=>c[0]).sort((a,b)=>a.localeCompare(b,'pt')).forEach(n=>{ const o=document.createElement('option'); o.value=o.textContent=n; $('dmeu').appendChild(o); });
$('dmeu').onchange=()=>{ if($('dmeu').value) freguesias($('dmeu').value,true); };
pintar();
const meu=ler('dc_meu_conc',''); if(meu&&CONCELHOS.c.some(c=>c[0]===meu)){ $('dmeu').value=meu; freguesias(meu,false); }
})();
