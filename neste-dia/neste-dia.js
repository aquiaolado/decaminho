// «Neste dia» (26 nov 2026): datas da História de Portugal ligadas às terras e aos monumentos (datas.js, ferramentas/datas_site.py).
// Funciona em viagem (o que aconteceu onde vais passar) e em casa (o dia de hoje, a tua terra e o jogo «Antes ou depois?»).
(function(){
const $=id=>document.getElementById(id), esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
if(typeof DATAS==='undefined'){ $('tit').textContent='Não foi possível carregar as datas.'; return; }
const MES=['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'];
const F=DATAS.f.map((x,i)=>({i,ano:x[0],dia:x[1],t:x[2],c:x[3],l:x[4],ano2:x[5]}));
const anoTxt=f=>(f.ano<0?(-f.ano)+' a.C.':String(f.ano))+(f.ano2?'–'+f.ano2:'');
const porDia={}; F.forEach(f=>{ if(f.dia)(porDia[f.dia]=porDia[f.dia]||[]).push(f); });
Object.values(porDia).forEach(l=>l.sort((a,b)=>a.ano-b.ano));
const chips=f=>{ const a=[];
  f.l.forEach(j=>{ const l=DATAS.l[j]; if(l&&l[2]) a.push(`<a href="../${esc(l[2])}">🏛 ${esc(l[1])}</a>`); });
  f.c.forEach(j=>{ const c=DATAS.c[j]; if(c) a.push(c[1]?`<a href="../terras/${esc(c[1])}/">📍 ${esc(c[0])}</a>`:`<a href="#terra=${encodeURIComponent(c[0])}">📍 ${esc(c[0])}</a>`); });
  return a.length?`<div class="nd-ch">${a.join('')}</div>`:''; };
const linha=(f,comDia)=>`<li><span class="nd-ano">${esc(anoTxt(f))}</span><div>${comDia&&f.dia?`<small class="note">${+f.dia.slice(3)} de ${MES[+f.dia.slice(0,2)-1]}</small><br>`:''}${esc(f.t)}${chips(f)}</div></li>`;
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
  falados=l; $('ouvir').hidden=!(window.Voz&&Voz.disponivel&&l.length);
  $('esc').value='2000-'+k;
  try{ history.replaceState(null,'','#dia='+k); }catch(e){}
}
const mudar=n=>{ atual.setDate(atual.getDate()+n); if(atual.getFullYear()!==2000) atual.setFullYear(2000); mostrarDia(); };
$('ant').onclick=()=>mudar(-1); $('seg').onclick=()=>mudar(1);
$('hj').onclick=()=>{ atual=new Date(2000,new Date().getMonth(),new Date().getDate()); mostrarDia(); };
$('esc').onchange=()=>{ const v=$('esc').value; if(!v) return; const [,m,d]=v.split('-').map(Number); atual=new Date(2000,m-1,d); mostrarDia(); };
$('ouvir').onclick=()=>{ if(!window.Voz) return; if(Voz.aFalar&&Voz.aFalar()){ Voz.calar(); $('ouvir').textContent='▶ Ouvir este dia'; return; }
  const txt=$('tit').textContent+'. '+falados.map(f=>'Em '+(f.ano<0?(-f.ano)+' antes de Cristo':f.ano)+'. '+f.t).join(' ');
  $('ouvir').textContent='■ Parar'; Voz.falar(txt,{aoAcabar:()=>{ $('ouvir').textContent='▶ Ouvir este dia'; }}); };
// Na tua terra
const cont={}; F.forEach(f=>f.c.forEach(j=>cont[j]=(cont[j]||0)+1));
const ordem=DATAS.c.map((c,j)=>j).filter(j=>cont[j]).sort((a,b)=>DATAS.c[a][0].localeCompare(DATAS.c[b][0],'pt'));
$('tsel').innerHTML='<option value="">Escolhe o concelho…</option>'+ordem.map(j=>`<option value="${j}">${esc(DATAS.c[j][0])} (${cont[j]})</option>`).join('');
function mostrarTerra(j){ if(j===''||j==null){ $('tlista').innerHTML=''; return; }
  const l=F.filter(f=>f.c.includes(+j)).sort((a,b)=>a.ano-b.ano||(a.dia||'').localeCompare(b.dia||''));
  $('tlista').innerHTML=l.map(f=>linha(f,true)).join('');
  try{ localStorage.setItem('dc-nd-terra',j); }catch(e){} }
$('tsel').onchange=()=>mostrarTerra($('tsel').value);
// Antes ou depois?
let ronda=0, certas=0;
const sorte=n=>Math.floor(Math.random()*n);
function jogada(){
  let a,b,t=0; do{ a=F[sorte(F.length)]; b=F[sorte(F.length)]; t++; }while(t<200&&(a===b||Math.abs(a.ano-b.ano)<8||a.ano<0||b.ano<0));
  const ops=[a,b]; $('jmsg').textContent=''; $('jout').hidden=true;
  $('jinfo').textContent='Ronda '+(ronda+1)+' de 10'+(ronda?' · '+certas+' certas':'');
  $('jops').innerHTML=ops.map((f,k)=>`<button type="button" class="op" data-k="${k}">${esc(f.t)}</button>`).join('');
  $('jops').querySelectorAll('.op').forEach(bt=>bt.onclick=()=>{
    const k=+bt.dataset.k, primeiro=ops[0].ano<=ops[1].ano?0:1, ok=k===primeiro; ronda++; if(ok) certas++;
    $('jops').querySelectorAll('.op').forEach((x,i)=>{ x.disabled=true; x.innerHTML=`<b>${esc(anoTxt(ops[i]))}</b> · ${esc(ops[i].t)}`; if(i===primeiro) x.classList.add('ok'); });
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
let tj=null; if(m){ const v=m[1].toLowerCase(); tj=DATAS.c.findIndex(c=>c[1]===v||c[0].toLowerCase()===v); if(tj<0) tj=null; }
if(tj==null){ try{ const s=localStorage.getItem('dc-nd-terra'); if(s!==null&&DATAS.c[+s]) tj=+s; }catch(e){} }
if(tj!=null){ $('tsel').value=String(tj); mostrarTerra(tj); if(m) setTimeout(()=>$('terra').scrollIntoView(),50); }
window.addEventListener('hashchange',()=>{ const x=decodeURIComponent(location.hash.slice(1)).match(/^terra=(.+)$/); if(x){ const v=x[1].toLowerCase(), j=DATAS.c.findIndex(c=>c[1]===v||c[0].toLowerCase()===v); if(j>=0){ $('tsel').value=String(j); mostrarTerra(j); $('terra').scrollIntoView(); } } });
})();
