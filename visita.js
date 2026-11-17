// De Caminho: «Palavras do caminho» e «A minha visita» (16 nov 2026). Tudo fica só neste aparelho, sem servidor:
// - palavras que já conheces e onde as viste (localStorage dc_palavras: {id: [[chave do local, nome, data], …]});
// - notas da visita por monumento (dc_visita: {chave: {n: texto, t: data, nome}});
// - cartas dos santos ganhas (dc_santos: {id: {t, k, nome}}) e esquemas completos (dc_esquemas: {id: data});
// - fotografias numa base IndexedDB do navegador («decaminho», loja «fotos»), presas ao local e, se quiseres, a uma palavra;
//   desde 17 nov 2026 uma fotografia pode levar os números de um esquema «Ler um monumento» por cima (campo m: {e, pts});
// - números marcados por ti nas fotografias dos monumentos do site (dc_marcas: {'img:ficheiro': {e, pts, t}}) e
//   esquemas em que acertaste tudo no jogo «Onde está?» (dc_lerq: {id: data}).
// Usado pelo index.html e pela página palavras/. A chave do local é «lat,lon», como no resto do site.
(function(){
  const LS = {
    ler(k, d){ try{ const v = JSON.parse(localStorage.getItem(k) || 'null'); return v == null ? d : v; }catch(e){ return d; } },
    pôr(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); return true; }catch(e){ return false; } }
  };
  const hoje = () => new Date().toISOString().slice(0, 10);
  let dbp = null;
  function db(){
    if(dbp) return dbp;
    dbp = new Promise((ok, mal) => {
      if(!('indexedDB' in window)) return mal(new Error('sem IndexedDB'));
      const r = indexedDB.open('decaminho', 1);
      r.onupgradeneeded = () => { const s = r.result.createObjectStore('fotos', {keyPath: 'id', autoIncrement: true}); s.createIndex('k', 'k'); s.createIndex('p', 'p'); };
      r.onsuccess = () => ok(r.result); r.onerror = () => mal(r.error);
    });
    return dbp;
  }
  const loja = async (modo) => (await db()).transaction('fotos', modo).objectStore('fotos');
  const pedido = r => new Promise((ok, mal) => { r.onsuccess = () => ok(r.result); r.onerror = () => mal(r.error); });
  async function reduzir(f, max = 1280){
    const u = URL.createObjectURL(f);
    try{
      const i = await new Promise((ok, mal) => { const im = new Image(); im.onload = () => ok(im); im.onerror = mal; im.src = u; });
      const k = Math.min(1, max / Math.max(i.width, i.height)), c = document.createElement('canvas');
      c.width = Math.round(i.width * k); c.height = Math.round(i.height * k); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height);
      return await new Promise(ok => c.toBlob(ok, 'image/jpeg', .82));
    } finally { URL.revokeObjectURL(u); }
  }
  const DCV = {
    hoje,
    // ---- palavras
    palavras(){ return LS.ler('dc_palavras', {}); },
    conhece(id){ return !!(DCV.palavras()[id] || []).length; },
    onde(id){ return DCV.palavras()[id] || []; },
    // junta o local à palavra (no máximo 30 locais por palavra); devolve true se a palavra era nova
    aprende(id, k, nome){
      const P = DCV.palavras(), l = P[id] || (P[id] = []), nova = !l.length;
      if(k && !l.some(x => x[0] === k)){ l.push([k, nome || '', hoje()]); if(l.length > 30) l.splice(1, l.length - 30); }
      else if(!k && nova) l.push(['', '', hoje()]);
      LS.pôr('dc_palavras', P); return nova;
    },
    // ---- notas da visita
    nota(k){ return (LS.ler('dc_visita', {})[k] || {}).n || ''; },
    guardaNota(k, nome, n){ const V = LS.ler('dc_visita', {}); if(n.trim()) V[k] = {n, t: hoje(), nome}; else delete V[k]; LS.pôr('dc_visita', V); },
    notas(){ return LS.ler('dc_visita', {}); },
    // ---- cartas dos santos e esquemas
    santos(){ return LS.ler('dc_santos', {}); },
    ganhaSanto(id, k, nome){ const S = DCV.santos(); if(S[id]) return false; S[id] = {t: hoje(), k, nome}; LS.pôr('dc_santos', S); return true; },
    esquemas(){ return LS.ler('dc_esquemas', {}); },
    completaEsquema(id){ const E = DCV.esquemas(); if(E[id]) return false; E[id] = hoje(); LS.pôr('dc_esquemas', E); return true; },
    // ---- «Ler um monumento»: números nas fotografias e acertos no «Onde está?»
    marcas(){ return LS.ler('dc_marcas', {}); },
    marca(k, e, pts){ const M = DCV.marcas(); if(pts && pts.some(Boolean)) M[k] = {e, pts, t: hoje()}; else delete M[k]; LS.pôr('dc_marcas', M); },
    acertos(){ return LS.ler('dc_lerq', {}); },
    acertou(id){ const A = DCV.acertos(); if(A[id]) return false; A[id] = hoje(); LS.pôr('dc_lerq', A); return true; },
    async marcaFoto(id, e, pts){ const s = await loja('readwrite'); const f = await pedido(s.get(id)); if(f){ f.m = {e, pts}; await pedido(s.put(f)); } },
    // ---- fotografias (IndexedDB)
    async junta(file, k, nome, p){ const b = await reduzir(file); const s = await loja('readwrite'); return pedido(s.add({k, nome: nome || '', p: p || '', t: hoje(), b})); },
    async fotos(filtro){ try{ const s = await loja('readonly'); const l = await pedido(s.getAll()); return filtro ? l.filter(filtro) : l; }catch(e){ return []; } },
    async apaga(id){ const s = await loja('readwrite'); return pedido(s.delete(id)); },
    async muda(id, p){ const s = await loja('readwrite'); const f = await pedido(s.get(id)); if(f){ f.p = p; await pedido(s.put(f)); } },
    // palavras com pelo menos uma fotografia: {id: n}
    async comFoto(){ const o = {}; for(const f of await DCV.fotos()) if(f.p) o[f.p] = (o[f.p] || 0) + 1; return o; },
    url(f){ return URL.createObjectURL(f.b); },
    // ---- cópia: um ficheiro .html que se abre em qualquer navegador (o álbum) e que também serve para repor tudo
    async exportar(titulo){
      const fs = await DCV.fotos(), dados = {decaminho: 'album', v: 1, palavras: DCV.palavras(), visita: DCV.notas(), santos: DCV.santos(), esquemas: DCV.esquemas(), marcas: DCV.marcas(), lerq: DCV.acertos(), fotos: []};
      for(const f of fs) dados.fotos.push({k: f.k, nome: f.nome, p: f.p, t: f.t, m: f.m, b: await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result); r.readAsDataURL(f.b); })});
      const esc = s => String(s || '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
      const nomeP = id => (titulo && titulo(id)) || id;
      const porLocal = {}; dados.fotos.forEach(f => (porLocal[f.nome || f.k] = porLocal[f.nome || f.k] || []).push(f));
      const corpo = Object.entries(porLocal).map(([n, l]) => `<h2>${esc(n)}</h2>${dados.visita[l[0].k] ? `<p>${esc(dados.visita[l[0].k].n)}</p>` : ''}<div class="g">${l.map(f => `<figure><img src="${f.b}" alt=""><figcaption>${esc(f.p ? nomeP(f.p) : '')} ${esc(f.t)}</figcaption></figure>`).join('')}</div>`).join('');
      const html = `<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>O meu álbum De Caminho</title><style>body{font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:0 auto;padding:16px;background:#f4efe4;color:#23201b}h1{color:#7a2e1f}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px}figure{margin:0}img{width:100%;border-radius:10px}figcaption{font-size:13px;color:#665e52}</style></head><body><h1>O meu álbum De Caminho</h1><p>${dados.fotos.length} fotografias, ${Object.keys(dados.palavras).length} palavras conhecidas, ${Object.keys(dados.santos).length} cartas de santos. Guardado a ${hoje()}. Para repor no telemóvel, abre decaminho.pt/palavras/ e escolhe «Repor álbum» com este ficheiro.</p>${corpo}<script type="application/json" id="dc-album">${JSON.stringify(dados).replace(/</g, '\\u003c')}</script></body></html>`;
      const l = document.createElement('a'); l.href = URL.createObjectURL(new Blob([html], {type: 'text/html'})); l.download = 'album-decaminho-' + hoje() + '.html';
      document.body.appendChild(l); l.click(); setTimeout(() => { URL.revokeObjectURL(l.href); l.remove(); }, 1500);
      return dados.fotos.length;
    },
    async importar(file){
      const t = await file.text(), m = t.match(/<script type="application\/json" id="dc-album">([\s\S]*?)<\/script>/);
      const j = JSON.parse(m ? m[1] : t); if(j.decaminho !== 'album') throw new Error('não é um álbum');
      const P = DCV.palavras(); for(const [id, l] of Object.entries(j.palavras || {})){ const a = P[id] || (P[id] = []); for(const x of l) if(!a.some(y => y[0] === x[0])) a.push(x); } LS.pôr('dc_palavras', P);
      LS.pôr('dc_visita', Object.assign(DCV.notas(), j.visita || {})); LS.pôr('dc_santos', Object.assign(j.santos || {}, DCV.santos())); LS.pôr('dc_esquemas', Object.assign(j.esquemas || {}, DCV.esquemas())); LS.pôr('dc_marcas', Object.assign(j.marcas || {}, DCV.marcas())); LS.pôr('dc_lerq', Object.assign(j.lerq || {}, DCV.acertos()));
      const ja = new Set((await DCV.fotos()).map(f => f.k + '|' + f.t + '|' + f.b.size));
      let n = 0; for(const f of j.fotos || []){ const b = await (await fetch(f.b)).blob(); if(ja.has(f.k + '|' + f.t + '|' + b.size)) continue; const s = await loja('readwrite'); await pedido(s.add(f.m ? {k: f.k, nome: f.nome, p: f.p, t: f.t, m: f.m, b} : {k: f.k, nome: f.nome, p: f.p, t: f.t, b})); n++; }
      return n;
    },
    // ---- enviar uma fotografia ao De Caminho (17 nov 2026: fotografias das imagens dos santos nas cartas). Sem servidor:
    // no telemóvel abre o «Partilhar» com a fotografia (escolhe-se o email); no computador descarrega-a e abre o email.
    // Só sai do aparelho quando a pessoa carrega no botão e envia.
    async enviar(id, assunto, texto){
      const f = (await DCV.fotos(x => x.id === id))[0]; if(!f) return '';
      const nome = 'decaminho-' + String(f.p || 'foto').replace(/[^\w-]/g, '') + '-' + f.t + '.jpg', fich = new File([f.b], nome, {type: 'image/jpeg'});
      const corpo = texto + '\n\nSítio: ' + (f.nome || '') + ' (' + f.k + ')\nData da fotografia: ' + f.t +
        '\nO meu nome, para o crédito da fotografia: \n\nAutorizo o De Caminho a publicar esta fotografia, tirada por mim, com a licença CC BY 4.0.';
      if(navigator.canShare && navigator.canShare({files: [fich]})){
        try{ await navigator.share({files: [fich], title: assunto, text: 'Para: estamos@decaminho.pt\n' + assunto + '\n' + corpo}); return 'partilha'; }
        catch(e){ if(e && e.name === 'AbortError') return ''; }
      }
      const a = document.createElement('a'); a.href = URL.createObjectURL(f.b); a.download = nome; document.body.appendChild(a); a.click();
      setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
      location.href = 'mailto:estamos@decaminho.pt?subject=' + encodeURIComponent(assunto) + '&body=' + encodeURIComponent(corpo + '\n\n(Junta a fotografia que foi descarregada agora: ' + nome + ')');
      return 'email';
    },
    // para a cópia do passaporte (sem as fotografias, que vão no álbum)
    copia(){ return {palavras: DCV.palavras(), visita: DCV.notas(), santos: DCV.santos(), esquemas: DCV.esquemas(), marcas: DCV.marcas(), lerq: DCV.acertos()}; },
    repoe(j){ if(!j) return; for(const [k, d] of [['dc_palavras', j.palavras], ['dc_visita', j.visita], ['dc_santos', j.santos], ['dc_esquemas', j.esquemas], ['dc_marcas', j.marcas], ['dc_lerq', j.lerq]]) if(d && typeof d === 'object') LS.pôr(k, Object.assign(d, LS.ler(k, {}))); },
    esquece(){ ['dc_palavras', 'dc_visita', 'dc_santos', 'dc_esquemas', 'dc_marcas', 'dc_lerq'].forEach(k => { try{ localStorage.removeItem(k); }catch(e){} }); }
  };
  window.DCV = DCV;
})();
