#!/usr/bin/env node
// Prepara os textos das histórias curtas (contos.js) para gravar com a voz Raquel (19 nov 2026).
// Cada gravação diz o nome do monumento, o título e a história, já normalizada pelas regras do voz.js
// (romanos, abreviaturas, datas, pontuação), com um parágrafo de cada vez para a voz respirar entre eles.
//     node ferramentas/voz_contos_textos.js saida.json
// Depois, no portátil: python voz_microsoft.py saida.json voz-contos  (ramo dados/voz-contos)
// e, de volta ao site: python3 ferramentas/audio_importar.py pasta_com_mp3 --contos
const fs = require('fs'), path = require('path'), vm = require('vm');
const raiz = path.join(__dirname, '..');
const ctx = {window: {}, console}; vm.createContext(ctx);
for (const f of ['voz.js', 'locais.js', 'porque.js', 'contos.js'])
  vm.runInContext(fs.readFileSync(path.join(raiz, f), 'utf8').replace(/^const (RAW|PORQUE|CONTOS) =/m, 'var $1 ='), ctx);
const Voz = ctx.window.Voz, nomes = {};
for (const r of ctx.RAW.d) if (r[8] && !nomes[r[8]]) nomes[r[8]] = r[0];
const nomeDe = q => { let n = (ctx.PORQUE.n && ctx.PORQUE.n[q]) || nomes[q] || '';
  n = n.split(/\s+\/\s+|\s*\(|,\s/)[0].trim(); return n.length > 60 ? '' : n; };
const out = [];
for (const [k, c] of Object.entries(ctx.CONTOS)) {
  const q = k.split('|')[0], n = nomeDe(q);
  const ps = [n ? n + '.' : '', c[0] + '.', ...c[1].split(/\n\s*\n/)].filter(Boolean).map(p => Voz.normalizar(p));
  out.push({qid: k.replace(/[^\w-]/g, '_'), texto: ps.join('\n\n')});
}
fs.writeFileSync(process.argv[2] || 'voz-contos.json', JSON.stringify(out, null, 0));
console.log(out.length, 'histórias para gravar;', Math.round(out.reduce((a, t) => a + t.texto.length, 0) / 1000), 'mil caracteres');
