// O teu ano no De Caminho (17 nov 2026, ideia 2.6 do relatório «ideias de outros mundos»), à maneira dos resumos anuais:
// os sítios onde paraste (dc_known + dc_hist, com a data), os concelhos por onde passaste (dc_rasto, com GPS) e onde paraste,
// o sítio mais antigo (anos.js), o tipo de sítio de que mais gostas, o mês com mais paragens, os selos do passaporte (dc_selos),
// os estilos que aprendeste a ver (dc_estilos), as listas de paragens completas (dc_paragens), os carimbos das coleções
// (dc_colecoes) e os dias de jogos (dc_dia). Tudo calculado neste aparelho; a imagem para partilhar faz-se aqui (postal.js).
// Em dezembro é «o teu ano»; antes disso, «o teu ano até agora». Quem ainda não tem nada vê um exemplo e o que pode fazer.
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const thumb=(img,w)=>'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(img.replace(/ /g,'_'))+'?width='+w;
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const ROM=['','I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI'];
const quando=v=>{ if(v==null) return ''; const a=Array.isArray(v)?v[0]:v, k=Array.isArray(v)?v[1]:'';
  const sec=a<=0?(a>-2100?'século '+ROM[Math.min(Math.floor(-a/100)+1,21)]+' a.C.':'há uns '+Math.round((2026-a)/1000)+' mil anos'):'século '+ROM[Math.min(Math.floor((a-1)/100)+1,21)];
  return k==='e'?(a>-2100?'por volta do '+sec:sec):k==='s'||a<=0?sec:'de '+a; };
const anoDe=v=>v==null?9999:Array.isArray(v)?v[0]:v;

// ---------- dados do aparelho ----------
const IDX=new Map(); for(const r of RAW.d) IDX.set(r[0]+'|'+r[1],r);
const PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{}, PN=(typeof PORQUE!=='undefined'&&PORQUE.n)||{}, AN=(typeof ANOS!=='undefined'&&ANOS.a)||{};
const KNOWN=ler('dc_known',[]), HIST=ler('dc_hist',{}), SELOS=ler('dc_selos',{}), EST=ler('dc_estilos',{}), PAR=ler('dc_paragens',{}),
  RASTO=ler('dc_rasto',{}), COL=ler('dc_colecoes',{}), DIA=ler('dc_dia',{}), RIT=ler('dc_ritmo',{km:0}), RAIZ=ler('dc_raizes',[]);
const anoDeData=d=>String(d).slice(0,4);
const anoTs=t=>String(new Date(t).getFullYear());
// anos com alguma coisa
const ANOSC=new Set([String(new Date().getFullYear())]);
Object.values(HIST).forEach(t=>ANOSC.add(anoTs(t))); Object.values(RASTO).forEach(d=>ANOSC.add(anoDeData(d)));
const anosL=[...ANOSC].filter(a=>/^20\d\d$/.test(a)).sort();

// concelho de um ponto (limites simplificados, concelhos.js)
function decPoly(s){ const out=[]; let i=0,la=0,lo=0; while(i<s.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=s.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } out.push([la/1e4,lo/1e4]); } return out; }
function dentro(la,lo,an){ let c=false; for(const x of an) for(let i=0,j=x.length-1;i<x.length;j=i++){ const [a,b]=x[i],[cc,d]=x[j]; if((a>la)!==(cc>la)&&lo<(d-b)*(la-a)/(cc-a)+b) c=!c; } return c; }
let CP=null; function concDe(la,lo){ if(typeof CONCELHOS==='undefined') return null;
  if(!CP) CP=CONCELHOS.c.map(r=>{ const an=r[5].map(decPoly); let a=90,b=180,c=-90,d=-180; for(const x of an) for(const [p,q] of x){ if(p<a)a=p; if(q<b)b=q; if(p>c)c=p; if(q>d)d=q; } return {n:r[0],an,bb:[a,b,c,d]}; });
  for(const c of CP){ const [a,b,cc,d]=c.bb; if(la<a||la>cc||lo<b||lo>d) continue; if(dentro(la,lo,c.an)) return c.n; } return null; }
const FAM=[['castelos e muralhas',/castelo|muralha|fortaleza|forte\b|torre|baluarte/],['igrejas e capelas',/igreja|capela|ermida|s[eé]\b|santu[aá]rio|bas[ií]lica|matriz/],['conventos e mosteiros',/convento|mosteiro/],
  ['pelourinhos',/pelourinho/],['antas e sítios arqueológicos',/anta|dolmen|menir|castro|ru[ií]nas|romana|necr[oó]pole|arqueol/],['pontes e aquedutos',/ponte|aqueduto/],['fontes e chafarizes',/fonte|chafariz/],
  ['palácios, solares e casas',/pal[aá]cio|solar|casa|pa[cç]o/],['cruzeiros',/cruzeiro|cruz\b/]];
const familia=r=>{ const t=norm(r[0]+' '+r[3]); for(const [n,rx] of FAM) if(rx.test(t)) return n; return 'outros sítios'; };

function resumo(ano){
  const sitios=[]; for(const k of KNOWN){ const t=HIST[k]; if(!t||anoTs(t)!==ano) continue; const r=IDX.get(k); if(r) sitios.push({r,t}); }
  sitios.sort((a,b)=>a.t-b.t);
  const concP=new Set(sitios.map(x=>x.r[4]).filter(Boolean));
  const conc=new Set(concP); let quad=0;
  for(const [k,d] of Object.entries(RASTO)){ if(anoDeData(d)!==ano) continue; quad++; const [a,b]=k.split(',').map(x=>+x/100); const c=concDe(a,b); if(c) conc.add(c); }
  let carimbos=0; for(const c of Object.values(COL)) for(const v of Object.values(c||{})) if(v&&anoDeData(v.d||v)===ano) carimbos++;
  const selos=Object.values(SELOS).filter(d=>anoDeData(d)===ano).length;
  const estilos=Object.entries(EST).filter(([,d])=>anoDeData(d)===ano).map(([k])=>k);
  const listas=Object.entries(PAR).filter(([,d])=>anoDeData(d)===ano).map(([k])=>k);
  const dias=Object.keys(DIA).filter(d=>d.slice(0,4)===ano&&Object.keys(DIA[d]||{}).length).length;
  const fams={}; sitios.forEach(x=>{ const f=familia(x.r); fams[f]=(fams[f]||0)+1; });
  const fav=Object.entries(fams).filter(([f])=>f!=='outros sítios').sort((a,b)=>b[1]-a[1])[0];
  const meses=Array(12).fill(0); sitios.forEach(x=>meses[new Date(x.t).getMonth()]++);
  const mm=Math.max(...meses), mes=mm?meses.indexOf(mm):-1;
  const comAno=sitios.filter(x=>AN[x.r[8]]!=null).sort((a,b)=>anoDe(AN[a.r[8]])-anoDe(AN[b.r[8]]));
  const antigo=comAno[0]||null;
  const foto=sitios.filter(x=>x.r[6]&&PQ[x.r[8]]).pop()||sitios.filter(x=>x.r[6]).pop()||null;
  return {ano,sitios,conc,concP,quad,carimbos,selos,estilos,listas,dias,fav,mes,mm,antigo,foto,primeiro:sitios[0]||null,ultimo:sitios[sitios.length-1]||null};
}
const nomeR=r=>PN[r[8]]||r[0];
const EXEMPLO={exemplo:true,ano:'exemplo',sitios:Array(37),conc:new Set(Array(14).fill(0).map((_,i)=>i)),concP:new Set([1,2,3,4,5,6,7,8,9]),quad:120,carimbos:6,selos:3,estilos:['gotico','manuelino'],listas:[],dias:21,
  fav:['castelos e muralhas',9],mes:7,mm:11,antigo:{r:['Anta de Fonte Coberta',41.3,-7.5,'anta','Alijó','','','','Q0'],t:0,txt:'há uns 5 mil anos'},foto:null,primeiro:null,ultimo:null};

let atual=null;
function cartoes(R){ atual=R; const ex=R.exemplo, out=[], ano=R.ano, ateAgora=!ex&&ano===String(new Date().getFullYear())&&new Date().getMonth()<11;
  $('atit').textContent=ex?'Um exemplo de «O teu ano»':(ateAgora?'O teu '+ano+' até agora':'O teu '+ano+' no De Caminho');
  const n=ex?37:R.sitios.length;
  if(!n&&!ex) out.push(`<div class="acart hero"><div class="lbl">Ainda não marcaste nenhum sítio como visto em ${esc(ano)}. Quando parares, carrega em «Marcar como visto» na ficha do sítio: o teu ano vai-se enchendo.</div></div>`); else out.push(`<div class="acart hero"><div class="big">${n}</div><div class="lbl">${n===1?'sítio onde paraste':'sítios onde paraste'}${ex?' (exemplo)':' em '+esc(ano)}</div>${R.primeiro?`<p>O primeiro foi <b>${esc(nomeR(R.primeiro.r))}</b>, a ${new Date(R.primeiro.t).toLocaleDateString('pt-PT',{day:'numeric',month:'long'})}${R.ultimo&&R.ultimo!==R.primeiro?`; o último, <b>${esc(nomeR(R.ultimo.r))}</b>`:''}.</p>`:''}</div>`);
  if(R.conc.size) out.push(`<div class="acart"><div class="big">${R.conc.size}</div><div class="lbl">${R.conc.size===1?'concelho':'concelhos'} por onde passaste${R.concP.size&&R.concP.size!==R.conc.size?` (paraste em ${R.concP.size})`:''}</div>${ex?'':`<div class="chips">${[...R.concP].slice(0,18).map(c=>`<span>${esc(c)}</span>`).join('')}</div>`}<p class="note"><a href="../descobrir/">Ver no mapa por descobrir</a></p></div>`);
  if(R.antigo){ const v=ex?null:AN[R.antigo.r[8]], q=ex?R.antigo.txt:quando(v);
    out.push(`<div class="acart"><div class="lbl">O sítio mais antigo onde paraste</div><div class="big" style="font-size:30px">${esc(nomeR(R.antigo.r))}</div><p>${esc(q.charAt(0).toUpperCase()+q.slice(1))}, em ${esc(R.antigo.r[4])}.${!ex&&PQ[R.antigo.r[8]]?' '+esc(PQ[R.antigo.r[8]]):''}</p>${!ex&&R.antigo.r[6]?`<img src="${thumb(R.antigo.r[6],700)}" alt="" loading="lazy">`:''}</div>`); }
  if(R.fav) out.push(`<div class="acart"><div class="lbl">Do que mais gostas</div><div class="big" style="font-size:32px">${esc(R.fav[0].charAt(0).toUpperCase()+R.fav[0].slice(1))}</div><p>${R.fav[1]} este ano.</p></div>`);
  if(R.mes>=0&&R.mm>1) out.push(`<div class="acart"><div class="lbl">O teu mês</div><div class="big" style="font-size:34px">${MESES[R.mes]}</div><p>${R.mm} paragens.</p></div>`);
  const extra=[]; if(R.selos) extra.push(`${R.selos} ${R.selos===1?'selo':'selos'} no passaporte`); if(R.carimbos) extra.push(`${R.carimbos} ${R.carimbos===1?'carimbo':'carimbos'} das coleções`);
  if(R.estilos.length) extra.push(`aprendeste a ver ${R.estilos.length} ${R.estilos.length===1?'estilo':'estilos'}`); if(R.listas.length) extra.push(`completaste ${R.listas.length} ${R.listas.length===1?'lista':'listas'} de paragens`);
  if(R.dias) extra.push(`jogaste ${R.dias} ${R.dias===1?'dia':'dias'} aos jogos do dia`);
  if(extra.length) out.push(`<div class="acart"><div class="lbl">E ainda</div><p style="font:500 20px/1.45 Fraunces,serif">${esc(extra.join(' · '))}.</p></div>`);
  if(!ex&&RIT.km>=1) out.push(`<div class="acart"><div class="big">${Math.round(RIT.km)} km</div><div class="lbl">a pé, medidos pelo GPS nos passeios (desde o início)</div></div>`);
  if(!ex&&RAIZ.length) out.push(`<div class="acart"><div class="lbl">As terras da tua família</div><p><a href="../raizes/">${RAIZ.length} ${RAIZ.length===1?'terra guardada':'terras guardadas'} na Viagem às raízes</a></p></div>`);
  if(ex) out.push(`<div class="acart"><p><b>Isto é só um exemplo.</b> O teu ano enche-se sozinho: marca «Visto» nos sítios onde paras, liga o GPS na estrada, joga aos <a href="../dia/">jogos do dia</a> e aprende a ver os <a href="../estilos/">estilos</a>.</p></div>`);
  $('acartoes').innerHTML=out.join(''); $('aacoes').hidden=false; $('aimg').innerHTML=''; $('aest').textContent=''; }

function mostrar(ano){ const R=resumo(ano); const vazio=!R.sitios.length&&!R.conc.size&&!R.selos&&!R.estilos.length&&!R.dias&&!R.carimbos;
  $('aanos').innerHTML=(anosL.length>1?'<span class="yrs">'+anosL.map(a=>`<button type="button" data-a="${a}" class="${a===ano?'on':''}">${a}</button>`).join('')+'</span>':'');
  $('aanos').querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>mostrar(b.dataset.a));
  if(vazio){ $('alead').textContent='Ainda não tens nada guardado este ano neste aparelho. Mostramos um exemplo: o teu enche-se sozinho à medida que paras, passas e jogas.'; cartoes(EXEMPLO); }
  else cartoes(R); }
mostrar(String(new Date().getFullYear()));

// ---------- a imagem para partilhar (1080×1350), feita no aparelho ----------
$('apart').onclick=async()=>{ if(!window.POSTAL) return; const R=atual; $('aest').textContent='A fazer a imagem…';
  try{ await document.fonts.load('600 60px Fraunces'); }catch(e){}
  const W=1080,H=1350,c=document.createElement('canvas'); c.width=W; c.height=H; const x=c.getContext('2d');
  const g=x.createLinearGradient(0,0,W,H); g.addColorStop(0,'#7a2e1f'); g.addColorStop(1,'#b4532a'); x.fillStyle=g; x.fillRect(0,0,W,H);
  x.fillStyle='#fff8ea'; x.font='600 40px Inter,sans-serif'; x.fillText(R.exemplo?'Exemplo':'O meu '+R.ano,70,120);
  x.font='600 76px Fraunces,serif'; x.fillText('no De Caminho',70,205);
  const st=[[R.exemplo?37:R.sitios.length,'sítios onde parei'],[R.conc.size,'concelhos por onde passei']];
  if(R.selos+R.carimbos) st.push([R.selos+R.carimbos,'selos e carimbos']); if(R.estilos.length) st.push([R.estilos.length,'estilos que aprendi a ver']); else if(R.dias) st.push([R.dias,'dias de jogos']);
  let y=330; st.slice(0,4).forEach(([n,l],i)=>{ const cx=70+(i%2)*480, cy=y+Math.floor(i/2)*200; x.fillStyle='#fff8ea'; x.font='600 110px Fraunces,serif'; x.fillText(String(n),cx,cy+90); x.font='400 32px Inter,sans-serif'; x.fillText(l,cx,cy+140); });
  y=330+Math.ceil(Math.min(st.length,4)/2)*200+40;
  if(R.antigo){ x.fillStyle='rgba(255,248,234,.14)'; x.fillRect(50,y,W-100,250); x.fillStyle='#fff8ea'; x.font='500 30px Inter,sans-serif'; x.fillText('O sítio mais antigo onde parei',80,y+60);
    x.font='600 50px Fraunces,serif'; window.POSTAL.linhas(x,nomeR(R.antigo.r),W-160,2).forEach((l,i)=>x.fillText(l,80,y+125+i*58));
    const q=R.exemplo?R.antigo.txt:quando(AN[R.antigo.r[8]]); x.font='400 30px Inter,sans-serif'; x.fillText((q.charAt(0).toUpperCase()+q.slice(1))+' · '+R.antigo.r[4],80,y+230); }
  else if(R.fav){ x.fillStyle='#fff8ea'; x.font='500 34px Inter,sans-serif'; x.fillText('Do que mais gosto: '+R.fav[0],80,y+60); }
  window.POSTAL.simbolo(x,110,H-110,46); x.fillStyle='#fff8ea'; x.font='600 40px Inter,sans-serif'; x.fillText('De Caminho',175,H-112); x.font='400 26px Inter,sans-serif'; x.fillText('Aproveita cada ida. · decaminho.pt',175,H-72);
  const q=await window.POSTAL.qr('https://decaminho.pt/ano/',170); if(q){ x.fillStyle='#fff8ea'; x.fillRect(W-230,H-235,194,194); x.drawImage(q,W-218,H-223,170,170); }
  let url=''; try{ url=c.toDataURL('image/jpeg',.88); }catch(e){}
  $('aimg').innerHTML=url?`<img src="${url}" alt="O meu ano no De Caminho"><button type="button" class="btn" id="aenv">Enviar ou guardar</button>`:'';
  $('aest').textContent=url?'Pronta. Só sai do aparelho se a enviares.':'Não foi possível fazer a imagem.';
  if(url) $('aenv').onclick=()=>window.POSTAL.partilhar(c,'o-meu-ano-de-caminho','O meu '+(R.exemplo?'':R.ano+' ')+'no De Caminho · https://decaminho.pt/ano/'); };
})();
