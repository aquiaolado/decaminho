// «A tua rua» (26 nov 2026): procurar uma rua de Portugal (tolera erros) ou «onde estou», e ler o cartão com todas as formas de ler.
// Os dados vêm de dados/ruas/<código do concelho>.json (ferramentas/ruas_pais_site.py), carregados só quando é preciso.
// A posição (botão «Onde estou») fica no aparelho: serve só para escolher o concelho e a rua mais perto.
// Link partilhável: rua/#<concelho>-<n>. Guardar: localStorage dc_ruas (aparece no Caderno, em «Guardados»).
(function(){
'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const n=x=>Number(x).toLocaleString('pt-PT');
const C=(typeof CONCELHOS!=='undefined'&&CONCELHOS.c)||[];
const IDX=(typeof RUAS_IDX!=='undefined'&&RUAS_IDX)||{};
const PAIS=(typeof RUAS_PAIS!=='undefined'&&RUAS_PAIS)||{};
const CBY={}; C.forEach((c,i)=>{ CBY[c[1]]=i; });
const CACHE={};
let conc=null, dados=null;

// ---------- procura tolerante ----------
const ABREV={dr:'doutor',dra:'doutora',eng:'engenheiro',engo:'engenheiro',av:'avenida',r:'rua',tv:'travessa',trav:'travessa',sto:'santo',sta:'santa',s:'sao',
  d:'dom',n:'nossa',sra:'senhora',prof:'professor',gen:'general',cap:'capitao',cor:'coronel',pe:'padre',pc:'praca',lg:'largo',cc:'calcada',estr:'estrada',
  '1o':'1','1º':'1',infte:'infante',cde:'conde',mq:'marques',bairro:'bairro'};
const VAZIAS=new Set(['de','da','do','das','dos','e','a','o','em','ao']);
const TIPOW=new Set(['rua','travessa','avenida','largo','praca','praceta','beco','calcada','caminho','estrada','viela','vereda','azinhaga','canada','alameda','rotunda','escadas','escadinhas','quelha','ladeira','rampa','patio','bairro','urbanizacao','impasse']);
function toks(s){ return norm(s).replace(/º|ª/g,'').split(/[^a-z0-9]+/).filter(Boolean).map(t=>ABREV[t]||t).filter(t=>!VAZIAS.has(t)); }
function lev(a,b,max){ if(Math.abs(a.length-b.length)>max) return max+1; let p=[]; for(let j=0;j<=b.length;j++) p[j]=j;
  for(let i=1;i<=a.length;i++){ let c=[i], m=i; for(let j=1;j<=b.length;j++){ c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1)); if(c[j]<m) m=c[j]; } if(m>max) return max+1; p=c; } return p[b.length]; }
function tokScore(q,ts){ let best=0; for(const t of ts){ let s=0;
    if(t===q) s=3; else if(q.length>=2&&t.startsWith(q)) s=2.4; else if(q.length>=4){ const mx=q.length>=7?2:1, d=lev(q,t,mx); if(d<=1) s=2; else if(d<=mx) s=1.4; else if(t.length>q.length&&lev(q,t.slice(0,q.length),1)<=1) s=1.5; }
    if(s>best) best=s; if(best===3) break; } return best; }
function procura(q,lista,campo,max){
  const qt=toks(q); if(!qt.length) return [];
  const qtip=qt.filter(t=>TIPOW.has(t)), qn=qt.filter(t=>!TIPOW.has(t)); const usar=qn.length?qn:qt;
  const res=[];
  for(const it of lista){ const ts=it._t||(it._t=toks(campo(it))); let sc=0, falhas=0;
    for(const t of usar){ const s=tokScore(t,ts); if(!s) falhas++; sc+=s; }
    if(falhas>(usar.length>=3?1:0)) continue;
    if(qtip.length&&qtip.some(t=>ts[0]===t)) sc+=0.8;
    sc-=0.05*Math.max(0,ts.length-usar.length);
    res.push([sc,it]); }
  res.sort((a,b)=>b[0]-a[0]); return res.slice(0,max||12).map(x=>x[1]); }

// ---------- concelhos ----------
function decPoly(t){ const o=[]; let i=0,la=0,lo=0; while(i<t.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=t.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } o.push([la/1e4,lo/1e4]); } return o; }
function dentro(la,lo,anel){ let d=false; for(let i=0,j=anel.length-1;i<anel.length;j=i++){ const [ai,oi]=anel[i],[aj,oj]=anel[j]; if(((ai>la)!==(aj>la))&&(lo<(oj-oi)*(la-ai)/(aj-ai)+oi)) d=!d; } return d; }
function concDe(la,lo){
  const ord=C.map((c,i)=>[(c[2]-la)**2+((c[3]-lo)*0.78)**2,i]).sort((a,b)=>a[0]-b[0]).slice(0,12);
  for(const [,i] of ord){ const c=C[i]; c._p=c._p||(c[5]||[]).map(decPoly); let k=0; for(const a of c._p) if(dentro(la,lo,a)) k++; if(k%2) return i; }
  return ord[0][1]; }
async function carrega(cod){
  if(CACHE[cod]) return CACHE[cod];
  const r=await fetch('../dados/ruas/'+cod+'.json'); if(!r.ok) throw new Error('sem dados');
  const d=await r.json(); d.r.forEach(x=>{ x._c=cod; }); CACHE[cod]=d; return d; }

// ---------- geometria ----------
function dec5(s){ const o=[]; let i=0,la=0,lo=0; while(i<s.length){ for(const w of [0,1]){ let r=0,sh=0,b; do{ b=s.charCodeAt(i++)-63; r|=(b&31)<<sh; sh+=5; }while(b>=32); const v=(r&1)?~(r>>1):(r>>1); if(w) lo+=v; else la+=v; } o.push([la/1e5,lo/1e5]); } return o; }
function linhas(x){ return x[23]?x[23].split(' ').map(dec5):[[[x[6],x[7]]]]; }
function distSeg(la,lo,a,b){ const k=Math.cos(la*Math.PI/180); const px=lo*k,py=la,ax=a[1]*k,ay=a[0],bx=b[1]*k,by=b[0]; const dx=bx-ax,dy=by-ay; const L=dx*dx+dy*dy; let t=L?((px-ax)*dx+(py-ay)*dy)/L:0; t=Math.max(0,Math.min(1,t)); return Math.hypot(px-ax-t*dx,py-ay-t*dy)*111000; }
function maisPerto(d,la,lo,k){ const out=[];
  for(const x of d.r){ if(Math.abs(x[6]-la)>0.05||Math.abs(x[7]-lo)>0.06) continue; let m=1e9;
    for(const l of linhas(x)){ if(l.length===1) m=Math.min(m,distSeg(la,lo,l[0],l[0])); for(let i=1;i<l.length;i++) m=Math.min(m,distSeg(la,lo,l[i-1],l[i])); }
    out.push([m,x]); }
  out.sort((a,b)=>a[0]-b[0]); return out.slice(0,k||5); }

// ---------- palavras ----------
const RUMOS=['norte','nor-nordeste','nordeste','lés-nordeste','leste','lés-sueste','sueste','su-sueste','sul','su-sudoeste','sudoeste','oés-sudoeste','oeste','oés-noroeste','noroeste','nor-noroeste'];
const rumoNome=a=>RUMOS[Math.round(((a%360)+360)%360/22.5)%16];
const TIPOS={Travessa:'Travessa é a rua curta que liga duas outras, «atravessando» o quarteirão.',Beco:'Beco é a rua sem saída: entra-se e volta-se pelo mesmo lado.',
  Largo:'Largo é o espaço aberto onde a rua alarga: feira, igreja, chafariz, conversa.',Calçada:'Calçada era o nome das ruas empedradas a subir, quando quase todas eram de terra.',
  Canada:'Canada é o caminho entre muros ou sebes por onde passava o gado, palavra muito dos Açores e do Alentejo.',Azinhaga:'Azinhaga é o caminho estreito entre muros ou valados, à saída das terras.',
  Vereda:'Vereda é o caminho estreito, de pé posto, que encurta caminho.',Quelha:'Quelha é a ruela estreita e funda, palavra do Norte.',Viela:'Viela é a rua estreita e apertada, muitas vezes a de dentro das muralhas.',
  Praceta:'Praceta é uma praça pequena, quase sempre de bairros novos dos anos 60 para cá.',Avenida:'Avenida é a rua larga e com árvores que as cidades abriram a partir do século XIX.',
  Alameda:'Alameda era a avenida plantada de álamos (choupos), e ficou o nome para as avenidas de árvores.',Rossio:'Rossio era o terreno comum da terra, onde todos podiam pastar e fazer feira.',
  Escadas:'Escadas, escadinhas: ruas que não se sobem de carro.',Estrada:'Estrada era o caminho largo que ligava terras; muitas viraram ruas quando a terra cresceu.',
  Caminho:'Caminho é a via que ligava os campos e os lugares, antes de ser rua.',Ladeira:'Ladeira é a rua que sobe a encosta.',Praça:'Praça é o centro de muitas terras: mercado, câmara, pelourinho.',
  Rotunda:'A rotunda também tem nome: muitas vezes é a homenagem mais recente da terra.'};
const PISO={asphalt:'alcatrão',sett:'calçada de paralelepípedos',cobblestone:'calçada',unhewn_cobblestone:'calçada antiga, de pedra irregular',paving_stones:'blocos de pavê',
  concrete:'betão',unpaved:'terra batida',compacted:'saibro compactado',ground:'terra',dirt:'terra',earth:'terra',gravel:'gravilha',paved:'chão pavimentado',wood:'madeira',grass:'erva',sand:'areia'};
const VIA={pedestrian:'É uma rua só para peões.',footway:'É um caminho de peões.',steps:'É uma rua de escadas.',living_street:'É uma zona de coexistência: peões primeiro.',
  track:'É um caminho de campo, mais para tratores do que para carros.',path:'É um carreiro.',primary:'É uma das vias principais da terra.',trunk:'É uma via rápida.',secondary:'É uma via de ligação importante.'};
const CATN=['Uma data','Nossa Senhora','Um santo ou santa','Religião','Água','Árvores e plantas','Flores','Animais','Cores','Ofícios','Edifícios e usos','Relevo e lugar','Pontos cardeais','Valores e ideias','Países e terras do mundo'];
const PERN=['a Monarquia','o Liberalismo do século XIX','a 1.ª República','o Estado Novo','o 25 de Abril e a democracia'];
const ord=k=>k+'.ª';

// ---------- sol ----------
const DEG=Math.PI/180;
const decl=d=>23.44*Math.sin(2*Math.PI*(d-81)/365);
const azNascer=(lat,dc)=>{ const c=Math.sin(dc*DEG)/Math.cos(lat*DEG); return Math.abs(c)>1?null:Math.acos(c)/DEG; };
const MESES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
function diaNome(d){ const x=new Date(2027,0,1); x.setDate(d); return x.getDate()+' de '+MESES[x.getMonth()]; }
function diasCom(alvo){ // dias do ano em que a declinação é «alvo» (dois, um em cada metade)
  const r=[]; let b1=[9,0],b2=[9,0]; for(let d=1;d<=365;d++){ const e=Math.abs(decl(d)-alvo); if(d>=81-0&&d<264){ if(e<b1[0]) b1=[e,d]; } else if(e<b2[0]) b2=[e,d]; }
  if(b1[0]<0.4) r.push(b1[1]); if(b2[0]<0.4) r.push(b2[1]); return r.sort((a,b)=>a-b); }
function sol(x){
  const rumo=x[5], ret=x[4], lat=x[6]; if(rumo==null) return null;
  if(ret!=null&&ret<85) return {t:'A rua faz curvas: nunca se vê o sol alinhado com ela de uma ponta à outra.'};
  const amin=azNascer(lat,23.44), amax=azNascer(lat,-23.44);
  const r=rumo%180;
  if(r>=amin-0.5&&r<=amax+0.5){
    const alvoN=Math.asin(Math.cos(r*DEG)*Math.cos(lat*DEG))/DEG; // nascer na direção r
    const dn=diasCom(alvoN), dp=diasCom(-alvoN);
    let t='Olhando para '+rumoNome(r)+', o sol nasce mesmo ao fundo da rua '+(dn.length>1?'por volta de '+diaNome(dn[0])+' e de '+diaNome(dn[1]):'por volta de '+diaNome(dn[0]||172))+'.';
    t+=' Do outro lado, para '+rumoNome(r+180)+', põe-se ao fundo da rua '+(dp.length>1?'por volta de '+diaNome(dp[0])+' e de '+diaNome(dp[1]):'por volta de '+diaNome(dp[0]||355))+'.';
    if(Math.abs(r-amin)<=1.5) t+=' Está alinhada com o nascer do sol no dia mais comprido do ano: '+n(PAIS.sol_verao||748)+' ruas no país têm esta sorte.';
    if(Math.abs(r-amax)<=1.5) t+=' Está alinhada com o nascer do sol no dia mais curto do ano: só '+(PAIS.sol_inverno||17)+' ruas no país.';
    return {t, sim:true}; }
  if(r<20||r>160) return {t:'Segue de norte para sul: o sol nunca nasce nem se põe ao fundo dela, mas ao meio-dia solar (perto das 13h30 no verão, 12h30 no inverno) fica mesmo ao fundo, do lado sul. Ao meio-dia, uma das bermas está sempre à sombra.'};
  return {t:'O sol nunca nasce nem se põe mesmo ao fundo desta rua: aponta demasiado para '+(r<90?'norte':'sul')+'.'}; }

// ---------- desenho ----------
function desenho(x,d){
  const L=linhas(x); const pts=L.flat(); if(pts.length<2) return '';
  const k=Math.cos(x[6]*DEG); let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
  for(const [a,b] of pts){ const X=b*k,Y=-a; x0=Math.min(x0,X);x1=Math.max(x1,X);y0=Math.min(y0,Y);y1=Math.max(y1,Y); }
  const W=320,H=200,pad=18; const s=Math.min((W-2*pad)/Math.max(x1-x0,1e-6),(H-2*pad)/Math.max(y1-y0,1e-6));
  const ox=(W-(x1-x0)*s)/2, oy=(H-(y1-y0)*s)/2;
  const P=([a,b])=>((b*k-x0)*s+ox).toFixed(1)+','+((-a-y0)*s+oy).toFixed(1);
  // ruas vizinhas (contexto, mais claras)
  let viz='';
  for(const y of d.r){ if(y===x||Math.abs(y[6]-x[6])>0.02||Math.abs(y[7]-x[7])>0.025) continue;
    for(const l of linhas(y)){ if(l.length<2) continue; const ok=l.some(([a,b])=>{ const X=(b*k-x0)*s+ox, Y=(-a-y0)*s+oy; return X>-40&&X<W+40&&Y>-40&&Y<H+40; }); if(ok) viz+='<polyline points="'+l.map(P).join(' ')+'"/>'; } }
  const linha=L.filter(l=>l.length>1).map(l=>'<polyline points="'+l.map(P).join(' ')+'"/>').join('');
  const m=(x1-x0)*111000; let esc_=[10,20,50,100,200,500,1000,2000,5000].find(v=>v>m/4)||5000;
  return '<svg class="rua-des" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Desenho da rua"><g fill="none" stroke="currentColor" stroke-linecap="round" opacity=".18" stroke-width="2">'+viz+'</g>'+
    '<g fill="none" stroke="var(--acc)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'+linha+'</g>'+
    '<g fill="currentColor" font-size="11"><path d="M'+(W-14)+',8l5,12h-10z"/><text x="'+(W-14)+'" y="33" text-anchor="middle">N</text>'+
    '<rect x="10" y="'+(H-12)+'" width="'+(esc_/111000*s).toFixed(1)+'" height="3"/><text x="10" y="'+(H-16)+'">'+(esc_>=1000?esc_/1000+' km':esc_+' m')+'</text></g></svg>'; }

const dec=v=>(Math.round(v*10)/10).toLocaleString('pt-PT');
// ---------- cartão ----------
function cartao(x,d){
  const P=d.p||{}, cn=d.c, cod=x._c, id=cod+'-'+x[0];
  const blocos=[];
  // o nome
  let nm=[];
  if(TIPOS[x[2]]) nm.push(TIPOS[x[2]]);
  if(x[12]&&P[x[12]]){ const p=P[x[12]]; const anos=p[3]?(' ('+p[3]+(p[4]?'–'+p[4]:'')+')'):'';
    nm.push('O nome lembra <b>'+esc(p[0])+'</b>'+anos+(p[1]?', '+esc(p[1]):'')+'.'+(p[4]?' Morreu há '+(new Date().getFullYear()-p[4])+' anos.':'')+
      ' <a href="https://www.wikidata.org/wiki/Special:GoToLinkedPage/ptwiki/'+esc(x[12])+'" rel="noopener">Saber mais</a>'); }
  if(x[13]==='f') nm.push('É uma rua com nome de mulher: no país, só '+(PAIS.pct_mulheres||8)+' em cada 100 ruas com nome de pessoa.');
  if(x[24]) nm.push('O nome leva um título ('+esc(x[24])+'), como '+n(PAIS.titulos||0)+' ruas no país.');
  if(x[14]&&x[14].length) nm.push('Tema do nome: '+x[14].map(i=>CATN[i]).join(', ').toLowerCase()+'.');
  if(x[15]>=0) nm.push('Lembra '+PERN[x[15]]+'.');
  if(x[19]>1) nm.push('Há <b>'+n(x[19])+'</b> ruas com este nome no país'+(x[20]>1?', '+x[20]+' delas em '+esc(cn):'')+'.'); else nm.push('É a <b>única</b> rua do país com este nome.');
  if(x[22]){ const [t,km,err,az]=x[22];
    if(err<=15) nm.push('Tem o nome de '+esc(t)+', a '+km+' km, e aponta mesmo para lá (desvio de '+err+'°).');
    else if(err>=60) nm.push('Tem o nome de '+esc(t)+', mas vira-lhe as costas: '+esc(t)+' fica a '+km+' km, para '+rumoNome(az)+'.');
    else nm.push('Tem o nome de '+esc(t)+', que fica a '+km+' km, para '+rumoNome(az)+' (a rua desvia '+err+'°).'); }
  blocos.push(['O nome',nm]);
  // a forma
  let fo=[];
  const fechada=/^(Praça|Largo|Rotunda|Praceta|Pátio|Rossio|Adro|Terreiro)$/.test(x[2])||(x[4]!=null&&x[4]<12);
  x._f=fechada;
  const mesmo=d.r.filter(y=>y[2]===x[2]); const rk=d.r.filter(y=>y[3]>x[3]).length+1;
  if(x[3]){ const med=fechada?0:(PAIS.med||{})[x[2]]; fo.push('Tem <b>'+n(x[3])+' m</b>'+(med?(x[3]>med*1.8?', muito mais do que a '+x[2].toLowerCase()+' típica do país ('+med+' m)':x[3]<med*0.55?', menos do que a '+x[2].toLowerCase()+' típica do país ('+med+' m)':''):'')+'.'+
      (rk<=10&&d.r.length>20?' É a '+ord(rk)+' mais comprida de '+esc(cn)+', entre '+n(d.r.length)+'.':'')); }
  if(fechada&&x[3]>=60) fo.push('Dá a volta: as medidas são do contorno, sem princípio nem fim.');
  else if(x[4]!=null&&x[3]>=60) fo.push(x[4]>=97?'É praticamente reta.':x[4]>=90?'É quase reta.':x[4]>=75?'Tem algumas curvas.':x[4]>=50?'É torta: anda '+n(x[3])+' m para avançar '+n(Math.round(x[3]*x[4]/100))+' m.':'Dá voltas e mais voltas: anda '+n(x[3])+' m para avançar só '+n(Math.round(x[3]*x[4]/100))+' m.');
  if(x[5]!=null&&!fechada) fo.push('Segue de '+rumoNome(x[5]>90?x[5]+180:x[5])+' para '+rumoNome(x[5]>90?x[5]:x[5]+180)+'.');
  if(x[11]) fo.push(x[11]===1?'Uma das pontas não tem saída.':'Tem '+x[11]+' pontas sem saída.');
  if(x[21]&&x[21].length) fo.push('Cruza-se com '+(x[21].length===1?'a ':'')+x[21].slice(0,12).map(c=>{ const y=d.r.find(z=>z[1]===c); return y?'<a href="#'+cod+'-'+y[0]+'">'+esc(c)+'</a>':esc(c); }).join(', ')+(x[21].length>12?' e mais '+(x[21].length-12):'')+'.');
  if(VIA[x[8]]) fo.push(VIA[x[8]]);
  if(PISO[x[9]]) fo.push('O chão é de '+PISO[x[9]]+'.');
  if(x[10]&1) fo.push('Tem sentido único.');
  blocos.push(['A forma',fo]);
  // água e lugar
  let ag=[];
  if(x[10]&2) ag.push('Uma das pontas acaba no <b>mar</b>, como só '+n(PAIS.mar||412)+' ruas no país.');
  if(x[10]&4) ag.push('Uma das pontas acaba num <b>rio</b>.');
  else if(x[10]&8) ag.push('Uma das pontas acaba numa ribeira.');
  if(x[16]!=null) ag.push(x[16]<1?'Fica a menos de um quilómetro do mar.':'Fica a '+n(Math.round(x[16]))+' km do mar.');
  if(x[18]) ag.push('Fica em '+esc(x[18])+(x[17]?' ('+esc(String(x[17]).toLowerCase())+')':'')+', concelho de '+esc(cn)+'.');
  blocos.push(['Onde fica',ag]);
  // 2.ª volta (26 nov 2026): relevo, esquinas, vida na rua, nomes antigos, fama, distâncias
  const v=x[25]||{};
  if(x[12]&&P[x[12]]&&P[x[12]].length>5){ const p=P[x[12]]; let f=[];
    if(p[5]>1) f.push('tem '+n(p[5])+' ruas no país');
    if(p[7]!=null) f.push('foi lido '+n(p[7])+' vezes num ano na Wikipédia em português');
    if(p[6]) f.push('tem artigo em '+p[6]+' línguas');
    if(f.length) nm.push(esc(p[0])+' '+f.join(', ')+'.'+(p[7]!=null&&p[5]>=15&&p[7]/p[5]<300?' Muitas ruas para tão pouca fama hoje.':p[7]>=200000&&p[5]<=3?' Muito lido, mas com poucas ruas.':'')); }
  if(v.na&&v.na.length) blocos.push(['Outros nomes',['Já se chamou '+v.na.slice(0,3).map(a=>'<b>'+esc(a)+'</b>').join(' e ')+(v.an?'; o nome de hoje é de '+v.an:'')+'.'+(v.nf==='cml'?' Fonte: Câmara Municipal de Lisboa.':'')]]);
  let sd=[];
  if(v.a){ const dn=v.a[1]-v.a[0];
    sd.push(dn<3?'Fica aos '+n(v.a[0])+' metros de altitude.':'Vai dos <b>'+n(v.a[0])+'</b> aos <b>'+n(v.a[1])+' metros</b> de altitude: '+n(dn)+' m de diferença.');
    if(v.d!=null&&x[3]>=50) sd.push(v.d<2?'É plana.':v.d<5?'Sobe devagar: '+dec(v.d)+' m em cada 100.':v.d<10?'Sobe a sério: '+dec(v.d)+' m em cada 100.':v.d<15?'É íngreme: '+dec(v.d)+' m em cada 100. A pé, sente-se nas pernas.':'É muito íngreme: '+dec(v.d)+' m em cada 100.');
    if(v.d!=null&&x[17]==='Cidade'&&v.d>=3) sd.push('<small>Na cidade é uma estimativa: o mapa de altitudes tem um ponto a cada 30 m e os prédios podem enganar.</small>');
    if(v.ig) sd.push('Lá em cima, na ponta mais alta, há uma igreja ou capela.'); }
  if(sd.length) blocos.push(['Subir e descer',sd]);
  let es=[];
  if(v.c&&v.c[0]){ const [c,t,xx,e]=v.c; const pr=[]; if(xx) pr.push(xx+' em cruz'); if(t) pr.push(t+' em T'); if(e) pr.push(e+' em estrela');
    es.push('Tem '+c+' esquina'+(c>1?'s':'')+' com outras ruas'+(pr.length?' ('+pr.join(', ')+')':'')+'.'); }
  if(v.q) es.push('Entre duas esquinas há, em média, '+n(v.q)+' m.');
  if(v.ml) es.push('É a rua com mais esquinas de '+esc(x[18]||cn)+': o centro da terra passa por aqui.'); else if(v.cr) es.push('É das 3 ruas com mais esquinas de '+esc(x[18]||cn)+'.');
  if(v.kv!=null&&v.kv>=1) es.push('A rua com nome mais perto fica a '+dec(v.kv)+' km: é uma rua sozinha.');
  if(v.kp!=null&&v.po) es.push(v.kp<0.3?'Fica no centro de '+esc(v.po)+'.':'Fica a '+dec(v.kp)+' km do centro de '+esc(v.po)+'.');
  if(es.length) blocos.push(['Esquinas e distâncias',es]);
  let vi=[]; const V=v.vi||{}; const s_=(...k)=>k.reduce((a,b)=>a+(V[b]||0),0);
  const lj=s_('loja','mercearia','padaria'), cf=s_('cafe','bar','restaurante'), ar=s_('arvore'), bj=s_('banco_jardim');
  if(lj||cf) vi.push('Tem '+[lj?lj+' loja'+(lj>1?'s':''):'',cf?cf+' café'+(cf>1?'s':'')+', bar'+(cf>1?'es':'')+' ou restaurante'+(cf>1?'s':''):''].filter(Boolean).join(' e ')+'.');
  if(ar) vi.push(ar+' árvore'+(ar>1?'s':'')+' marcada'+(ar>1?'s':'')+' no mapa'+(x[3]>=100&&ar>=5?' (uma a cada '+Math.round(x[3]/ar)+' m)':'')+'.');
  if(bj) vi.push(bj+' banco'+(bj>1?'s':'')+' para sentar.');
  const ou=[['farmacia','farmácia','farmácias'],['escola','escola','escolas'],['igreja','igreja','igrejas'],['fonte','fonte','fontes'],['parque_infantil','parque infantil','parques infantis'],['autocarro','paragem de autocarro','paragens de autocarro'],['multibanco','multibanco','multibancos'],['museu','museu','museus']].filter(([k])=>V[k]).map(([k,t,tp])=>V[k]>1?V[k]+' '+tp:t);
  if(ou.length) vi.push('Também tem '+ou.join(', ')+'.');
  if(v.mo) vi.push(v.mo===1?'Há um monumento do De Caminho à porta.':'Há '+v.mo+' monumentos do De Caminho à porta.');
  if(vi.length) blocos.push(['A vida na rua',vi.concat(['<small>Contado no OpenStreetMap, a menos de 25 m: onde o mapa está incompleto, a conta fica curta.</small>'])]);
  const s=fechada?null:sol(x); if(s) blocos.push(['O sol',[s.t]]);
  const hist=d.h&&d.h[x[0]];
  const gu=guardada(id);
  return '<article class="rua-c" id="c'+id+'"><p class="rua-tipo">'+esc(x[2])+' · '+esc(cn)+'</p><h2>'+esc(x[1])+'</h2>'+desenho(x,d)+
    (hist?'<p class="rua-hist">Esta rua tem história. <a href="../ruas/'+esc(hist)+'/">Ler a história</a></p>':'')+
    blocos.filter(b=>b[1].length).map(b=>'<section><h3>'+b[0]+'</h3>'+b[1].map(p=>'<p>'+p+'</p>').join('')+'</section>').join('')+
    '<div class="rua-acoes"><button type="button" class="b1" data-guardar="'+esc(id)+'">'+(gu?'✓ No Caderno':'＋ Guardar no Caderno')+'</button>'+
    '<button type="button" class="b2" data-partilhar="'+esc(id)+'">Partilhar</button><button type="button" class="b2" data-ouvir>Ouvir</button>'+
    '<a class="b2" href="../#ponto='+x[6]+','+x[7]+','+encodeURIComponent(x[1])+'">Ver no mapa</a></div>'+
    '<p class="note">'+(d.t?'<a href="../terras/'+esc(d.t)+'/ruas/">As ruas de '+esc(cn)+'</a> · ':'')+'<a href="mais/">A rua mais… do país</a>'+
    ' · Medidas sobre o OpenStreetMap (ODbL): se algo estiver mal, pode ser corrigido lá.</p></article>'; }

// ---------- Caderno ----------
const K='dc_ruas';
function lista(){ try{ const v=JSON.parse(localStorage.getItem(K)||'[]'); return Array.isArray(v)?v:[]; }catch(e){ return []; } }
function guardada(id){ return lista().some(r=>r.i===id); }
function alterna(id,nome,z){ let l=lista(); const i=l.findIndex(r=>r.i===id); if(i>=0) l.splice(i,1); else l.unshift({i:id,n:nome,z:z,t:new Date().toISOString().slice(0,10)});
  try{ localStorage.setItem(K,JSON.stringify(l.slice(0,200))); }catch(e){} return i<0; }

// ---------- interface ----------
const ec=$('rc'), eq=$('rq'), sug=$('rsug'), out=$('rcartao'), est=$('rest');
function estado(t){ est.textContent=t||''; }
function sugestoes(h){ sug.innerHTML=h; sug.hidden=!h; }
async function escolheConc(i,manter){
  conc=i; ec.value=C[i][0]; try{ localStorage.setItem('dc_rua_conc',C[i][1]); }catch(e){}
  estado('A carregar as ruas de '+C[i][0]+'…');
  try{ dados=await carrega(C[i][1]); estado(n(dados.r.length)+' ruas em '+C[i][0]+'. Escreve o nome da tua rua.'); }
  catch(e){ dados=null; estado('Ainda não temos as ruas de '+C[i][0]+'.'); }
  if(!manter&&!eq.value) eq.focus(); else if(eq.value) mostraRuas(); }
function mostraConcs(){
  const r=procura(ec.value,C.map((c,i)=>({c,i})),o=>o.c[0],8);
  sugestoes(r.map(o=>'<button type="button" data-conc="'+o.i+'"><b>'+esc(o.c[0])+'</b><small>'+n(IDX[o.c[1]]||0)+' ruas</small></button>').join('')); }
function mostraRuas(){
  if(!dados){
    const qt=toks(eq.value); // «rua x braga»: o concelho no fim
    for(let k=Math.min(4,qt.length-1);k>=1;k--){ const fim=qt.slice(-k).join(' '); const i=C.findIndex(c=>toks(c[0]).join(' ')===fim); if(i>=0){ const w=eq.value.trim().split(/[\s,]+/); eq.value=w.slice(0,Math.max(1,w.length-C[i][0].split(/\s+/).length)).join(' '); escolheConc(i); return; } }
    sugestoes('<p class="note" style="padding:8px 12px">Escolhe primeiro a terra (o concelho), ou toca em «Onde estou».</p>'); return; }
  const r=procura(eq.value,dados.r,x=>x[1],12);
  sugestoes(r.length?r.map(x=>'<button type="button" data-rua="'+x[0]+'"><b>'+esc(x[1])+'</b><small>'+esc(x[18]||'')+(x[3]?' · '+n(x[3])+' m':'')+'</small></button>').join(''):
    '<p class="note" style="padding:8px 12px">Não encontrámos. Experimenta só a palavra principal (por exemplo «Camões» em vez de «Rua Luís Vaz de Camões»).</p>'); }
function abre(x,d,rolar){
  out.innerHTML=cartao(x,d); sugestoes(''); eq.value=x[1];
  const h='#'+x._c+'-'+x[0]; if(location.hash!==h) history.replaceState(null,'',h);
  document.title=x[1]+', '+d.c+' · A tua rua · De Caminho';
  if(rolar) out.scrollIntoView({behavior:'smooth',block:'start'}); }
ec.addEventListener('input',()=>{ dados=null; conc=null; ec.value.trim()?mostraConcs():sugestoes(''); });
ec.addEventListener('focus',()=>{ if(ec.value&&conc==null) mostraConcs(); });
eq.addEventListener('input',()=>{ eq.value.trim()?mostraRuas():sugestoes(''); });
eq.addEventListener('keydown',e=>{ if(e.key==='Enter'){ const b=sug.querySelector('button'); if(b){ e.preventDefault(); b.click(); } } });
ec.addEventListener('keydown',e=>{ if(e.key==='Enter'){ const b=sug.querySelector('button'); if(b){ e.preventDefault(); b.click(); } } });
sug.addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b) return;
  if(b.dataset.conc!=null) escolheConc(+b.dataset.conc);
  else if(b.dataset.rua!=null&&dados){ const x=dados.r.find(y=>y[0]===+b.dataset.rua); if(x) abre(x,dados,true); }
  else if(b.dataset.perto!=null){ const [c,i]=b.dataset.perto.split('-'); const d=CACHE[c]; const x=d&&d.r.find(y=>y[0]===+i); if(x){ dados=d; conc=CBY[c]; ec.value=d.c; abre(x,d,true); } } });
$('ronde').addEventListener('click',()=>{
  if(!navigator.geolocation){ estado('Este aparelho não dá a localização.'); return; }
  estado('A procurar onde estás…');
  navigator.geolocation.getCurrentPosition(async p=>{
    const la=p.coords.latitude, lo=p.coords.longitude; const i=concDe(la,lo);
    try{ const d=await carrega(C[i][1]); dados=d; conc=i; ec.value=C[i][0];
      let pr=maisPerto(d,la,lo,4);
      if(!pr.length||pr[0][0]>250){ for(const v of (C[i][4]||[]).slice(0,4)){ try{ const d2=await carrega(C[v][1]); pr=pr.concat(maisPerto(d2,la,lo,3)); }catch(e){} } pr.sort((a,b)=>a[0]-b[0]); }
      if(!pr.length){ estado('Não encontrámos ruas com nome perto de ti.'); return; }
      const x=pr[0][1]; const dx=CACHE[x._c]; dados=dx; conc=CBY[x._c]; ec.value=dx.c; abre(x,dx,false);
      estado(pr[0][0]<60?'Estás na '+x[1]+'.':'A rua com nome mais perto fica a '+n(Math.round(pr[0][0]))+' m.');
      if(pr.length>1) sugestoes('<p class="note" style="padding:6px 12px;margin:0">Ou estás noutra?</p>'+pr.slice(1,4).map(([m,y])=>'<button type="button" data-perto="'+y._c+'-'+y[0]+'"><b>'+esc(y[1])+'</b><small>a '+n(Math.round(m))+' m</small></button>').join(''));
    }catch(e){ estado('Ainda não temos as ruas de '+C[i][0]+'.'); } },
    ()=>estado('Sem localização. Escreve o nome da terra e da rua.'),{enableHighAccuracy:true,timeout:15000,maximumAge:60000}); });
out.addEventListener('click',e=>{
  const g=e.target.closest('[data-guardar]'); if(g){ const id=g.dataset.guardar; const [c,i]=id.split('-'); const d=CACHE[c]; const x=d.r.find(y=>y[0]===+i);
    const sim=alterna(id,x[1],d.c); g.textContent=sim?'✓ No Caderno':'＋ Guardar no Caderno'; return; }
  const s=e.target.closest('[data-partilhar]'); if(s){ const url=location.href.split('#')[0].split('?')[0]+'#'+s.dataset.partilhar; const t=out.querySelector('h2').textContent;
    if(navigator.share) navigator.share({title:t+' · De Caminho',text:'Lê a '+t+' de outra maneira:',url}).catch(()=>{});
    else if(navigator.clipboard) navigator.clipboard.writeText(url).then(()=>{ s.textContent='Link copiado'; setTimeout(()=>s.textContent='Partilhar',2000); }); return; }
  const o=e.target.closest('[data-ouvir]'); if(o&&window.speechSynthesis){ speechSynthesis.cancel(); const a=out.querySelector('article');
    const txt=[a.querySelector('h2').textContent].concat([...a.querySelectorAll('section p')].map(p=>p.textContent.replace('Saber mais',''))).join('. ');
    const u=new SpeechSynthesisUtterance(txt); u.lang='pt-PT'; const v=speechSynthesis.getVoices().find(v=>/pt-PT|pt_PT/.test(v.lang)); if(v) u.voice=v; speechSynthesis.speak(u); return; }
  const a=e.target.closest('a[href^="#"]'); if(a){ e.preventDefault(); daHash(a.getAttribute('href')); } });
async function daHash(h){
  const m=/^#(\d{3,4})(?:-(\d+))?$/.exec(h||''); if(!m) return false;
  const i=CBY[m[1]]; if(i==null) return false;
  if(!m[2]){ await escolheConc(i,true); return true; }
  try{ const d=await carrega(m[1]); const x=d.r.find(y=>y[0]===+m[2]); conc=i; dados=d; ec.value=C[i][0]; if(x){ abre(x,d,false); estado(''); } else estado('Esta rua já não está nos nossos dados.'); }
  catch(e){ console.error(e); estado('Não conseguimos carregar esta rua. Tens rede?'); }
  return true; }
addEventListener('hashchange',()=>daHash(location.hash));
(async function(){
  if(await daHash(location.hash)) return;
  const u=new URLSearchParams(location.search), c=u.get('c'), q=u.get('q');
  if(q) eq.value=q;
  if(q&&!c){ const qt=toks(q); for(let k=Math.min(4,qt.length-1);k>=1;k--){ const fim=qt.slice(-k).join(' '); const i=C.findIndex(x=>toks(x[0]).join(' ')===fim); if(i>=0){ const w=q.trim().split(/[\s,]+/); eq.value=w.slice(0,Math.max(1,w.length-C[i][0].split(/\s+/).length)).join(' '); await escolheConc(i,true); return; } } }
  let cod=c; if(!cod){ try{ cod=localStorage.getItem('dc_rua_conc'); }catch(e){} }
  if(cod&&CBY[cod]!=null) await escolheConc(CBY[cod],true); else if(q) mostraRuas();
})();
window.DCRUAS={lista};
})();
