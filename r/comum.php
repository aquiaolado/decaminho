<?php
// Peças comuns das páginas leves r/ (roteiros partilhados) e s/ (o sítio do autocolante QR). 24 nov 2026.
// Não guardam nada de quem abre: só leem os dados gerados por ferramentas/roteiros_site.py (r/d/NN.json).
const DC_SITE = 'https://decaminho.pt/';

function dc_codigo_ok($c) { return is_string($c) && preg_match('/^(Q\d{1,12}|S\d{1,8})$/', $c); }

function dc_sitio($c) {
    static $cache = [];
    if (!dc_codigo_ok($c)) return null;
    $k = str_pad(substr($c, -2), 2, '0', STR_PAD_LEFT);
    if (!isset($cache[$k])) {
        $f = __DIR__ . "/d/$k.json";
        $cache[$k] = is_file($f) ? (json_decode((string)file_get_contents($f), true) ?: []) : [];
    }
    $r = $cache[$k][$c] ?? null;
    if (!$r) return null;
    return ['c' => $c, 'nome' => $r[0], 'conc' => $r[1], 'lat' => (float)$r[2], 'lon' => (float)$r[3], 'img' => $r[4], 'url' => $r[5], 'pq' => $r[6], 'classif' => $r[7]];
}

function dc_foto($img, $w) {
    return $img === '' ? '' : 'https://commons.wikimedia.org/wiki/Special:FilePath/' . rawurlencode(str_replace(' ', '_', $img)) . '?width=' . (int)$w;
}

function dc_slug($s) {
    $s = mb_strtolower((string)$s, 'UTF-8');
    $s = strtr($s, ['á'=>'a','à'=>'a','â'=>'a','ã'=>'a','ä'=>'a','é'=>'e','è'=>'e','ê'=>'e','ë'=>'e','í'=>'i','ì'=>'i','î'=>'i','ï'=>'i','ó'=>'o','ò'=>'o','ô'=>'o','õ'=>'o','ö'=>'o','ú'=>'u','ù'=>'u','û'=>'u','ü'=>'u','ç'=>'c','ñ'=>'n']);
    return trim(preg_replace('/[^a-z0-9]+/', '-', $s), '-');
}

function dc_e($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_HTML5, 'UTF-8'); }

function dc_curto($s, $n) {
    $s = trim(preg_replace('/\s+/u', ' ', (string)$s));
    if (mb_strlen($s) <= $n) return $s;
    return preg_replace('/\s+\S*$/u', '', mb_substr($s, 0, $n - 1)) . '…';
}

// cabeçalho comum: $pre é o caminho até à raiz (../ ou ../../), $img a imagem de pré-visualização (WhatsApp, etc.)
function dc_cabeca($pre, $titulo, $desc, $url, $img, $extra = '') {
    header('Content-Type: text/html; charset=utf-8');
    header('X-Robots-Tag: noindex');
    $t = dc_e($titulo); $d = dc_e($desc);
    $img = $img ?: DC_SITE . 'marca/partilha.png';
    echo <<<H
<!doctype html>
<html lang="pt-PT">
<head>
<meta name="robots" content="noindex">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#7a2e1f">
<title>$t · De Caminho</title>
<meta name="description" content="$d">
<meta property="og:title" content="$t"><meta property="og:description" content="$d"><meta property="og:locale" content="pt_PT">
<meta property="og:type" content="website"><meta property="og:site_name" content="De Caminho"><meta property="og:url" content="{$url}"><meta property="og:image" content="{$img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{$pre}marca/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{$pre}marca/icone-180.png">
<link rel="manifest" href="{$pre}manifest.webmanifest">
<link href="{$pre}fontes/fontes.css" rel="stylesheet">
<link rel="stylesheet" href="{$pre}paginas.css">
<style>
.rl{list-style:none;padding:0;margin:0}.rl li{display:flex;gap:12px;align-items:flex-start;padding:12px 0;border-bottom:1px solid #0001}
.rl img,.rl .ph{width:84px;height:84px;object-fit:cover;border-radius:10px;flex:none;background:#e8dcc6}
.rl .n{font-weight:600}.rl .num{display:inline-block;min-width:1.6em;height:1.6em;line-height:1.6em;text-align:center;border-radius:50%;background:#7a2e1f;color:#fff;font-size:.8em;margin-right:6px}
.rhero{width:100%;height:auto;border-radius:14px;display:block;margin:8px 0}
.rbig{display:block;text-align:center;font-size:1.1em;padding:14px;margin:14px 0}
.camada{border-left:4px solid #7a2e1f;padding:4px 0 4px 14px;margin:18px 0}.camada h3{margin:0 0 6px}.camada .assina{font-size:.85em;opacity:.75}
.peca{background:#fff8ea;border-radius:12px;padding:10px 14px;margin:10px 0}
</style>
$extra
</head>
<body>
<header>
  <a class="brand" href="{$pre}">
    <img src="{$pre}marca/simbolo.svg" width="34" height="34" alt="">
    <div><h1>De Caminho</h1><small>Aproveita cada ida.</small></div>
  </a>
  <nav><a class="casa" href="{$pre}">Mapa</a><a href="{$pre}terras/">Terras</a><a href="{$pre}a-pe/">A pé</a><a href="{$pre}series/">Séries</a><a href="{$pre}sobre/">Sobre</a></nav>
</header>
<main>

H;
}

function dc_pe($pre) {
    echo <<<H

</main>
<footer>Dados: Património Cultural, I.P. (SIPA, Atlas do Património, CC BY-NC 4.0), Wikidata (CC0), Wikimedia Commons. · <a href="{$pre}privacidade/">Privacidade</a></footer>
<script src="{$pre}marca/lema.js"></script>
</body>
</html>
H;
}
