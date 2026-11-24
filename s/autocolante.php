<?php
// Modelo do autocolante QR para imprimir (24 nov 2026, bloco 6): 8×8 cm, 6 por folha A4.
//   s/autocolante.php?c=Q123            um sítio
//   s/autocolante.php?c=Q1.Q2.S33       vários (até 24), em folhas A4
//   &e=<peça>                           o QR abre já a legenda dessa peça vista de fora (portal, pelourinho…)
// Quem cola é a entidade que gere o sítio, no que é seu (porta, placard, entrada), nunca na pedra (ver kit/entidades.html).
require __DIR__ . '/../r/comum.php';
$cods = array_slice(array_values(array_filter(explode('.', (string)($_GET['c'] ?? '')), 'dc_codigo_ok')), 0, 24);
$e = preg_match('/^[a-z0-9-]{1,40}$/', (string)($_GET['e'] ?? '')) ? $_GET['e'] : '';
$I = [];
$fi = __DIR__ . '/../r/d/interp.json';
if (is_file($fi)) $I = (json_decode((string)file_get_contents($fi), true) ?: [])['sitios'] ?? [];
$S = [];
foreach ($cods as $c) if ($x = dc_sitio($c)) {
    $ent = '';
    foreach ($I[$c]['camadas'] ?? [] as $k) if (($k['estado'] ?? '') === 'publicado') { $ent = $k['entidade'] ?? ''; break; }
    $S[] = $x + ['ent' => $ent, 'qr' => DC_SITE . 's/' . $c . '?p=q' . ($e ? '&e=' . $e : '')];
}
header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex');
?><!doctype html>
<html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Autocolante QR · De Caminho</title>
<link href="../fontes/fontes.css" rel="stylesheet">
<style>
@page{size:A4;margin:10mm}
body{font-family:Inter,sans-serif;color:#23201b;background:#efe6d6;margin:0;padding:16px}
.aj{max-width:720px;margin:0 auto 16px;background:#fff8ea;border-radius:12px;padding:12px 16px}
.folha{display:flex;flex-wrap:wrap;gap:6mm;justify-content:center}
.au{width:80mm;height:80mm;box-sizing:border-box;border:1px dashed #0003;border-radius:6mm;background:#fff;padding:5mm;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;break-inside:avoid}
.au .top{display:flex;align-items:center;gap:2mm;font:600 4.2mm Fraunces,serif;color:#7a2e1f}
.au .top img{width:7mm;height:7mm}
.au .qr{width:40mm;height:40mm}.au .qr canvas,.au .qr img{width:40mm!important;height:40mm!important}
.au .f{font:600 3.8mm Inter,sans-serif;line-height:1.2}.au .n{font-size:3mm;opacity:.8;line-height:1.2}.au .u{font-size:2.6mm;opacity:.7}
@media print{body{background:#fff;padding:0}.aj{display:none}.au{border-color:#0002}}
</style></head><body>
<div class="aj">
<b>Autocolante QR do De Caminho</b> · <?= count($S) ?> sítio(s). Imprima em papel autocolante (ou em cartão para plastificar) com a opção «tamanho real».
<br><small>Quem cola é quem gere o sítio, no que é seu: porta, placard, banco, entrada. Nunca na pedra. Num imóvel classificado ou na sua zona de proteção, afixar no próprio edifício pode precisar de autorização do Património Cultural, I.P. (Lei 107/2001).</small>
<br><button onclick="print()">Imprimir</button> <a href="../kit/">Kit completo</a>
</div>
<div class="folha">
<?php foreach ($S as $x): ?>
<div class="au">
  <div class="top"><img src="../marca/simbolo.svg" alt="">De Caminho</div>
  <div class="qr" data-qr="<?= dc_e($x['qr']) ?>"></div>
  <div><div class="f">Aponte e ouça a história deste sítio</div>
  <div class="n"><?= dc_e(dc_curto($x['nome'], 60)) ?><?= $x['ent'] ? '<br>Com ' . dc_e($x['ent']) : '' ?></div>
  <div class="u">decaminho.pt/s/<?= dc_e($x['c']) ?></div></div>
</div>
<?php endforeach; ?>
</div>
<?php if (!$S): ?><p class="aj">Nenhum sítio. Use <code>?c=</code> com o código do sítio (Q… da Wikidata ou S… do SIPA), ou escolha no <a href="../kit/">kit</a>.</p><?php endif; ?>
<script src="../lib/qrcode.min.js"></script>
<script>document.querySelectorAll('[data-qr]').forEach(function(el){ new QRCode(el,{text:el.dataset.qr,width:320,height:320,colorDark:'#23201b',colorLight:'#ffffff',correctLevel:QRCode.CorrectLevel.M}); el.title=''; });</script>
</body></html>
