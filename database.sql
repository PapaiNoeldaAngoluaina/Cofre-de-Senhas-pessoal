CREATE DATABASE IF NOT EXISTS cofre_de_senhas
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE cofre_de_senhas;

CREATE TABLE IF NOT EXISTS config (
    id INT PRIMARY KEY,
    salt VARBINARY(255) NOT NULL,
    verifier_nonce VARBINARY(255) NOT NULL,
    verifier_ciphertext VARBINARY(255) NOT NULL,
    failed_attempts INT NOT NULL DEFAULT 0,
    lock_until VARCHAR(64)
);

CREATE TABLE IF NOT EXISTS entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    service VARCHAR(255) NOT NULL,
    username VARCHAR(255) NOT NULL,
    password_nonce VARBINARY(255) NOT NULL,
    password_ciphertext VARBINARY(255) NOT NULL,
    created_at VARCHAR(64) NOT NULL,
    updated_at VARCHAR(64) NOT NULL
);
