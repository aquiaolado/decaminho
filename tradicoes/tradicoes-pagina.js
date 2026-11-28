// Tradições do ano (28 nov 2026): calendário das tradições cíclicas, terras onde foram registadas e festas que ainda se fazem.
// Dados em ../tradicoes.js (ferramentas/tradicoes_site.py). Datas móveis contadas a partir da Páscoa de cada ano.
(function(){
if(typeof TRAD==='undefined') return;
const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const slug=s=>norm(s).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const T=TRAD.t, F=TRAD.f, C=TRAD.c, E=TRAD.e, A=TRAD.a;
const hoje=new Date(); hoje.setHours(0,0,0,0);
function pascoa(y){ const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),
  h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mes=Math.floor((h+l-7*m+114)/31),dia=((h+l-7*m+114)%31)+1;
  return new Date(y,mes-1,dia); }
const mais=(d,n)=>{ const x=new Date(d); x.setDate(x.getDate()+n); return x; };
function intervalo(q,y){
  if(q.tipo==='pascoa'){ const p=pascoa(y); return [mais(p,q.de),mais(p,q.ate)]; }
  if(q.tipo==='fixa'){ const i=new Date(y,q.de[0]-1,q.de[1]); let f=new Date(y,q.ate[0]-1,q.ate[1]); if(f<i) f=new Date(y+1,q.ate[0]-1,q.ate[1]); return [i,f]; }
  if(q.tipo==='meses'){ const m=q.meses; return [new Date(y,m[0]-1,1),new Date(y,m[m.length-1],0)]; }
  return null; }
function proxima(q){ for(const y of [hoje.getFullYear()-1,hoje.getFullYear(),hoje.getFullYear()+1]){ const r=intervalo(q,y); if(!r) return null; if(r[1]>=hoje) return r; } return null; }
function fdata(r){ if(!r) return 'Todo o ano'; const [i,f]=r, ano=f.getFullYear()!==hoje.getFullYear()?' de '+f.getFullYear():'';
  if(+i===+f) return `${i.getDate()} de ${MESES[i.getMonth()]}${ano}`;
  if(i.getDate()===1&&new Date(f.getFullYear(),f.getMonth()+1,0).getDate()===f.getDate()&&i.getMonth()!==f.getMonth()) return `de ${MESES[i.getMonth()]} a ${MESES[f.getMonth()]}${ano}`;
  if(i.getMonth()===f.getMonth()) return `${i.getDate()} a ${f.getDate()} de ${MESES[i.getMonth()]}${ano}`;
  return `${i.getDate()} de ${MESES[i.getMonth()]} a ${f.getDate()} de ${MESES[f.getMonth()]}${ano}`; }
const porT=T.map(()=>[]); F.forEach((f,i)=>porT[f[0]].push(i));
const ver=(la,lo)=>`../#ver=${la},${lo}`;
function chips(f){ return '<div class="tr-ch">'+f[4].map(x=>{ const c=C[x[1]]; const nm=x[0]===c[0]?x[0]:`${x[0]} (${c[0]})`;
  return `<a href="${ver(x[2],x[3])}">📍 ${esc(nm)}</a>`; }).join('')+'</div>'; }
function facto(fi,comT){ const f=F[fi], t=T[f[0]];
  return `<li>${comT?`<b>${t[2]} ${esc(t[1])}</b> · `:''}${esc(f[3])}${chips(f)}<span class="tr-pg">Cap. ${f[1]}, p. ${esc(f[2])}</span></li>`; }
function evento(ei){ const e=E[ei]; const nm=esc(e[0]), q=e[1]?` · ${esc(e[1])}`:'';
  return `<li>${e[3]!=null?`<a href="${ver(e[3],e[4])}">${nm}</a>`:nm}<small>${q} · ${esc(C[e[5]][0])}</small></li>`; }
function ainda(ti,ci){ const a=A[ti]||{}; let ids=ci==null?[].concat(...Object.values(a)):(a[ci]||[]);
  ids=[...new Set(ids)].sort((p,q)=>E[p][6].length?-1:E[q][6].length?1:0);
  return ids; }
// agora e a seguir
const prox=T.map((t,i)=>({i,r:proxima(t[3])})).filter(o=>o.r&&T[o.i][3].tipo!=='meses').sort((p,q)=>p.r[0]-q.r[0]);
const ja=prox.filter(o=>o.r[0]<=hoje), seg=prox.filter(o=>o.r[0]>hoje).slice(0,ja.length?2:3);
const dias=d=>Math.round((d-hoje)/864e5);
$('agora').innerHTML='<div class="tr-agora">'+(ja.length?`<b>Agora é tempo de ${ja.map(o=>`<a href="#t-${T[o.i][0]}">${esc(T[o.i][1])}</a>`).join(' e ')}</b><br>`:'')+
  'A seguir: '+seg.map(o=>`${T[o.i][2]} <a href="#t-${T[o.i][0]}">${esc(T[o.i][1])}</a> (${fdata(o.r)}, daqui a ${dias(o.r[0])} dias)`).join(' · ')+'.</div>';
// o ano todo
let out='';
for(let k=0;k<12;k++){ const d=new Date(hoje.getFullYear(),hoje.getMonth()+k,1), m=d.getMonth(), a=d.getFullYear();
  const est=T.map((t,i)=>({i,r:proxima(t[3])})).filter(o=>o.r&&(k===0?(o.r[0]<=new Date(a,m+1,0)):(o.r[0].getMonth()===m&&o.r[0].getFullYear()===a)));
  if(!est.length) continue;
  est.sort((p,q)=>p.r[0]-q.r[0]);
  out+=`<div class="tr-mes">${MESES[m]}${a!==hoje.getFullYear()?' de '+a:''}</div>`+est.map(o=>{ const t=T[o.i];
    return `<a class="tr-t" href="#t-${t[0]}"><span class="i">${t[2]}</span><span><span class="tr-dt">${fdata(o.r)}</span><b>${esc(t[1])}</b><small>${porT[o.i].length} registos em ${new Set(porT[o.i].flatMap(fi=>F[fi][4].map(x=>x[0]+'|'+x[1]))).size} terras</small></span></a>`; }).join(''); }
const sempre=T.map((t,i)=>i).filter(i=>T[i][3].tipo==='todo_ano');
if(sempre.length) out+='<div class="tr-mes">Todo o ano</div>'+sempre.map(i=>`<a class="tr-t" href="#t-${T[i][0]}"><span class="i">${T[i][2]}</span><span><b>${esc(T[i][1])}</b><small>${esc(T[i][4])}</small></span></a>`).join('');
$('anol').innerHTML=out;
// as tradições
$('todasl').innerHTML=T.map((t,i)=>{ const fs=porT[i], ev=ainda(i);
  return `<details class="tr-d" id="t-${t[0]}"><summary>${t[2]} ${esc(t[1])} <small>· ${esc(t[4])}</small></summary><p>${esc(t[5])}</p>`+
    `<p class="note">${t[3].tipo==='todo_ano'?'':'Próxima vez: <b>'+fdata(proxima(t[3]))+'</b>. '}${fs.length} registos no livro.</p>`+
    (ev.length?`<div class="tr-ainda"><b>Onde ainda se faz</b> <small>(festas de hoje nos mesmos concelhos)</small><ul class="tr-l">${ev.slice(0,40).map(evento).join('')}</ul></div>`:'')+
    `<ul class="tr-l">${fs.map(fi=>facto(fi,false)).join('')}</ul></details>`; }).join('');
// na tua terra
const cs=[...new Set(F.flatMap(f=>f[4].map(x=>x[1])))].sort((p,q)=>C[p][0].localeCompare(C[q][0],'pt'));
$('tsel').innerHTML='<option value="">Escolhe um concelho…</option>'+cs.map(ci=>`<option value="${ci}">${esc(C[ci][0])}</option>`).join('');
function terra(ci){ if(ci===''||ci==null){ $('tlista').innerHTML=''; return; } ci=+ci; const c=C[ci];
  const fs=F.map((f,i)=>i).filter(i=>F[i][4].some(x=>x[1]===ci)).sort((p,q)=>F[p][0]-F[q][0]);
  const ev=[...new Set(Object.keys(A).flatMap(ti=>A[ti][ci]||[]))];
  $('tlista').innerHTML=`<p class="note">${fs.length} costumes registados${c[1]?` · <a href="../terras/${c[1]}/">A página de ${esc(c[0])}</a>`:''}</p>`+
    (ev.length?`<div class="tr-ainda"><b>Ainda se faz por cá</b><ul class="tr-l">${ev.map(evento).join('')}</ul></div>`:'')+
    `<ul class="tr-l">${fs.map(fi=>facto(fi,true)).join('')}</ul>`; }
$('tsel').onchange=e=>{ terra(e.target.value); const c=C[e.target.value]; if(c) history.replaceState(null,'','#terra='+slug(c[0])); };
// perto de mim
function km(a,b,c,d){ const r=Math.PI/180, x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2; return 12742*Math.asin(Math.sqrt(x)); }
$('pbt').onclick=()=>{ if(!navigator.geolocation){ $('pmsg').textContent='Este aparelho não dá a posição.'; return; }
  $('pmsg').textContent='A procurar…';
  navigator.geolocation.getCurrentPosition(p=>{ const la=p.coords.latitude, lo=p.coords.longitude;
    const l=F.map((f,i)=>({i,d:Math.min(...f[4].map(x=>km(la,lo,x[2],x[3])))})).filter(o=>o.d<=40).sort((p,q)=>p.d-q.d).slice(0,30);
    $('pmsg').textContent=l.length?`${l.length} costumes a menos de 40 km.`:'Não há costumes registados a menos de 40 km. Experimenta «Na tua terra».';
    $('pertol').innerHTML=l.map(o=>facto(o.i,true).replace('</li>',` <span class="tr-pg">· a ${Math.round(o.d)} km</span></li>`)).join('');
  },()=>{ $('pmsg').textContent='Não foi possível saber a posição.'; },{maximumAge:6e5,timeout:15000}); };
// endereços: #terra=<concelho> e #t-<tradição>
function rota(){ const h=decodeURIComponent(location.hash.slice(1));
  if(h.startsWith('terra=')){ const ci=cs.find(i=>slug(C[i][0])===h.slice(6)); if(ci!=null){ $('tsel').value=ci; terra(ci); $('terra').scrollIntoView(); } }
  else if(h.startsWith('t-')){ const d=$(h); if(d){ d.open=true; d.scrollIntoView(); } } }
window.addEventListener('hashchange',rota); rota();
})();
