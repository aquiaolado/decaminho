<?php
// Salas ao vivo do jogo «Consegues?» (26 nov 2026, pedido do Paulo): dois telemóveis, turmas, guias e grupos.
// Sem custos: corre no alojamento que já existe. Não guarda IP, posição, nem nada do navegador.
// Uma sala é um ficheiro de texto com: código de 4 letras, semente das perguntas, configuração, alcunhas,
// a pergunta em que vão e as respostas (números). Apaga-se sozinha ao fim de 3 horas.
//
//   POST a=criar      cfg={...}                         -> {s:"ABCD", h:"chave do anfitrião", v}
//   POST a=entrar     s=ABCD  n=alcunha                 -> {id, v}
//   GET  a=ver        s=ABCD  v=versão que já tenho      -> estado (ou 204 se nada mudou)
//   POST a=responder  s=ABCD  id  q=n.º da pergunta  r=resposta (número)
//   POST a=mandar     s=ABCD  h=chave  q=n.º  rev=0|1  fim=0|1   (só o anfitrião)
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

$DIR = sys_get_temp_dir() . '/dc_consegues_salas';
if (!is_dir($DIR)) @mkdir($DIR, 0700, true);
const VIDA = 10800;           // 3 horas
const MAX_JOG = 80;
const MAX_SALAS = 300;
const LETRAS = 'ABCDEFGHJKLMNPQRSTUVWXYZ';

function sair($cod, $obj = null) { http_response_code($cod); if ($obj !== null) echo json_encode($obj, JSON_UNESCAPED_UNICODE); exit; }
function arg($k, $def = '') { return isset($_POST[$k]) ? $_POST[$k] : (isset($_GET[$k]) ? $_GET[$k] : $def); }
function codigo_ok($s) { return is_string($s) && preg_match('/^[A-Z]{4}$/', $s); }
function caminho($s) { global $DIR; return $DIR . '/' . $s . '.json'; }
function limpar() {
  global $DIR; $n = 0;
  foreach (glob($DIR . '/*.json') ?: [] as $f) { if (filemtime($f) < time() - VIDA) @unlink($f); else $n++; }
  return $n;
}
// Abre a sala com trinco, aplica $fn e grava se $fn devolver true
function mexer($s, $fn) {
  $p = caminho($s);
  if (!is_file($p)) sair(404, ['erro' => 'Esta sala não existe ou já acabou.']);
  $h = fopen($p, 'c+'); if (!$h) sair(500, ['erro' => 'sala']);
  flock($h, LOCK_EX);
  $st = json_decode(stream_get_contents($h), true);
  if (!$st) { flock($h, LOCK_UN); fclose($h); sair(500, ['erro' => 'sala']); }
  $res = $fn($st);
  if ($res !== false) {
    $st['v'] = ($st['v'] ?? 0) + 1;
    ftruncate($h, 0); rewind($h); fwrite($h, json_encode($st, JSON_UNESCAPED_UNICODE));
  }
  flock($h, LOCK_UN); fclose($h);
  return [$st, $res];
}
function publico($st) { unset($st['h']); return $st; }

$a = arg('a');
if ($a === 'criar') {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') sair(405);
  if (limpar() >= MAX_SALAS) sair(503, ['erro' => 'Há salas a mais neste momento. Tenta daqui a pouco.']);
  $cfg = json_decode(arg('cfg', '{}'), true); if (!is_array($cfg)) $cfg = [];
  $cfg = array_intersect_key($cfg, array_flip(['nv', 'tema', 'di', 'ep', 'ru', 'modo', 'n', 'titulo']));
  array_walk($cfg, function (&$v) { if (is_string($v)) $v = mb_substr($v, 0, 80); elseif (!is_int($v)) $v = null; });
  for ($i = 0; $i < 30; $i++) {
    $s = ''; for ($j = 0; $j < 4; $j++) $s .= LETRAS[random_int(0, strlen(LETRAS) - 1)];
    if (!is_file(caminho($s))) break;
  }
  $st = ['s' => $s, 'h' => bin2hex(random_bytes(8)), 'seed' => random_int(1, 2000000000), 'cfg' => $cfg,
         'q' => -1, 'rev' => 0, 'fim' => 0, 'j' => [], 'r' => [], 'v' => 1];
  file_put_contents(caminho($s), json_encode($st, JSON_UNESCAPED_UNICODE), LOCK_EX);
  sair(200, ['s' => $s, 'h' => $st['h'], 'seed' => $st['seed'], 'v' => 1]);
}

$s = strtoupper((string)arg('s'));
if (!codigo_ok($s)) sair(400, ['erro' => 'Código inválido.']);

if ($a === 'ver') {
  $p = caminho($s);
  if (!is_file($p)) sair(404, ['erro' => 'Esta sala não existe ou já acabou.']);
  $st = json_decode(file_get_contents($p), true);
  if (!$st) sair(500);
  if ((int)arg('v', 0) >= $st['v']) sair(204);
  sair(200, publico($st));
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') sair(405);

if ($a === 'entrar') {
  $n = trim(preg_replace('/[\x00-\x1f<>]/u', '', (string)arg('n')));
  $n = mb_substr($n === '' ? 'Jogador' : $n, 0, 24);
  [$st, $id] = mexer($s, function (&$st) use ($n) {
    if (count($st['j']) >= MAX_JOG) return false;
    $id = 'j' . (count($st['j']) + 1);
    $st['j'][$id] = $n; return $id;
  });
  if ($id === false) sair(409, ['erro' => 'A sala está cheia.']);
  sair(200, ['id' => $id, 'v' => $st['v'], 'seed' => $st['seed'], 'cfg' => $st['cfg']]);
}
if ($a === 'responder') {
  $id = (string)arg('id'); $q = (int)arg('q', -1); $r = (int)arg('r', -1);
  [$st, $ok] = mexer($s, function (&$st) use ($id, $q, $r) {
    if (!isset($st['j'][$id]) || $q !== $st['q'] || $st['rev'] || $r < 0 || $r > 100000) return false;
    $st['r'][(string)$q][$id] = $r; return true;
  });
  sair($ok === false ? 409 : 200, ['v' => $st['v']]);
}
if ($a === 'mandar') {
  $h = (string)arg('h'); $q = (int)arg('q', -1); $rev = (int)arg('rev', 0); $fim = (int)arg('fim', 0);
  [$st, $ok] = mexer($s, function (&$st) use ($h, $q, $rev, $fim) {
    if (!hash_equals($st['h'], $h) || $q < -1 || $q > 500) return false;
    $st['q'] = $q; $st['rev'] = $rev ? 1 : 0; $st['fim'] = $fim ? 1 : 0; return true;
  });
  if ($ok === false) sair(403, ['erro' => 'Só quem criou a sala pode mandar.']);
  sair(200, publico($st));
}
sair(400, ['erro' => 'Pedido desconhecido.']);
