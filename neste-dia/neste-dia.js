// «Neste dia» (26 nov 2026): o que aconteceu neste dia, e onde (datas.js, ferramentas/datas_site.py).
// Duas fontes: os factos da História de Portugal (DATAS.f, ligados a concelhos) e os acontecimentos com dia certo nos
// monumentos (DATAS.e: as nossas histórias e a Wikidata), mais as datas em que foram classificados.
// Funciona em viagem («Perto de mim»: o que aconteceu perto de onde estás; a posição nunca sai do aparelho)
// e em casa (o dia de hoje, outro dia qualquer, a tua terra e o jogo «Antes ou depois?»).
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
if(typeof DATAS==='undefined'){ $('tit').textContent='Não foi possível carregar as datas.'; return; }
const MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const slug=s=>(String(s||'').normalize('NFKD').replace(/[^\x00-\x7f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,80))||'local';
const ML=DATAS.m||[], CL=DATAS.cl||[];
const mUrl=m=>m[5]?'../locais/'+slug(m[1])+'-'+slug(m[2])+'/':'../#ver='+m[3]+','+m[4];
const dist=(a,b,c,d)=>{ const r=Math.PI/180, x=(d-b)*r*Math.cos((a+c)/2*r), y=(c-a)*r; return Math.sqrt(x*x+y*y)*6371; };
// todos os acontecimentos numa só forma: {ano,dia,t,lat,lon,mon,concs,k}
const A=[];
DATAS.f.forEach(x=>{ const cs=x[3].map(j=>DATAS.c[j]).filter(Boolean), c0=cs.find(c=>c[2]!=null);
  A.push({ano:x[0],dia:x[1],t:x[2],ano2:x[5],concs:cs,lugs:x[4].map(j=>DATAS.l[j]).filter(Boolean),lat:c0?c0[2]:null,lon:c0?c0[3]:null,k:'f'}); });
const CLAS=[];
(DATAS.e||[]).forEach(x=>{ const m=x[4]>=0?ML[x[4]]:null, o={ano:x[1],dia:x[0],k:x[3],mon:m,concs:[],lugs:[],lat:m?m[3]:x[5],lon:m?m[4]:x[6]};
  if(x[3]==='c'){ o.t=(m?m[1]:'')+': '+CL[x[2]]; o.cl=CL[x[2]]; CLAS.push(o); } else { o.t=x[2]; A.push(o); } });
// 26 nov 2026: momentos da cronologia com dia certo (datas_cronologia.js, ferramentas/datas_cronologia.py); est 2 = só numa fonte, a confirmar
if(typeof DATAS_H!=='undefined') DATAS_H.h.forEach(x=>A.push({ano:x[0],dia:x[1],t:x[2],est:x[3]||0,concs:[],lugs:[],lat:null,lon:null,k:'h'}));
const anoTxt=f=>(f.ano<0?(-f.ano)+' a.C.':String(f.ano))+(f.ano2?'–'+f.ano2:'');
const porDia={}, clasDia={};
A.forEach(f=>{ if(f.dia)(porDia[f.dia]=porDia[f.dia]||[]).push(f); });
CLAS.forEach(f=>(clasDia[f.dia]=clasDia[f.dia]||[]).push(f));
Object.values(porDia).forEach(l=>l.sort((a,b)=>a.ano-b.ano));
Object.values(clasDia).forEach(l=>l.sort((a,b)=>a.ano-b.ano));
let pos=null; // {lat,lon}, só na memória desta página
const kmTxt=f=>pos&&f.lat!=null?Math.round(dist(pos.lat,pos.lon,f.lat,f.lon)):null;
const chips=f=>{ const a=[];
  if(f.mon) a.push(`<a href="${esc(mUrl(f.mon))}">🏛 ${esc(f.mon[1])}</a>`);
  else if(f.k!=='f'&&f.lat!=null) a.push(`<a href="../#ver=${f.lat},${f.lon}">📍 Ver no mapa</a>`);
  f.lugs.forEach(l=>{ if(l[2]) a.push(`<a href="../${esc(l[2])}">🏛 ${esc(l[1])}</a>`); });
  f.concs.forEach(c=>a.push(c[1]?`<a href="../terras/${esc(c[1])}/">📍 ${esc(c[0])}</a>`:`<a href="#terra=${encodeURIComponent(c[0])}">📍 ${esc(c[0])}</a>`));
  const km=kmTxt(f); if(km!=null) a.push(`<span class="nd-km">a ${km<1?'menos de 1':km} km de ti</span>`);
  return a.length?`<div class="nd-ch">${a.join('')}</div>`:''; };

const linha=(f,comDia)=>`<li><span class="nd-ano">${esc(anoTxt(f))}</span><div>${comDia&&f.dia?`<small class="note">${+f.dia.slice(3)} de ${MES[+f.dia.slice(0,2)-1]}</small><br>`:''}${esc(f.t)}${f.est===2?' <small class="note">(a confirmar)</small>':''}${chips(f)}</div></li>`;
const mmdd=d=>String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
let atual=new Date(2000,new Date().getMonth(),new Date().getDate()); // ano bissexto, para o 29 de fevereiro
let falados=[];
function mostrarDia(){
  const k=mmdd(atual), hoje=k===mmdd(new Date());
  $('tit').textContent=(hoje?'Hoje, ':'')+atual.getDate()+' de '+MES[atual.getMonth()];
  let l=porDia[k]||[], sub='';
  if(!l.length){ // dias perto
    for(let n=1;n<=7&&!l.length;n++) for(const s of [-1,1]){ const d=new Date(atual); d.setDate(d.getDate()+s*n); const x=porDia[mmdd(d)]; if(x){ l=l.concat(x); } }
    sub=l.length?'Neste dia não temos nada registado. Fica o que aconteceu nos dias mais perto:':'Ainda não temos datas para estes dias.';
  } else sub=l.length===1?'Um acontecimento neste dia.':l.length+' acontecimentos neste dia, do mais antigo ao mais recente.';
  $('sub').textContent=sub;
  $('lista').innerHTML=l.map(f=>linha(f,!porDia[k])).join('');
  // perto de ti, neste dia
  if(pos){ const p=l.filter(f=>f.lat!=null).map(f=>[f,dist(pos.lat,pos.lon,f.lat,f.lon)]).filter(x=>x[1]<=60).sort((a,b)=>a[1]-b[1]).slice(0,5);
    $('pertodia').innerHTML=p.length?`<b>Perto de ti, neste dia</b><ul class="nd-l">${p.map(x=>linha(x[0],!porDia[k])).join('')}</ul>`:'<p class="note">Neste dia, nada do que temos aconteceu a menos de 60 km de ti. Vê em baixo o que aconteceu perto, noutros dias.</p>';
    $('pertodia').hidden=false; } else $('pertodia').hidden=true;
  // classificados neste dia
  const c=clasDia[k]||[];
  $('clas').hidden=!c.length;
  if(c.length){ $('clast').textContent='Classificados neste dia ('+c.length+')';
    $('clasl').innerHTML=c.map(f=>`<li><span class="nd-ano">${f.ano}</span><div>${f.mon?`<a href="${esc(mUrl(f.mon))}">${esc(f.mon[1])}</a>`:''} · ${esc(f.cl)}${f.mon?` <small class="note">(${esc(f.mon[2])})</small>`:''}${kmTxt(f)!=null?` <small class="note">a ${kmTxt(f)} km</small>`:''}</div></li>`).join(''); }
  falados=l; $('ouvir').hidden=!(window.Voz&&Voz.disponivel&&l.length);
  $('esc').value='2000-'+k;
  try{ history.replaceState(null,'','#dia='+k); }catch(e){}
}
const mudar=n=>{ atual.setDate(atual.getDate()+n); if(atual.getFullYear()!==2000) atual.setFullYear(2000); mostrarDia(); };
$('ant').onclick=()=>mudar(-1); $('seg').onclick=()=>mudar(1);
$('hj').onclick=()=>{ atual=new Date(2000,new Date().getMonth(),new Date().getDate()); mostrarDia(); };
$('esc').onchange=()=>{ const v=$('esc').value; if(!v) return; const [,m,d]=v.split('-').map(Number); atual=new Date(2000,m-1,d); mostrarDia(); };
$('ouvir').onclick=()=>{ if(!window.Voz) return; if(Voz.aFalar&&Voz.aFalar()){ Voz.calar(); $('ouvir').textContent='▶ Ouvir este dia'; return; }
  const txt=$('tit').textContent+'. '+falados.map(f=>'Em '+(f.ano<0?(-f.ano)+' antes de Cristo':f.ano)+(f.mon?', '+f.mon[1].replace('…','')+'. ':'. ')+f.t).join(' ');
  $('ouvir').textContent='■ Parar'; Voz.falar(txt,{aoAcabar:()=>{ $('ouvir').textContent='▶ Ouvir este dia'; }}); };
// Perto de mim: o que aconteceu à tua volta (qualquer dia), e o que aconteceu perto neste dia
function mostrarPerto(){
  if(!pos) return;
  const l=A.filter(f=>f.lat!=null&&f.k!=='f').map(f=>[f,dist(pos.lat,pos.lon,f.lat,f.lon)]).filter(x=>x[1]<=15).sort((a,b)=>a[1]-b[1]).slice(0,12)
    .sort((a,b)=>(a[0].dia||'').localeCompare(b[0].dia||'')).map(x=>x[0]);
  const t=A.filter(f=>f.k==='f'&&f.lat!=null&&dist(pos.lat,pos.lon,f.lat,f.lon)<=12).sort((a,b)=>a.ano-b.ano);
  $('pertol').innerHTML=l.concat(t.slice(0,8)).map(f=>linha(f,true)).join('')||'<li><div class="note">Ainda não temos datas a menos de 15 km de ti. Experimenta «Na tua terra», mais abaixo.</div></li>';
  $('pertos').textContent=l.length||t.length?'Datas de monumentos e terras aqui à volta, pela ordem do calendário. Toca num para ir lá.':'';
  $('perto').hidden=false; mostrarDia();
}
function pedirPos(auto){
  if(!navigator.geolocation){ if(!auto) $('pmsg').textContent='Este aparelho não dá a localização. Escolhe a tua terra em baixo.'; return; }
  $('pbt').disabled=true; if(!auto) $('pmsg').textContent='A procurar onde estás…';
  navigator.geolocation.getCurrentPosition(g=>{ pos={lat:g.coords.latitude,lon:g.coords.longitude}; $('pbt').disabled=false; $('pbt').textContent='📍 Atualizar onde estou'; $('pmsg').textContent='A tua posição fica só neste aparelho.'; mostrarPerto(); },
    ()=>{ $('pbt').disabled=false; if(!auto) $('pmsg').textContent='Não foi possível saber onde estás. Escolhe a tua terra em baixo.'; },{maximumAge:300000,timeout:15000});
}
$('pbt').onclick=()=>pedirPos(false);
try{ navigator.permissions&&navigator.permissions.query({name:'geolocation'}).then(r=>{ if(r.state==='granted') pedirPos(true); }).catch(()=>{}); }catch(e){}
// Na tua terra: factos do concelho e acontecimentos nos seus monumentos
const porTerra={};
A.forEach(f=>{ const ns=new Set(f.concs.map(c=>c[0])); if(f.mon) ns.add(f.mon[2]); ns.forEach(n=>(porTerra[n]=porTerra[n]||[]).push(f)); });
const nomes=Object.keys(porTerra).sort((a,b)=>a.localeCompare(b,'pt'));
$('tsel').innerHTML='<option value="">Escolhe o concelho…</option>'+nomes.map(n=>`<option value="${esc(n)}">${esc(n)} (${porTerra[n].length})</option>`).join('');
function mostrarTerra(n){ if(!n||!porTerra[n]){ $('tlista').innerHTML=''; return; }
  const l=porTerra[n].slice().sort((a,b)=>a.ano-b.ano||(a.dia||'').localeCompare(b.dia||''));
  $('tlista').innerHTML=l.map(f=>linha(f,true)).join('');
  try{ localStorage.setItem('dc-nd-terra',n); }catch(e){} }
$('tsel').onchange=()=>mostrarTerra($('tsel').value);
const terraDe=v=>{ v=String(v||'').toLowerCase(); return nomes.find(n=>n.toLowerCase()===v||slug(n)===v)||null; };
// Antes ou depois? (factos do livro e acontecimentos dos monumentos)
const J=A.filter(f=>f.ano>0&&f.est!==2&&f.t.length<220&&!f.t.includes(String(f.ano))); // sem os que trazem o ano no texto
let ronda=0, certas=0;
const sorte=n=>Math.floor(Math.random()*n);
function jogada(){
  let a,b,t=0; do{ a=J[sorte(J.length)]; b=J[sorte(J.length)]; t++; }while(t<200&&(a===b||Math.abs(a.ano-b.ano)<8));
  const ops=[a,b]; $('jmsg').textContent=''; $('jout').hidden=true;
  $('jinfo').textContent='Ronda '+(ronda+1)+' de 10'+(ronda?' · '+certas+' certas':'');
  const tx=f=>esc(f.t)+(f.mon&&!f.t.includes(f.mon[1].replace('…',''))?` <small class="note">(${esc(f.mon[1])})</small>`:'');
  $('jops').innerHTML=ops.map((f,k)=>`<button type="button" class="op" data-k="${k}">${tx(f)}</button>`).join('');
  $('jops').querySelectorAll('.op').forEach(bt=>bt.onclick=()=>{
    const k=+bt.dataset.k, primeiro=ops[0].ano<=ops[1].ano?0:1, ok=k===primeiro; ronda++; if(ok) certas++;
    $('jops').querySelectorAll('.op').forEach((x,i)=>{ x.disabled=true; x.innerHTML=`<b>${esc(anoTxt(ops[i]))}</b> · ${tx(ops[i])}`; if(i===primeiro) x.classList.add('ok'); });
    const dif=Math.abs(ops[0].ano-ops[1].ano);
    $('jmsg').textContent=(ok?'Certo! ':'Quase. ')+'Separam-nos '+dif+' anos.';
    if(ronda>=10){ $('jmsg').textContent+=' Fim da ronda: '+certas+' em 10. '+(certas>=8?'Grande memória!':certas>=5?'Bom caminho!':'Cada ronda é uma lição de história.'); $('jout').textContent='Jogar outra vez ›'; ronda=0; certas=0; }
    else $('jout').textContent='Outra ›';
    $('jout').hidden=false; });
}
$('jout').onclick=jogada;
// arranque: #dia=MM-DD ou #terra=slug|nome
const h=decodeURIComponent(location.hash.slice(1));
let m=h.match(/^dia=(\d\d)-(\d\d)$/); if(m) atual=new Date(2000,+m[1]-1,+m[2]);
mostrarDia(); jogada();
m=h.match(/^terra=(.+)$/);
let tn=m?terraDe(m[1]):null;
if(!tn){ try{ let s=localStorage.getItem('dc-nd-terra'); if(s!==null&&/^\d+$/.test(s)&&DATAS.c[+s]) s=DATAS.c[+s][0]; if(s&&porTerra[s]) tn=s; }catch(e){} }
if(tn){ $('tsel').value=tn; mostrarTerra(tn); if(m) setTimeout(()=>$('terra').scrollIntoView(),50); }
window.addEventListener('hashchange',()=>{ const x=decodeURIComponent(location.hash.slice(1)).match(/^terra=(.+)$/); if(x){ const n=terraDe(x[1]); if(n){ $('tsel').value=n; mostrarTerra(n); $('terra').scrollIntoView(); } } });
})();
