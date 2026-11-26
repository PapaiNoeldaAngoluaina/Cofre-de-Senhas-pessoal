import os
from datetime import datetime, timedelta
from contextlib import contextmanager

import mysql.connector

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "cofre_de_senhas")


def _connect(with_db: bool = True):
    kwargs = dict(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD)
    if with_db:
        kwargs["database"] = DB_NAME
    return mysql.connector.connect(**kwargs)


@contextmanager
def get_connection():
    conn = _connect(with_db=True)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Verifica a conexão e se as tabelas do banco importado existem."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SHOW TABLES LIKE 'config'")
        config_table = cur.fetchone()
        cur.execute("SHOW TABLES LIKE 'entries'")
        entries_table = cur.fetchone()
        cur.close()

        if not config_table or not entries_table:
            raise RuntimeError(
                "As tabelas do banco não foram encontradas. "
                "Importe o arquivo database.sql no phpMyAdmin."
            )


def is_initialized() -> bool:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM config WHERE id = 1")
        row = cur.fetchone()
        cur.close()
        return row is not None


def save_master_config(salt: bytes, verifier_nonce: bytes, verifier_ciphertext: bytes):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO config
               (id, salt, verifier_nonce, verifier_ciphertext, failed_attempts, lock_until)
               VALUES (1, %s, %s, %s, 0, NULL)""",
            (salt, verifier_nonce, verifier_ciphertext),
        )
        cur.close()


def get_master_config():
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM config WHERE id = 1")
        row = cur.fetchone()
        cur.close()
        if not row:
            return None
        row = dict(row)
        for field in ("salt", "verifier_nonce", "verifier_ciphertext"):
            row[field] = bytes(row[field])
        return row


def register_failed_attempt():
    cfg = get_master_config()
    attempts = cfg["failed_attempts"] + 1
    lock_seconds = min(2 ** attempts, 300) if attempts >= 3 else 0
    lock_until = (
        (datetime.utcnow() + timedelta(seconds=lock_seconds)).isoformat()
        if lock_seconds else None
    )
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE config SET failed_attempts = %s, lock_until = %s WHERE id = 1",
            (attempts, lock_until),
        )
        cur.close()
    return attempts, lock_until


def reset_failed_attempts():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE config SET failed_attempts = 0, lock_until = NULL WHERE id = 1"
        )
        cur.close()


def is_locked() -> tuple[bool, float]:
    cfg = get_master_config()
    if cfg and cfg["lock_until"]:
        lock_until = datetime.fromisoformat(cfg["lock_until"])
        remaining = (lock_until - datetime.utcnow()).total_seconds()
        if remaining > 0:
            return True, remaining
    return False, 0


def add_entry(service: str, username: str, password_nonce: bytes, password_ciphertext: bytes):
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO entries
               (service, username, password_nonce, password_ciphertext, created_at, updated_at)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (service, username, password_nonce, password_ciphertext, now, now),
        )
        cur.close()


def get_all_entries():
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM entries ORDER BY service")
        rows = cur.fetchall()
        cur.close()
        result = []
        for r in rows:
            r = dict(r)
            r["password_nonce"] = bytes(r["password_nonce"])
            r["password_ciphertext"] = bytes(r["password_ciphertext"])
            result.append(r)
        return result


def get_entry(entry_id: int):
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM entries WHERE id = %s", (entry_id,))
        row = cur.fetchone()
        cur.close()
        if not row:
            return None
        row = dict(row)
        row["password_nonce"] = bytes(row["password_nonce"])
        row["password_ciphertext"] = bytes(row["password_ciphertext"])
        return row


def update_entry(entry_id: int, service: str, username: str,
                  password_nonce: bytes = None, password_ciphertext: bytes = None):
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.cursor()
        if password_nonce is not None and password_ciphertext is not None:
            cur.execute(
                """UPDATE entries
                   SET service=%s, username=%s, password_nonce=%s, password_ciphertext=%s, updated_at=%s
                   WHERE id=%s""",
                (service, username, password_nonce, password_ciphertext, now, entry_id),
            )
        else:
            cur.execute(
                "UPDATE entries SET service=%s, username=%s, updated_at=%s WHERE id=%s",
                (service, username, now, entry_id),
            )
        cur.close()


def delete_entry(entry_id: int):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM entries WHERE id = %s", (entry_id,))
        cur.close()
