-- Password dimenticata: link monouso via email, valido 60 minuti (nel database solo l'impronta del codice)
CREATE TABLE reimpostazioni_password (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  utente_id INT UNSIGNED NOT NULL,
  token_hash CHAR(64) NOT NULL UNIQUE,
  scade_il DATETIME NOT NULL,
  usato_il DATETIME NULL,
  ip_hash CHAR(64) NULL,
  creato_il DATETIME NOT NULL,
  INDEX idx_reimp_utente (utente_id, creato_il),
  CONSTRAINT fk_reimp_utente FOREIGN KEY (utente_id) REFERENCES utenti_admin(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
