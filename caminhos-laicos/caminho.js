/* Motor dos caminhos laicos do De Caminho (20 nov 2026).
   Cada página define window.CAMINHO (gerado por ferramentas/caminhos_laicos.py) e este ficheiro desenha:
   mapa com etapas (traçado a pé FOSSGIS calculado no navegador, só entre pontos fixos), passaporte com carimbos
   verificados no próprio aparelho, certificado em canvas, etapas com «Ouvir», e «Fazer em casa» (somar km
   andados em qualquer sítio e avançar no mapa do caminho). Tudo guardado só neste aparelho, em dc_caminhos.
   A posição de quem lê nunca sai do aparelho. */
(function(){
'use strict';
const K=window.CAMINHO; if(!K) return;
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CH='dc_caminhos';
let EST={};try{EST=JSON.parse(localStorage.getItem(CH)||'{}')||{};}catch(e){EST={};}
if(!EST[K.id]) EST[K.id]={c:{},nome:''};
const C=EST[K.id]; if(!C.c) C.c={}; if(!Array.isArray(C.casa)) C.casa=[];
function guarda(){try{localStorage.setItem(CH,JSON.stringify(EST));}catch(e){}}
function dist(a,b,c,d){const r=Math.PI/180,x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 12742000*Math.asin(Math.sqrt(x));}
const hoje=()=>new Date().toISOString().slice(0,10);
const dataPT=s=>s?s.split('-').reverse().join('/'):'';
const kmPT=n=>(Math.round(n*10)/10).toString().replace('.',',');
const TODOS=K.carimbos.concat(K.extra||[]);
const PRINC=K.carimbos;
const partida=PRINC[0][0], chegada=PRINC[PRINC.length-1][0];
const cor=K.cor||'#7a2e1f', cor2=K.cor2||'#9e4622';

// ---------- passaporte ----------
function desenhaCarimbos(){
  $('carimbos').innerHTML=TODOS.map(k=>{const v=C.c[k[0]];
    return `<div class="carimbo${v?(v.g?' ok':' palavra'):''}"><span class="sel">${esc(k[1])}</span>${v?`Carimbado a ${dataPT(v.d)}${v.g?'':' (de palavra)'}`:`<button data-c="${k[0]}">Carimbar aqui</button><br><button class="sec" data-p="${k[0]}">De palavra</button>`}</div>`;}).join('');
  $('carimbos').querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>carimbar(b.dataset.c));
  $('carimbos').querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{C.c[b.dataset.p]={d:hoje(),g:0};guarda();desenhaCarimbos();});
}
function carimbar(id){
  const k=TODOS.find(x=>x[0]===id);
  if(!navigator.geolocation){$('estado').textContent='Este aparelho não tem GPS. Podes carimbar de palavra.';return;}
  $('estado').textContent='A ver onde estás…';
  navigator.geolocation.getCurrentPosition(p=>{
    const m=dist(p.coords.latitude,p.coords.longitude,k[2],k[3]);
    if(m<=k[4]+Math.min(p.coords.accuracy||0,200)){C.c[id]={d:hoje(),g:1};guarda();desenhaCarimbos();$('estado').textContent='Carimbado: '+k[1]+'.';}
    else $('estado').textContent='Ainda estás a '+(m>=1000?kmPT(m/1000)+' km':Math.round(m)+' m')+' deste carimbo.';
  },()=>{$('estado').textContent='Não consegui saber onde estás. Liga a localização ou carimba de palavra.';},{enableHighAccuracy:true,timeout:15000,maximumAge:60000});
}
const nPrinc=()=>PRINC.filter(k=>C.c[k[0]]).length;
const podeCert=()=>C.c[partida]&&C.c[chegada]&&nPrinc()>=K.minimo;
const totalCasa=()=>C.casa.reduce((s,x)=>s+(+x.km||0),0);
const kmTotal=()=>K.etapas.reduce((s,e)=>s+e.km,0);

// ---------- certificado ----------
function certificado(modo){
  const cv=$('cert'),g=cv.getContext('2d'),W=cv.width,H=cv.height,emCasa=modo==='casa';
  g.fillStyle='#f4efe4';g.fillRect(0,0,W,H);
  g.strokeStyle=cor;g.lineWidth=6;g.strokeRect(30,30,W-60,H-60);g.lineWidth=2;g.strokeRect(44,44,W-88,H-88);
  g.fillStyle=cor;g.textAlign='center';
  g.font='600 30px Inter,sans-serif';g.fillText('DE CAMINHO · CAMINHOS LAICOS',W/2,120);
  g.font='600 68px Fraunces,serif';g.fillText(K.nome,W/2,205);
  g.fillStyle='#23201b';g.font='28px Inter,sans-serif';g.fillText(K.de+' → '+K.para+' · cerca de '+kmTotal()+' km'+(emCasa?' feitos em casa':' a pé'),W/2,255);
  g.font='30px Inter,sans-serif';g.fillText('Certifica-se que',W/2,335);
  g.font='600 58px Fraunces,serif';g.fillText(C.nome||'quem fez o caminho',W/2,415);
  g.font='30px Inter,sans-serif';
  if(emCasa){const ds=C.casa.map(x=>x.d).sort();g.fillText('andou os '+kmTotal()+' km do '+K.nome+', de '+dataPT(ds[0])+' a '+dataPT(ds[ds.length-1])+'.',W/2,475);}
  else{const ds=Object.values(C.c).map(v=>v.d).sort();g.fillText('fez o '+K.nome+', de '+dataPT(ds[0])+' a '+dataPT(C.c[chegada].d)+'.',W/2,475);}
  const all=emCasa?K.etapas.map((e,i)=>[String(i+1),e.n.split(' → ')[1]||e.n]):TODOS,w=(W-160)/all.length,R=Math.min(62,w/2-6);
  all.forEach((k,i)=>{const v=emCasa?{d:'',g:1}:C.c[k[0]],x=80+w*i+w/2,y=620;
    g.beginPath();g.arc(x,y,R,0,7);g.setLineDash(v?[]:[6,6]);g.strokeStyle=v?(v.g?cor:cor2):'#c9bfae';g.lineWidth=4;g.stroke();g.setLineDash([]);
    g.fillStyle=v?(v.g?cor:cor2):'#a89f91';g.font='600 '+(R<50?14:17)+'px Inter,sans-serif';
    const t=k[1].split(',')[0].replace(' (extra)','');const ws=t.split(' ');
    if(ws.length>2){g.fillText(ws.slice(0,Math.ceil(ws.length/2)).join(' '),x,y-6);g.fillText(ws.slice(Math.ceil(ws.length/2)).join(' '),x,y+16);}else g.fillText(t,x,y+4);
    g.font='15px Inter,sans-serif';if(!emCasa)g.fillText(v?dataPT(v.d):'—',x,y+R+28);});
  g.fillStyle='#665e52';g.font='22px Inter,sans-serif';g.fillText('Certificado de honra · decaminho.pt · '+(K.lema||'Aproveita cada ida.'),W/2,H-80);
  cv.style.display='block';$('guardar').hidden=false;$('estado').textContent='';
}
$('nome').value=C.nome||'';
$('nome').oninput=()=>{C.nome=$('nome').value.trim();guarda();};
$('fazer').onclick=()=>{
  if(podeCert()) return certificado('pe');
  if(totalCasa()>=kmTotal()) return certificado('casa');
  const n=nPrinc();$('estado').textContent='Ainda não: tens '+n+' de '+PRINC.length+' carimbos'+(C.c[partida]?'':', falta a partida')+(C.c[chegada]?'':', falta a chegada')+'.';
};
$('guardar').onclick=()=>{const a=document.createElement('a');a.download=K.id+'.png';a.href=$('cert').toDataURL('image/png');document.body.appendChild(a);a.click();a.remove();};
$('apagar').onclick=()=>{if(!confirm('Apagar deste aparelho os carimbos e os km do '+K.nome+'?'))return;C.c={};C.casa=[];guarda();desenhaCarimbos();desenhaCasa();$('cert').style.display='none';$('guardar').hidden=true;};
desenhaCarimbos();

// ---------- etapas, com voz ----------
$('etapas').innerHTML=K.etapas.map((e,i)=>`<div class="card etapa" id="etapa-${i+1}"><h3>${i+1}. ${esc(e.n)}</h3>
<div class="meta"><span><b id="km${i}">${e.km} km</b> (aprox.)</span><span>Dormir: <b>${esc(e.dorme)}</b></span><span>Voltar: <b>${esc(e.volta)}</b></span></div>
<p>${esc(e.h)}</p>${e.olha?`<p><b>Olha para:</b> ${esc(e.olha)}</p>`:''}
${e.loc&&e.loc.length?`<p class="note">Pelo caminho: ${e.loc.map(l=>`<a href="../locais/${l[0]}/">${esc(l[1])}</a>`).join(' · ')}</p>`:''}
<p><button class="sec ouvir" data-i="${i}">Ouvir a etapa</button></p></div>`).join('');
document.querySelectorAll('.ouvir').forEach(b=>b.onclick=()=>{
  const e=K.etapas[+b.dataset.i];
  if(!window.Voz||!window.Voz.falar){b.textContent='Este aparelho não tem voz';return;}
  if(b.dataset.a){window.Voz.parar&&window.Voz.parar();b.textContent='Ouvir a etapa';delete b.dataset.a;return;}
  b.dataset.a=1;b.textContent='Parar';
  window.Voz.falar('Etapa '+(+b.dataset.i+1)+'. '+e.n.replace('→','até')+'. '+e.h+(e.olha?' Olha para: '+e.olha:''),{aoAcabar:()=>{b.textContent='Ouvir a etapa';delete b.dataset.a;}});
});

// ---------- mapa ----------
let map=null, eu=null;
const linhas=[];
if(window.L){
  map=L.map('mapa',{scrollWheelZoom:false});
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© colaboradores do OpenStreetMap'}).addTo(map);
  K.etapas.forEach((e,i)=>linhas.push(L.polyline(e.p,{color:i%2?cor2:cor,weight:4,dashArray:'6 8',opacity:.8}).addTo(map).bindTooltip((i+1)+'. '+e.n)));
  map.fitBounds(L.featureGroup(linhas).getBounds(),{padding:[16,16]});
  TODOS.forEach(k=>L.circleMarker([k[2],k[3]],{radius:7,color:cor,fillColor:'#f4efe4',fillOpacity:1,weight:3}).addTo(map).bindTooltip('Carimbo: '+k[1]));
  K.etapas.forEach((e,i)=>{
    const u='https://routing.openstreetmap.de/routed-foot/route/v1/driving/'+e.p.map(q=>q[1]+','+q[0]).join(';')+'?overview=full&geometries=geojson';
    fetch(u).then(r=>r.ok?r.json():Promise.reject()).then(j=>{const rt=j.routes&&j.routes[0];if(!rt)return;
      linhas[i].setLatLngs(rt.geometry.coordinates.map(c=>[c[1],c[0]]));linhas[i].setStyle({dashArray:null});
      $('km'+i).textContent=Math.round(rt.distance/1000)+' km';desenhaCasa();}).catch(()=>{});
  });
}

// ---------- fazer em casa: km andados em qualquer sítio fazem avançar no caminho ----------
function pontoNoCaminho(km){
  // percorre as linhas (traçado real se já chegou, senão os pontos fixos), escalando cada etapa aos km anunciados
  let resto=km;
  for(let i=0;i<K.etapas.length;i++){
    const e=K.etapas[i];
    if(resto>e.km){resto-=e.km;continue;}
    const pts=(linhas[i]?linhas[i].getLatLngs().map(p=>[p.lat,p.lng]):e.p);
    const seg=[];let tot=0;for(let j=1;j<pts.length;j++){const d=dist(pts[j-1][0],pts[j-1][1],pts[j][0],pts[j][1]);seg.push(d);tot+=d;}
    let alvo=tot*(resto/e.km);
    for(let j=1;j<pts.length;j++){if(alvo<=seg[j-1]){const f=seg[j-1]?alvo/seg[j-1]:0;return {i,p:[pts[j-1][0]+(pts[j][0]-pts[j-1][0])*f,pts[j-1][1]+(pts[j][1]-pts[j-1][1])*f]};}alvo-=seg[j-1];}
    return {i,p:pts[pts.length-1]};
  }
  const u=K.etapas[K.etapas.length-1].p;return {i:K.etapas.length-1,p:u[u.length-1],fim:1};
}
function desenhaCasa(){
  const t=totalCasa(),T=kmTotal(),pc=Math.min(100,t/T*100);
  $('casa-barra').style.width=pc+'%';
  let feitas=0,acc=0;K.etapas.forEach(e=>{acc+=e.km;if(t>=acc)feitas++;});
  $('casa-txt').textContent=t?('Já andaste '+kmPT(t)+' de '+T+' km'+(t>=T?': chegaste! Podes ver o certificado (feito em casa).':' · '+feitas+' de '+K.etapas.length+' etapas. A próxima: '+K.etapas[Math.min(feitas,K.etapas.length-1)].n+'.')):'Ainda não somaste km.';
  $('casa-lista').innerHTML=C.casa.slice(-5).reverse().map(x=>`<li>${dataPT(x.d)}: ${kmPT(x.km)} km</li>`).join('');
  if(map&&t){const q=pontoNoCaminho(t);if(!eu)eu=L.circleMarker(q.p,{radius:9,color:'#fff',fillColor:cor,fillOpacity:1,weight:3}).addTo(map).bindTooltip('Onde vais, em casa');else eu.setLatLng(q.p);}
}
$('casa-somar').onclick=()=>{
  const v=parseFloat(String($('casa-km').value).replace(',','.'));
  if(!(v>0&&v<=60)){$('casa-txt').textContent='Escreve os km que andaste hoje (até 60).';return;}
  const antes=totalCasa();C.casa.push({d:hoje(),km:Math.round(v*10)/10});guarda();$('casa-km').value='';desenhaCasa();
  // ao passar o fim de uma etapa, oferece a história dessa etapa
  let acc=0;for(let i=0;i<K.etapas.length;i++){acc+=K.etapas[i].km;if(antes<acc&&totalCasa()>=acc){const el=$('etapa-'+(i+1));if(el){el.scrollIntoView({behavior:'smooth',block:'start'});el.classList.add('nova');}break;}}
};
desenhaCasa();
})();
