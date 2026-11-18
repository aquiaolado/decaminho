// O meu caminho (18 nov 2026): o que saiu da dissecação de seis jogos de exploração (relatório de posicionamento, secção 2.1b).
// Tudo fica neste aparelho (localStorage); nada vai para nenhum servidor. Nada castiga: não há dias perdidos nem pontos tirados.
// Serve a página principal (fim do passeio, selos escondidos ao passar) e as páginas meu/, missoes/, guia/ e cuidar/.
//   RARIDADE  raridade própria de cada sítio (0 comum a 3 raríssimo), só com dados do sítio: sem artigo na Wikipédia, sem fotografia
//             no Commons, isolado (poucos sítios num raio de 3 km, o que quer dizer longe e mais difícil de chegar).
//   ESCONDIDOS selos que não aparecem em lado nenhum até se passar a menos de 150 m (com o GPS ligado); dc_escondidos {chave: data}.
//   FIM       ecrã de fim do passeio (tempo, distância, paragens), que vira postal; guarda o passeio em dc_passeios.
//   TITULO    título de progresso por terra (De passagem, Visitante, Conhecedor, Quase da terra, Da casa).
//   FAVORITO  um só favorito por concelho (dc_favoritos {concelho: chave}): escolher obriga a pensar no que vale mesmo a pena.
//   CONVERSA  desafios de falar com quem é de cá, ligados aos produtos da terra (dc_conversas {concelho: {n.º: data}}).
(function(){
'use strict';
const ler=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)); return v==null?d:v; }catch(e){ return d; } };
const grava=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} };
const hoje=()=>new Date().toISOString().slice(0,10);
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const R=()=>(typeof RAW!=='undefined'&&RAW.d)||[];
const chave=r=>r[0]+'|'+r[1];
let IDX=null; const linha=k=>{ if(!IDX){ IDX=new Map(); for(const r of R()) IDX.set(chave(r),r); } return IDX.get(k)||null; };
const dist=(a,b,c,d)=>{ const x=(d-b)*Math.cos((a+c)*Math.PI/360), y=c-a; return Math.sqrt(x*x+y*y)*111.2; };
const h32=s=>{ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=Math.imul(h,16777619); } return h>>>0; };

// ---------- raridade ----------
let VIZ=null;
function vizinhos(r){ if(!VIZ){ VIZ=new Map(); for(const x of R()){ const k=Math.floor(x[1]/.03)+':'+Math.floor(x[2]/.03); VIZ.set(k,(VIZ.get(k)||0)+1); } }
  const a=Math.floor(r[1]/.03), b=Math.floor(r[2]/.03); let n=0; for(let i=-1;i<=1;i++) for(let j=-1;j<=1;j++) n+=VIZ.get((a+i)+':'+(b+j))||0; return n-1; }
const NIVEL_R=[{n:'Comum',e:'',c:'#8a8174'},{n:'Pouco visto',e:'◆',c:'#3f6f80'},{n:'Raro',e:'◆◆',c:'#7b4fa0'},{n:'Raríssimo',e:'◆◆◆',c:'#b4532a'}];
function raridade(r){ if(typeof r==='string') r=linha(r); if(!r) return 0; let p=0;
  if(!r[7]) p++; if(!r[6]) p++; const v=vizinhos(r); if(v<8) p++; if(v<3) p++;
  return Math.min(3,p>=4?3:p>=3?2:p>=2?1:0); }
const RARIDADE={nivel:raridade,nome:i=>NIVEL_R[i].n,info:i=>NIVEL_R[i],
  selo:i=>i?`<span class="rar" title="${NIVEL_R[i].n}" style="color:${NIVEL_R[i].c};font-size:.8em;font-weight:600;white-space:nowrap">${NIVEL_R[i].e} ${NIVEL_R[i].n}</span>`:''};

// ---------- selos escondidos ----------
// um em cada 23 dos sítios pouco vistos, raros ou raríssimos (cerca de 400 no país); sempre os mesmos, para todos
let ESC=null;
function escondidos(){ if(ESC) return ESC; ESC=[]; for(const r of R()){ if(h32(r[0]+'#'+r[1])%23) continue; if(raridade(r)<1) continue; ESC.push(r); } return ESC; }
let ultimo=0;
function perto(lat,lon){ const t=Date.now(); if(t-ultimo<8000) return null; ultimo=t;
  const ach=ler('dc_escondidos',{});
  for(const r of escondidos()){ if(Math.abs(r[1]-lat)>.003||Math.abs(r[2]-lon)>.004) continue; const k=chave(r); if(ach[k]) continue;
    if(dist(lat,lon,r[1],r[2])<=.15){ ach[k]=hoje(); grava('dc_escondidos',ach); return r; } }
  return null; }
function pistas(conc){ const out=[]; const ach=ler('dc_escondidos',{});
  for(const r of escondidos()) if(r[4]===conc && !ach[chave(r)]) out.push(`um sítio de tipo «${r[3]||'património'}» cujo nome começa por «${r[0].charAt(0)}»`);
  return out; }
const ESCONDIDOS={lista:escondidos,perto,pistas,achados:()=>ler('dc_escondidos',{})};

// ---------- título por terra ----------
const TITULOS=[[1,'De passagem'],[3,'Visitante'],[8,'Conhecedor'],[15,'Quase da terra'],[30,'Da casa']];
function titulo(n,total){ let t=null,prox=null; for(const [m,nome] of TITULOS){ if(n>=m||(m===30&&total&&n>=Math.ceil(total/2)&&n>=3)) t=nome; else if(!prox) prox={m,nome}; }
  if(t==='Da casa') prox=null; return {t,prox}; }
const TITULO={de:titulo,lista:TITULOS};

// ---------- favorito escasso ----------
const FAVORITO={todos:()=>ler('dc_favoritos',{}),
  de:conc=>ler('dc_favoritos',{})[conc]||null,
  marcar(conc,k){ const f=ler('dc_favoritos',{}); if(f[conc]===k) delete f[conc]; else f[conc]=k; grava('dc_favoritos',f); return f[conc]||null; }};

// ---------- conversas com quem é de cá ----------
function produtosDe(conc){ if(typeof PRODUTOS==='undefined') return []; const ix=PRODUTOS.t[conc]||[]; return ix.map(i=>PRODUTOS.p[i]).filter(Boolean); }
function conversas(conc){ const ps=produtosDe(conc), q=[];
  const p=ps.find(x=>x[1]==='doce')||ps[0];
  if(p) q.push(`Pergunta a alguém de cá onde se come ou se compra «${p[0]}», e quem o faz melhor.`);
  const p2=ps.find(x=>x!==p&&/queijo|enchido|vinho|pao|mel|azeite/.test(x[1]));
  if(p2) q.push(`Pergunta a alguém de cá como se faz «${p2[0]}»: quem ainda o faz em casa e em que altura do ano.`);
  q.push(`Pergunta qual é a festa da terra, quando é e o que não se pode perder nela.`);
  q.push(`Pergunta qual é o sítio de ${conc} que quem vem de fora nunca vê, e vai lá.`);
  q.push(`Pergunta que nome se dava antigamente a esta rua ou a este largo.`);
  return q.slice(0,4); }
const CONVERSA={de:conversas,feitas:conc=>ler('dc_conversas',{})[conc]||{},
  marcar(conc,i){ const c=ler('dc_conversas',{}); c[conc]=c[conc]||{}; if(c[conc][i]) delete c[conc][i]; else c[conc][i]=hoje(); grava('dc_conversas',c); return !!c[conc][i]; }};

// ---------- fim do passeio ----------
// comecar() ao iniciar (percurso ou deriva); acabar() ao terminar: diz quanto tempo, quantos km a pé (medidos pelo GPS, dc_ritmo)
// e as paragens novas, e faz o postal. Funciona também sem GPS (só tempo e paragens marcadas à mão).
function comecar(modo){ grava('dc_fim_atual',{t0:Date.now(),km0:(ler('dc_ritmo',{km:0}).km||0),k0:ler('dc_known',[]).length,modo:modo||'passeio'}); }
function acabar(terra){ const a=ler('dc_fim_atual',null); if(!a) return null; localStorage.removeItem('dc_fim_atual');
  const kn=ler('dc_known',[]), H=ler('dc_hist',{}), min=Math.max(1,Math.round((Date.now()-a.t0)/60000));
  const novos=kn.filter(k=>H[k]&&H[k]>=a.t0-60000).map(linha).filter(Boolean);
  const km=Math.max(0,(ler('dc_ritmo',{km:0}).km||0)-a.km0);
  if(min<3&&!novos.length) return null;
  const conc=terra||(novos[0]&&novos[0][4])||'';
  const p={d:hoje(),t0:a.t0,min,km:Math.round(km*10)/10,n:novos.length,ks:novos.map(chave),terra:conc,modo:a.modo};
  const L=ler('dc_passeios',[]); L.push(p); if(L.length>500) L.shift(); grava('dc_passeios',L);
  mostrar(p,novos); return p; }
const fmtMin=m=>m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+String(m%60).padStart(2,'0'):'');
function mostrar(p,novos){ let dlg=document.getElementById('fim-dlg');
  if(!dlg){ dlg=document.createElement('dialog'); dlg.id='fim-dlg'; dlg.style.cssText='border:0;border-radius:18px;padding:0;max-width:min(460px,94vw);width:100%;background:var(--card,#fffdf8);color:var(--ink,#23201b)'; document.body.appendChild(dlg); }
  const nomes=novos.map(r=>(typeof PORQUE!=='undefined'&&PORQUE.n&&PORQUE.n[r[8]])||r[0]);
  const conv=p.terra?conversas(p.terra)[0]:'';
  const big=(v,l)=>`<div style="flex:1;text-align:center"><div style="font:600 34px/1.1 Fraunces,serif;color:var(--acc,#7a2e1f)">${v}</div><div style="font-size:13px;color:var(--mut,#665e52)">${l}</div></div>`;
  dlg.innerHTML=`<div style="padding:16px 18px"><button type="button" class="fim-x" aria-label="Fechar" style="float:right;border:0;background:none;width:auto;height:auto;padding:0 4px;box-shadow:none;font-size:22px;cursor:pointer;color:inherit">×</button>
    <p style="font:600 20px Fraunces,serif;margin:0 0 10px">Passeio feito${p.terra?' em '+esc(p.terra):''}</p>
    <div style="display:flex;gap:6px;margin:6px 0 12px">${big(fmtMin(p.min),'de passeio')}${big(p.km>=.1?p.km.toLocaleString('pt-PT')+' km':'—','a pé (GPS)')}${big(p.n,p.n===1?'paragem':'paragens')}</div>
    ${nomes.length?`<p style="margin:0 0 8px;font-size:15px">${esc(nomes.slice(0,8).join(' · '))}${nomes.length>8?' e mais '+(nomes.length-8):''}</p>`:'<p class="note" style="margin:0 0 8px">Não marcaste paragens desta vez. Não faz mal: o caminho também conta.</p>'}
    ${conv?`<p style="margin:0 0 10px;font-size:14px;background:var(--soft,#ece4d4);border-radius:12px;padding:8px 10px">💬 Antes de ires: ${esc(conv)}</p>`:''}
    <p style="display:flex;flex-wrap:wrap;gap:6px;margin:0"><button type="button" class="fim-p" style="border:0;cursor:pointer;font:inherit;font-weight:600;background:var(--acc,#7a2e1f);color:var(--on,#fff);border-radius:999px;padding:10px 18px">✉️ Fazer o postal deste passeio</button>
    <a href="${(document.querySelector('script[src*="meu.js"]')||{}).src?.replace(/meu\.js.*$/,'')||''}meu/" style="align-self:center;margin-left:6px">O meu diário</a></p>
    <p class="note" style="margin:8px 0 0;font-size:13px">Fica guardado no teu diário, só neste aparelho.</p></div>`;
  dlg.querySelector('.fim-x').onclick=()=>dlg.close();
  dlg.querySelector('.fim-p').onclick=()=>postal(p,novos);
  if(dlg.showModal) dlg.showModal(); else dlg.setAttribute('open',''); }
function postal(p,novos){ if(!window.POSTAL) return; if(!novos) novos=(p.ks||[]).map(linha).filter(Boolean);
  const comFoto=novos.find(r=>r[6]&&r[6]!==r[19]);
  const nomes=novos.map(r=>(typeof PORQUE!=='undefined'&&PORQUE.n&&PORQUE.n[r[8]])||r[0]);
  const partes=[fmtMin(p.min)+' de passeio']; if(p.km>=.1) partes.push(p.km.toLocaleString('pt-PT')+' km a pé'); if(p.n) partes.push(p.n+(p.n===1?' paragem':' paragens'));
  POSTAL.abrir({img:comFoto?'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(comFoto[6].replace(/ /g,'_'))+'?width=1200':'',
    titulo:p.terra?'Um passeio em '+p.terra:'O meu passeio',frase:partes.join(' · ')+'.'+(nomes.length?' '+nomes.slice(0,4).join(', ')+(nomes.length>4?'…':'.'):''),
    lugar:new Date(p.t0).toLocaleDateString('pt-PT',{day:'numeric',month:'long',year:'numeric'}),terra:p.terra||'De Caminho',link:'https://decaminho.pt/'}); }
const FIM={comecar,acabar,mostrar,postal,passeios:()=>ler('dc_passeios',[]),fmtMin};


// ---------- missões de vila e guia em papel ----------
// gerar(lat,lon): 5 a 8 paragens a pé (até ~700 m do centro), pela ordem em que se andam, das mais importantes para as outras.
const PESO=c=>/mundial/i.test(c)?10:/nacional/i.test(c)?8:/interesse p[uú]blico/i.test(c)?6:/municipal/i.test(c)?4:/vias de/i.test(c)?3:1;
function valor(r){ const PQ=(typeof PORQUE!=='undefined'&&PORQUE.q)||{}; return PESO(r[5]||'')+(PQ[r[8]]?2.5:0)+(r[6]?1:0)+(r[7]?.5:0); }
function gerar(lat,lon,max){ max=max||8; const C=[];
  for(const r of R()){ if(Math.abs(r[1]-lat)>.008||Math.abs(r[2]-lon)>.01) continue; const d=dist(lat,lon,r[1],r[2]); if(d>.7) continue; if(r[16]&&/concelho|freguesia/.test(r[16])) continue; C.push({r,d,v:valor(r)}); }
  C.sort((a,b)=>b.v-a.v||a.d-b.d); const esc1=[]; for(const c of C){ if(esc1.length>=max) break; if(esc1.some(x=>dist(x.r[1],x.r[2],c.r[1],c.r[2])<.03)) continue; esc1.push(c); }
  if(esc1.length<5) return null;
  // ordem a pé: começa no mais afastado do centro e vai sempre ao mais perto
  let cur=esc1.slice().sort((a,b)=>b.d-a.d)[0]; const out=[cur], resto=new Set(esc1); resto.delete(cur);
  while(resto.size){ let best=null,bd=1e9; for(const c of resto){ const d=dist(cur.r[1],cur.r[2],c.r[1],c.r[2]); if(d<bd){bd=d;best=c;} } out.push(best); resto.delete(best); cur=best; }
  let km=0; for(let i=1;i<out.length;i++) km+=dist(out[i-1].r[1],out[i-1].r[2],out[i].r[1],out[i].r[2])*1.3;
  return {paragens:out.map(x=>x.r),km:Math.round(km*10)/10,conc:out[0].r[4]}; }
let VILAS=null;
function vilas(){ if(VILAS) return VILAS; const A=.004,B=.005,G=new Map();
  for(const r of R()){ if(PESO(r[5]||'')<3) continue; const k=Math.floor(r[1]/A)+':'+Math.floor(r[2]/B); if(!G.has(k)) G.set(k,[]); G.get(k).push(r); }
  const cand=[]; for(const [k,rs] of G){ const [a,b]=k.split(':').map(Number); let n=0,v=0,la=0,lo=0; const fr={};
    for(let i=-1;i<=1;i++) for(let j=-1;j<=1;j++) for(const r of (G.get((a+i)+':'+(b+j))||[])){ n++; v+=valor(r); la+=r[1]; lo+=r[2]; if(r[4]) fr[r[4]]=(fr[r[4]]||0)+1; }
    if(n>=5) cand.push({lat:la/n,lon:lo/n,n,v,conc:Object.entries(fr).sort((p,q)=>q[1]-p[1])[0]?.[0]||''}); }
  cand.sort((p,q)=>q.v-p.v); const out=[], vistoC={};
  for(const c of cand){ if(out.some(o=>dist(o.lat,o.lon,c.lat,c.lon)<2.5)) continue; vistoC[c.conc]=(vistoC[c.conc]||0)+1; c.nome=c.conc+(vistoC[c.conc]>1?' ('+vistoC[c.conc]+')':''); out.push(c); if(out.length>=300) break; }
  return VILAS=out; }
const MISSAO={gerar,vilas,valor,feitas:()=>ler('dc_missoes',{}),
  marcar(id,i,total){ const m=ler('dc_missoes',{}); const o=m[id]||(m[id]={p:{}}); o.p[i]=hoje(); if(Object.keys(o.p).length>=total&&!o.fim) o.fim=hoje(); grava('dc_missoes',m); return o; }};

// ---------- esquema de «Ler um monumento» para um sítio (precisa de palavras.js) ----------
let PIDM=null;
function esquema(r){ if(typeof PALAVRAS==='undefined') return null; if(!PIDM) PIDM=new Map(PALAVRAS.p.map(p=>[p[0],p]));
  const t=String(r[0]+' | '+r[3]).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'');
  const e=PALAVRAS.e.find(e=>new RegExp(e[4]).test(t)); if(!e) return null;
  return {id:e[0],nome:e[1],partes:e[5].map(id=>(PIDM.get(id)||[])[1]).filter(Boolean)}; }

// ---------- série semanal gentil (5.5): 3 sítios novos por semana; uma semana falhada em cada quatro não parte a série ----------
const segunda=t=>{ const d=new Date(t); d.setHours(0,0,0,0); d.setDate(d.getDate()-((d.getDay()+6)%7)); return d.getTime(); };
function serie(){ const H=ler('dc_hist',{}), por={}; for(const t of Object.values(H)){ if(!t) continue; const w=segunda(t); por[w]=(por[w]||0)+1; }
  const S=7*864e5, agora=segunda(Date.now()), esta=por[agora]||0; let n=0, folgas=[], w=agora-S;
  if(esta>=3) n=1;
  for(let i=0;i<520;i++,w-=S){ if((por[w]||0)>=3){ n++; continue; } folgas=folgas.filter(f=>f-w<4*S); if(n>0&&!folgas.length){ folgas.push(w); continue; } break; }
  return {esta,meta:3,semanas:n,recorde:Math.max(n,ler('dc_serie_rec',0))}; }
const SERIE={estado(){ const s=serie(); if(s.semanas>ler('dc_serie_rec',0)) grava('dc_serie_rec',s.semanas); return s; }};

// ---------- anéis do concelho (5.6): o principal, um escondido (raro), e um da terra (conversa ou produto) ----------
function aneis(conc){ const K=new Set(ler('dc_known',[])), rs=R().filter(r=>r[4]===conc); if(!rs.length) return null;
  const top=rs.slice().sort((a,b)=>valor(b)-valor(a)).slice(0,3);
  const principal=top.some(r=>K.has(chave(r)));
  const ach=ler('dc_escondidos',{});
  const escondido=rs.some(r=>K.has(chave(r))&&(raridade(r)>=2||ach[chave(r)]));
  const terra=Object.keys((ler('dc_conversas',{})[conc])||{}).length>0;
  return {principal,escondido,terra,top:top[0],n:[principal,escondido,terra].filter(Boolean).length}; }
const ANEIS={de:aneis,svg(a){ const c=(on,r,cor)=>`<circle cx="18" cy="18" r="${r}" fill="none" stroke="${cor}" stroke-opacity="${on?1:.22}" stroke-width="4"/>`;
  return `<svg width="36" height="36" viewBox="0 0 36 36" aria-label="${a.n} de 3 anéis" role="img">${c(a.principal,15,'#b4532a')}${c(a.escondido,10,'#7b4fa0')}${c(a.terra,5,'#3f8a4f')}</svg>`; }};

window.MEU={SERIE,ANEIS,esquema,RARIDADE,ESCONDIDOS,TITULO,FAVORITO,CONVERSA,FIM,MISSAO,linha,chave,ler,grava,dist,esc};
})();
