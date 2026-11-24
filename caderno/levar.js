// Levar o caderno para outro aparelho (24 nov 2026, estratégia de crescimento, bloco 9, proposta R7), sem contas.
// Junta o que está guardado neste aparelho (as chaves dc_* do localStorage, menos as fotografias e as preferências do aparelho),
// comprime e põe tudo numa ligação caderno/#levar=… Mostra-a em QR (se couber) para ler com o outro telemóvel, ou para
// copiar e mandar a ti próprio. Ao abrir a ligação, o outro aparelho JUNTA ao que já tem (nunca apaga nada).
// Os dados vão no endereço depois do #, que o navegador nunca manda ao servidor.
(function(){
const $=id=>document.getElementById(id);
const FORA=/^dc_(fotos|app_|caderno_parte|perfil|cache|tema|voz|ultima|instalar|mostrar|contar|nao_contar|levar)/;
function recolher(){ const o={};
  for(let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if(!/^dc_/.test(k)||FORA.test(k)) continue;
    const v=localStorage.getItem(k); if(!v||v.length>400000) continue; try{ o[k]=JSON.parse(v); }catch(e){ o[k]=v; } }
  return o; }
const b64=u8=>{ let s=''; for(let i=0;i<u8.length;i+=8192) s+=String.fromCharCode.apply(null,u8.subarray(i,i+8192)); return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''); };
const unb64=s=>{ s=s.replace(/-/g,'+').replace(/_/g,'/'); const b=atob(s), u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; };
async function comprimir(txt){
  if(typeof CompressionStream==='undefined') return 'j'+b64(new TextEncoder().encode(txt));
  const s=new Blob([txt]).stream().pipeThrough(new CompressionStream('deflate-raw'));
  return 'z'+b64(new Uint8Array(await new Response(s).arrayBuffer())); }
async function descomprimir(t){
  const u=unb64(t.slice(1)); if(t[0]==='j') return new TextDecoder().decode(u);
  const s=new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
  return await new Response(s).text(); }
// juntar: listas unem-se (sem repetir), objetos juntam as chaves (o que já existe aqui fica), números fica o maior
function juntar(a,b){
  if(a==null) return b; if(b==null) return a;
  if(Array.isArray(a)&&Array.isArray(b)){ const vis=new Set(a.map(x=>JSON.stringify(x))), out=a.slice();
    for(const x of b){ const k=JSON.stringify(x); if(!vis.has(k)){ vis.add(k); out.push(x); } } return out; }
  if(typeof a==='object'&&typeof b==='object'&&!Array.isArray(a)&&!Array.isArray(b)){ const o=Object.assign({},a);
    for(const [k,v] of Object.entries(b)) o[k]=k in a?juntar(a[k],v):v; return o; }
  if(typeof a==='number'&&typeof b==='number') return Math.max(a,b);
  return a; }
async function receber(t){
  const j=JSON.parse(await descomprimir(t)); if(!j||j.dc!==1||typeof j.d!=='object') throw new Error('não é um caderno');
  let n=0; for(const [k,v] of Object.entries(j.d)){ if(!/^dc_/.test(k)||FORA.test(k)) continue;
    let antes=null; try{ antes=JSON.parse(localStorage.getItem(k)); }catch(e){ antes=localStorage.getItem(k); }
    const novo=juntar(antes,v); localStorage.setItem(k,typeof novo==='string'?novo:JSON.stringify(novo)); n++; }
  return n; }
async function ligacao(){ const d=recolher(); return {n:Object.keys(d).length,u:'https://decaminho.pt/caderno/#levar='+await comprimir(JSON.stringify({dc:1,t:new Date().toISOString().slice(0,10),d}))}; }

function ui(){ const box=$('clevar'); if(!box) return;
  box.innerHTML=`<h3 class="cad-h">Levar o caderno para outro aparelho</h3>
    <p class="note">Do telemóvel para o PC ou ao contrário, sem contas: o que viste, os selos, o «Quero ver» e o que guardaste vão numa ligação. O outro aparelho junta ao que já tem e não apaga nada. As fotografias ficam (usa «Guardar cópia» no passaporte).</p>
    <p><button type="button" class="cad-b2 cad-lv" id="clvb">Fazer a ligação</button></p><div id="clvo" aria-live="polite"></div>`;
  $('clvb').onclick=async()=>{ const o=$('clvo'); o.innerHTML='<p class="note">A preparar…</p>';
    try{ const {n,u}=await ligacao();
      if(!n){ o.innerHTML='<p class="note">Ainda não há nada guardado neste aparelho para levar.</p>'; return; }
      o.innerHTML=`${u.length<2200?'<div id="clvq" class="cad-qr"></div><p class="note">Abre a câmara do outro aparelho e aponta para o código.</p>':'<p class="note">O teu caderno já é grande demais para um código QR: manda a ligação a ti próprio (mensagem ou email) e abre-a no outro aparelho.</p>'}
        <p><button type="button" class="cad-b2 cad-lv" id="clvc">Copiar a ligação</button> <button type="button" class="cad-b2 cad-lv" id="clvs">Mandar a mim</button></p><p class="note" id="clvm"></p>`;
      if(u.length<2200){ const pq=()=>{ try{ new QRCode($('clvq'),{text:u,width:240,height:240,colorDark:'#23201b',colorLight:'#ffffff',correctLevel:QRCode.CorrectLevel.L}); }catch(e){ $('clvq').textContent=''; } };
        if(window.QRCode) pq(); else { const s=document.createElement('script'); s.src='../lib/qrcode.min.js'; s.onload=pq; document.body.appendChild(s); } }
      $('clvc').onclick=async()=>{ try{ await navigator.clipboard.writeText(u); $('clvm').textContent='Copiada. Cola-a numa mensagem para ti e abre-a no outro aparelho.'; }catch(e){ $('clvm').textContent=u; } };
      $('clvs').onclick=async()=>{ try{ if(navigator.share){ await navigator.share({title:'O meu caderno do De Caminho',url:u}); return; } }catch(e){ if(e&&e.name==='AbortError') return; } location.href='mailto:?subject='+encodeURIComponent('O meu caderno do De Caminho')+'&body='+encodeURIComponent(u); };
    }catch(e){ o.innerHTML='<p class="note">Não consegui preparar a ligação neste navegador.</p>'; } }; }

async function chegada(){ const h=location.hash; if(!/^#levar=/.test(h)) return false;
  const t=h.slice(7); history.replaceState(null,'',location.pathname+'#diario');
  let msg; try{ const n=await receber(t); msg=`Pronto: juntámos o caderno do outro aparelho a este (${n} ${n===1?'parte':'partes'}). Nada do que já tinhas foi apagado.`; }
  catch(e){ msg='Esta ligação não abriu: pode ter ficado cortada ao copiar. Faz outra no aparelho de origem.'; }
  sessionStorage.setItem('dc_levar_msg',msg); location.reload(); return true; }

addEventListener('hashchange',()=>{ if(/^#levar=/.test(location.hash)) chegada(); });
window.DCLEVAR={recolher,juntar,comprimir,descomprimir,receber,ligacao,chegada,ui};
})();
