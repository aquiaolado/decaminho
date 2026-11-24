#!/usr/bin/env python3
"""«Este fim de semana» (24 nov 2026, estratégia de crescimento, R1).

Lê as feiras, mercados e festas da base comum (comum/eventos_asfeiras.json, sem marca no site) e grava
fim-de-semana/eventos.json, compacto. A página fim-de-semana/ calcula no aparelho o que acontece no próximo
fim de semana na terra escolhida e à volta (nada é pedido a nenhum servidor; a posição, se usada, fica no aparelho).

    python3 ferramentas/fimdesemana_site.py ../asfeiras

Correr de novo quando a base comum de eventos mudar (a página não precisa de ser refeita todas as semanas).
"""
import json, sys, datetime
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
base = Path(sys.argv[1] if len(sys.argv) > 1 else '../asfeiras')
D = json.loads((base / 'comum' / 'eventos_asfeiras.json').read_text(encoding='utf-8'))['eventos']
hoje = datetime.date.today().isoformat()
out = []
for x in D:
    if x.get('estado') == 'incerto' or x.get('lat') is None: continue
    r = x.get('regra') or {}
    dt = sorted(d for d in (r.get('dt') or []) if d >= hoje)[:6]
    w = r.get('w'); w = [i for i in (w if isinstance(w, list) else []) if isinstance(i, int)]
    if x.get('natureza') == 'anual': r = {**r, 'd': []}  # anuais só pelas datas certas (as regras de dias sem mês repetiam-nas todas as semanas)
    if not dt and not r.get('d'): continue
    out.append([x['nome'].strip(), 'f' if x.get('grupo') == 'feiras' else 'F', x.get('concelho') or '', round(x['lat'], 4), round(x['lon'], 4),
                r.get('d') or [], w, r.get('m') or [], dt, 1 if x.get('estado') == 'confirmado' else 0, (x.get('horario') or '')[:60], (x.get('local') or '').strip()[:60]])
(raiz / 'fim-de-semana').mkdir(exist_ok=True)
(raiz / 'fim-de-semana' / 'eventos.json').write_text(json.dumps({'data': hoje, 'campos': ['nome', 'grupo', 'concelho', 'lat', 'lon', 'dias', 'semanas', 'meses', 'datas', 'confirmado', 'horario', 'local'], 'e': out},
                                                               ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'Este fim de semana: {len(out)} feiras, mercados e festas com lugar no mapa.')

# a página (gerada com o mesmo molde das outras páginas)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paginas_site import pagina
JS = r'''<label class="note" for="fsc">A tua terra</label>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 10px"><select id="fsc" style="flex:1;min-width:200px;font:inherit;padding:10px;border-radius:10px;border:1px solid var(--line)"></select>
<button type="button" class="btn" id="fsg">Usar onde estou</button></div>
<p class="note" id="fsq"></p><div id="fsr"></div>
<script src="../concelhos.js"></script>
<script>
(function(){
  const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const C=CONCELHOS.c.map(c=>({n:c[0],lat:c[2],lon:c[3]})).sort((a,b)=>a.n.localeCompare(b.n,'pt'));
  const R=6371, rad=x=>x*Math.PI/180, dist=(a,b,c,d)=>{const x=rad(c-a),y=rad(d-b),h=Math.sin(x/2)**2+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2;return 2*R*Math.asin(Math.sqrt(h));};
  // o fim de semana: sexta a domingo; ao sábado e ao domingo, o que está a decorrer
  const hoje=new Date(); hoje.setHours(12,0,0,0); const dw=hoje.getDay(), ini=new Date(hoje);
  ini.setDate(hoje.getDate()+(dw===0?-2:dw===6?-1:5-dw)); const dias=[0,1,2].map(i=>{const d=new Date(ini); d.setDate(ini.getDate()+i); return d;});
  const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  const NOME=['domingo','segunda','terça','quarta','quinta','sexta','sábado'];
  const acontece=(e,d)=>{ if(e[8].includes(iso(d))) return true; if(!e[5].length) return false;
    if(!e[5].includes(d.getDay())) return false; if(e[7].length&&!e[7].includes(d.getMonth()+1)) return false;
    if(e[6].length){ const s=Math.ceil(d.getDate()/7), ult=d.getDate()+7>new Date(d.getFullYear(),d.getMonth()+1,0).getDate(); if(!e[6].includes(s)&&!(ult&&e[6].includes(-1))) return false; } return true; };
  let E=null; const sel=$('fsc');
  sel.innerHTML='<option value="">Escolhe o concelho…</option>'+C.map(c=>`<option>${esc(c.n)}</option>`).join('');
  function mostra(lat,lon,nome){
    if(!E) return; const raio=25, L=[];
    for(const e of E){ const d=dist(lat,lon,e[3],e[4]); if(d>raio) continue; const q=dias.filter(x=>acontece(e,x)); if(q.length) L.push({e,d,q}); }
    L.sort((a,b)=>a.q[0]-b.q[0]||a.d-b.d);
    $('fsq').textContent=`De ${dias[0].getDate()} a ${dias[2].getDate()} de ${dias[2].toLocaleDateString('pt-PT',{month:'long'})}, até ${raio} km de ${nome}.`;
    $('fsr').innerHTML=L.length?'<ul class="ml">'+L.slice(0,60).map(o=>`<li><b>${esc(o.e[0])}</b> <span class="note">· ${o.e[1]==='f'?'feira ou mercado':'festa'} · ${esc(o.e[2])}${o.d>1?' · a '+Math.round(o.d)+' km':''} · ${o.q.map(x=>NOME[x.getDay()]).join(', ')}${o.e[10]?' · '+esc(o.e[10]):''}${o.e[9]?'':' · a confirmar'}</span> <a href="../#ver=${o.e[3]},${o.e[4]}">mapa e o que ver perto</a></li>`).join('')+'</ul>'
      :`<p>Não sabemos de feiras nem festas este fim de semana perto de ${esc(nome)}. Que tal <a href="../#pe=${encodeURIComponent(nome)};120">um passeio a pé</a> ou <a href="../#sabado">o teu sábado em 3 toques</a>?</p>`;
    if(sel.value){ const sl=sel.value.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''); $('fsr').insertAdjacentHTML('beforeend',`<p class="note">📅 <a href="webcal://decaminho.pt/feeds/concelho/${sl}.ics">Pôr as feiras de ${esc(sel.value)} no calendário do telemóvel</a> (fica sempre atualizado) · <a href="../feeds/">mais formas de subscrever</a></p>`); } // bloco 10 (24 nov 2026)
    try{ localStorage.setItem('dc_fds',nome); }catch(x){}
    if(location.hash!=='#'+encodeURIComponent(nome)) history.replaceState(null,'','#'+encodeURIComponent(nome));
  }
  const porNome=n=>{ const c=C.find(x=>x.n===n); if(c){ sel.value=c.n; mostra(c.lat,c.lon,c.n); } };
  sel.onchange=()=>porNome(sel.value);
  $('fsg').onclick=()=>{ if(!navigator.geolocation) return; $('fsq').textContent='A procurar onde estás (fica só neste aparelho)…';
    navigator.geolocation.getCurrentPosition(p=>{ const {latitude:a,longitude:b}=p.coords; const c=C.reduce((m,x)=>dist(a,b,x.lat,x.lon)<dist(a,b,m.lat,m.lon)?x:m); sel.value=c.n; mostra(a,b,'onde estás'); },()=>{$('fsq').textContent='Não foi possível saber onde estás. Escolhe o concelho.';}); };
  fetch('eventos.json').then(r=>r.json()).then(j=>{ E=j.e; let n=decodeURIComponent(location.hash.slice(1)); if(!n){ try{ n=localStorage.getItem('dc_fds')||''; }catch(x){} } if(n) porNome(n); });
})();
</script>'''
corpo = ('<h2>Este fim de semana</h2><p class="lead">Feiras, mercados e festas de sexta a domingo perto da tua terra, e o que ver no caminho. '
         'Esta página guarda a tua escolha só neste aparelho.</p>' + JS)
(raiz / 'fim-de-semana' / 'index.html').write_text(pagina('../', 'Este fim de semana: feiras, mercados e festas perto de ti',
    'Que feiras, mercados e festas há este fim de semana perto da tua terra, e o que ver no caminho.', corpo, 'fim-de-semana/',
    migalhas=[('Este fim de semana', 'fim-de-semana/')]), encoding='utf-8')
