<?php
/* Password dimenticata: chiede l'email e manda il link per sceglierne una nuova. */
declare(strict_types=1);
require __DIR__ . '/_init.php';

if (Auth::utente()) vai('index.php');

$inviata = false; $errore = null;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $email = trim((string)($_POST['email'] ?? ''));
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) $errore = 'Scrivi l\'email con cui accedi al pannello.';
    elseif (!Limiti::consenti('password_dimenticata', 3)) $errore = 'Troppe richieste: riprova tra un minuto.';
    else { Auth::chiediReimpostazione($email); $inviata = true; }
}
pagina_inizio('Password dimenticata');
?>
<div class="auth">
  <img src="../logo-acat.svg" alt="ACAT Servizi" width="152" height="32">
  <h1>Password dimenticata</h1>
  <?php if ($inviata): ?>
    <p class="flash flash--ok" role="status">Se l'email è registrata nel pannello, ti abbiamo appena inviato un link per scegliere una nuova password. Il link vale <?= Auth::MINUTI_LINK ?> minuti.</p>
    <p class="muted">Non la trovi? Guarda anche nella posta indesiderata.</p>
  <?php else: ?>
    <p class="muted">Scrivi l'email con cui accedi: ti mandiamo un link per scegliere una nuova password.</p>
    <?php if ($errore): ?><p class="flash flash--errore" role="alert"><?= e($errore) ?></p><?php endif; ?>
    <form method="post" class="form">
      <?= Auth::campoCsrf() ?>
      <label>Email<input type="email" name="email" required autocomplete="username" value="<?= e((string)($_POST['email'] ?? '')) ?>"></label>
      <button class="btn">Invia il link</button>
    </form>
  <?php endif; ?>
  <p class="auth__link"><a href="login.php">← Torna all'accesso</a></p>
</div>
<?php pagina_fine();
