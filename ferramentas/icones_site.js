// Gera icones.js: um ícone por palavra do glossário, recortado da peça desenhada nos esquemas a cores (19 nov 2026).
// Para cada palavra, a primeira peça não vazia em ESQCOR (esqcor.js); o recorte é a caixa da peça medida no Chromium.
// Correr depois de ferramentas/esquemas_cor.py:  node ferramentas/icones_site.js   (precisa do Playwright)
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const raiz = path.resolve(__dirname, '..');
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  await p.setContent('<!doctype html><svg id="s" xmlns="http://www.w3.org/2000/svg"></svg>');
  await p.addScriptTag({ content: fs.readFileSync(path.join(raiz, 'esqcor.js'), 'utf8') + ';window.ESQCOR=ESQCOR;' });
  const r = await p.evaluate(() => {
    const out = {}, s = document.getElementById('s');
    // primeiro os esquemas onde a peça é mais pequena em relação ao desenho (vê-se melhor sozinha): escolhe-se a de maior área relativa
    for (const q of Object.keys(ESQCOR)) { const C = ESQCOR[q], vb = C.v.split(' ').map(Number), A = vb[2] * vb[3];
      for (const id of Object.keys(C.p)) { if (!C.p[id]) continue; s.innerHTML = C.p[id]; let bb; try { bb = s.getBBox(); } catch (e) { continue; }
        if (bb.width < 2 && bb.height < 2) continue; const rel = bb.width * bb.height / A;
        if (!out[id] || (rel > out[id][5] && out[id][5] < .5)) out[id] = [q, +bb.x.toFixed(1), +bb.y.toFixed(1), +bb.width.toFixed(1), +bb.height.toFixed(1), rel]; } }
    for (const k in out) out[k].length = 5; return out; });
  await b.close();
  const n = Object.keys(r).length;
  fs.writeFileSync(path.join(raiz, 'icones.js'), '// Ícones das palavras do glossário, recortados das peças dos esquemas a cores (esqcor.js). Gerado por ferramentas/icones_site.js: não editar à mão. CC BY 4.0.\nconst ICONES = ' + JSON.stringify(r) + ';\n');
  console.log('icones.js:', n, 'palavras com ícone');
})();
