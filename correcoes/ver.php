<?php
// Revisão semanal das correções e sítios em falta (24 nov 2026, bloco 10). Só com a chave (o Paulo tem-na; aqui só o resumo sha256).
//   correcoes/ver.php?k=<chave>[&mes=AAAA-MM][&formato=json]
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex');
if (!hash_equals('8142262d0baa4ccda037f15bb969341d219c9f3c256af0d5bcd7704b172ac72f', hash('sha256', (string)($_GET['k'] ?? '')))) { http_response_code(403); exit('Sem chave.'); }
$mes = preg_match('/^\d{4}-\d{2}$/', $_GET['mes'] ?? '') ? $_GET['mes'] : gmdate('Y-m');
$f = __DIR__ . "/dados/$mes.jsonl"; $L = [];
if (is_file($f)) foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $l) { $j = json_decode($l, true); if ($j) $L[] = $j; }
if (($_GET['formato'] ?? '') === 'json') { header('Content-Type: application/json; charset=utf-8'); echo json_encode(['mes' => $mes, 'mensagens' => $L], JSON_UNESCAPED_UNICODE); exit; }
header('Content-Type: text/html; charset=utf-8');
$e = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
echo '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Correções ' . $e($mes) . '</title><body style="font:15px system-ui;max-width:900px;margin:20px auto;padding:0 16px">';
echo '<h1>Correções e sítios em falta, ' . $e($mes) . ' (' . count($L) . ')</h1>';
foreach (array_reverse($L) as $x) echo '<p style="border-bottom:1px solid #ddd;padding-bottom:8px"><b>' . $e($x['tipo']) . '</b> · ' . $e($x['quando']) . ' · ' . $e($x['c']) . ' ' . $e($x['nome']) . ($x['la'] ? ' · ' . $e($x['la']) . ',' . $e($x['lo']) : '') . '<br>' . nl2br($e($x['texto'])) . ($x['contacto'] ? '<br>Contacto: ' . $e($x['contacto']) : '') . ($x['credito'] ? '<br>Assina: ' . $e($x['credito']) : '') . '</p>';
