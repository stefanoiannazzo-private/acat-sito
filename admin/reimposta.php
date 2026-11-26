<?php
/* Nuova password dal link ricevuto via email (monouso, valido per poco tempo). */
declare(strict_types=1);
require __DIR__ . '/_init.php';

$token = (string)($_GET['t'] ?? $_POST['t'] ?? '');
$u = Auth::utenteDaLink($token);
$errore = null;
if ($u && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $p1 = (string)($_POST['password'] ?? ''); $p2 = (string)($_POST['conferma'] ?? '');
    $errore = Auth::validaPassword($p1) ?? ($p1 !== $p2 ? 'Le due password non coincidono.' : null);
    if ($errore === null) {
        Auth::reimposta($u, $p1);
        $_SESSION['avviso'] = 'Password aggiornata: accedi con quella nuova.';
        vai('login.php');
    }
}
header('Referrer-Policy: no-referrer');
pagina_inizio('Nuova password');
?>
<div class="auth">
  <img src="../logo-acat.svg" alt="ACAT Servizi" width="152" height="32">
  <h1>Scegli una nuova password</h1>
  <?php if (!$u): ?>
    <p class="flash flash--errore" role="alert">Il link non è valido: è scaduto, è già stato usato oppure è incompleto.</p>
    <p class="auth__link"><a href="password-dimenticata.php">Chiedi un nuovo link</a></p>
  <?php else: ?>
    <p class="muted">Account: <b><?= e($u['email']) ?></b></p>
    <?php if ($errore): ?><p class="flash flash--errore" role="alert"><?= e($errore) ?></p><?php endif; ?>
    <form method="post" class="form" autocomplete="off">
      <?= Auth::campoCsrf() ?><input type="hidden" name="t" value="<?= e($token) ?>">
      <input type="email" name="username" value="<?= e($u['email']) ?>" autocomplete="username" hidden>
      <label>Nuova password<input type="password" name="password" required minlength="10" autocomplete="new-password"><small class="hint">Almeno 10 caratteri, con lettere e numeri</small></label>
      <label>Ripeti la nuova password<input type="password" name="conferma" required minlength="10" autocomplete="new-password"></label>
      <button class="btn">Salva la nuova password</button>
    </form>
  <?php endif; ?>
</div>
<?php pagina_fine();
