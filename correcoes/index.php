<?php
// «Está mal? Diz-nos» e «Falta aqui um sítio» (24 nov 2026, estratégia de crescimento, bloco 10, secção 7).
// Formulário curto, sem conta: grava cada mensagem numa linha de correcoes/dados/AAAA-MM.jsonl (pasta fechada ao público).
// Não guarda IP, nem nada do navegador, nem a posição da pessoa: só o que ela escreve e o ponto do sítio (escolhido por ela).
// Revisão uma vez por semana: correcoes/ver.php?k=<chave> (ou python3 ferramentas/correcoes_rever.py, que faz uma folha CSV).
//   correcoes/?c=Q123&n=<nome>        corrigir um sítio que já está no mapa
//   correcoes/?falta=1&la=..&lo=..    falta aqui um sítio (o ponto vem do mapa, tocado pela pessoa)
//   correcoes/?dica=1&c=Q123          dica para quem vem a seguir (Paulo, 24 nov 2026: «dicas» aprovadas). Só aparece no site depois
//                                     de revista: as aprovadas vão para comum/interpretacoes.json (dicas[]) e daí para s/<código>.
require __DIR__ . '/../r/comum.php';
header('X-Robots-Tag: noindex');
$pasta = __DIR__ . '/dados';
$ok = null;
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $t = (string)($_POST['texto'] ?? '');
    $ok = false;
    if (($_POST['site'] ?? '') === '' && mb_strlen(trim($t)) >= 5) {       // «site» é um campo escondido: só os robôs o preenchem
        $tipo = in_array($_POST['tipo'] ?? '', ['corrigir', 'falta', 'fechado', 'foto', 'dica', 'outro'], true) ? $_POST['tipo'] : 'outro';
        $c = dc_codigo_ok($_POST['c'] ?? '') ? $_POST['c'] : '';
        $la = is_numeric($_POST['la'] ?? '') ? round((float)$_POST['la'], 5) : null;
        $lo = is_numeric($_POST['lo'] ?? '') ? round((float)$_POST['lo'], 5) : null;
        if ($la !== null && ($la < 29 || $la > 43 || $lo < -32 || $lo > -6)) { $la = $lo = null; }
        $linha = ['quando' => gmdate('c'), 'tipo' => $tipo, 'c' => $c, 'nome' => dc_curto($_POST['nome'] ?? '', 120), 'la' => $la, 'lo' => $lo,
                  'texto' => mb_substr(trim($t), 0, 1200), 'contacto' => dc_curto($_POST['contacto'] ?? '', 120), 'credito' => dc_curto($_POST['credito'] ?? '', 80)];
        if (!is_dir($pasta)) @mkdir($pasta, 0755, true);
        $f = $pasta . '/' . gmdate('Y-m') . '.jsonl';
        if (!is_file($f) || filesize($f) < 5000000) {                         // trava: no máximo ~5 MB por mês
            $ok = (bool)@file_put_contents($f, json_encode($linha, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
        }
    }
}
$c = dc_codigo_ok($_GET['c'] ?? '') ? $_GET['c'] : '';
$x = $c ? dc_sitio($c) : null;
$falta = isset($_GET['falta']);
$dica = isset($_GET['dica']) && $x;
$nome = $x ? $x['nome'] : dc_curto($_GET['n'] ?? '', 120);
$la = is_numeric($_GET['la'] ?? '') ? (float)$_GET['la'] : ($x['lat'] ?? '');
$lo = is_numeric($_GET['lo'] ?? '') ? (float)$_GET['lo'] : ($x['lon'] ?? '');
$tit = $dica ? 'Dica para quem vem a seguir' : ($falta ? 'Falta aqui um sítio' : 'Está mal? Diz-nos');
dc_cabeca('../', $tit, 'Correções e sítios em falta no De Caminho: sem conta, só o que escreves.', DC_SITE . 'correcoes/', '');
echo '<h2>' . dc_e($tit) . '</h2>';
if ($ok === true) {
    echo '<div class="card"><p><b>Obrigado!</b> Recebemos. Vemos tudo uma vez por semana: as correções entram no mapa e as dicas aparecem na página do sítio depois de lidas.</p></div><p><a class="btn" href="../">Voltar ao De Caminho</a></p>';
    dc_pe('../'); exit;
}
if ($ok === false) echo '<p class="card">Não conseguimos guardar. Escreve pelo menos uma frase, ou manda para <a href="mailto:estamos@decaminho.pt">estamos@decaminho.pt</a>.</p>';
?>
<p class="lead"><?= $dica ? 'Estiveste aqui? Deixa uma dica curta a quem vem a seguir: onde estacionar, a melhor hora, o que não perder, quem tem a chave (sem nomes nem telefones de outras pessoas).' : ($falta ? 'Conheces um sítio que vale a pena parar e não está no mapa? Diz-nos o nome e porquê.' : 'Nome, sítio no mapa, horário, fechado, em obras, fotografia errada: diz-nos o que viste.') ?></p>
<?php if ($x): ?><p class="note"><b><?= dc_e($x['nome']) ?></b> · <?= dc_e($x['conc']) ?></p><?php endif; ?>
<form method="post" class="cform">
  <input type="hidden" name="c" value="<?= dc_e($c) ?>"><input type="hidden" name="la" value="<?= dc_e($la) ?>"><input type="hidden" name="lo" value="<?= dc_e($lo) ?>">
  <div style="position:absolute;left:-5000px" aria-hidden="true"><input name="site" tabindex="-1" autocomplete="off"></div>
  <?php if ($dica): ?>
    <input type="hidden" name="tipo" value="dica"><input type="hidden" name="nome" value="<?= dc_e($nome) ?>">
    <label>A tua dica (até 280 caracteres)<textarea name="texto" required maxlength="280" rows="4" placeholder="Ex.: Estaciona atrás da igreja; ao fim da tarde o sol bate em cheio no portal."></textarea></label>
    <p class="note">Aparece na página do sítio com a data e a tua assinatura (se a escreveres), depois de a lermos. Nada comercial, por favor.</p>
  <?php elseif ($falta): ?>
    <input type="hidden" name="tipo" value="falta">
    <label>Nome do sítio<input name="nome" required maxlength="120" value="<?= dc_e($nome) ?>"></label>
    <label>Porque vale a pena parar (até 300 caracteres)<textarea name="texto" required maxlength="300" rows="4"></textarea></label>
    <?php if ($la !== ''): ?><p class="note">Ponto escolhido no mapa: <?= dc_e(round((float)$la, 4)) ?>, <?= dc_e(round((float)$lo, 4)) ?>.</p><?php else: ?><p class="note">Diz também onde fica (terra, rua ou como lá chegar). Ou abre o mapa, toca no sítio e escolhe «Falta aqui um sítio».</p><?php endif; ?>
    <p class="note">Tens uma fotografia? Publica-a no <a href="../fotografar/">Wikimedia Commons</a> e cola aqui a ligação.</p>
  <?php else: ?>
    <input type="hidden" name="nome" value="<?= dc_e($nome) ?>">
    <label>O que está mal
      <select name="tipo"><option value="corrigir">Nome, texto ou sítio no mapa</option><option value="fechado">Horário, fechado ou em obras</option><option value="foto">Fotografia</option><option value="outro">Outra coisa</option></select></label>
    <label>Conta-nos<textarea name="texto" required maxlength="1200" rows="5"></textarea></label>
  <?php endif; ?>
  <label>Assinatura, se quiseres o teu nome na ficha (opcional)<input name="credito" maxlength="80"></label>
  <label>Email, só se quiseres resposta (opcional)<input name="contacto" type="email" maxlength="120"></label>
  <p><button class="btn rbig" type="submit"><b>Enviar</b></button></p>
  <p class="note">Não guardamos a tua posição, nem o IP, nem nada do telemóvel: só o que escreves aqui. Ver a <a href="../privacidade/">privacidade</a>.</p>
</form>
<style>.cform label{display:block;margin:12px 0;font-weight:600}.cform input:not([type=hidden]),.cform textarea,.cform select{display:block;width:100%;margin-top:4px;font:inherit;padding:10px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}</style>
<?php dc_pe('../');
