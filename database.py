import hmac
import os
import sqlite3
from pathlib import Path

import numpy as np
from argon2.low_level import Type, hash_secret_raw
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from PySide6.QtCore import QCoreApplication

RI_TABLE = {
    1: 0.0,
    2: 0.0,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

ARGON2ID_KDF = "argon2id_v1_m65536_t3_p1"
ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST_KIB = 64 * 1024
ARGON2_PARALLELISM = 1
ARGON2_HASH_LENGTH = 32


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS metadata (
    key   TEXT PRIMARY KEY,
    value ANY NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    role       TEXT NOT NULL CHECK (role IN ('Admin', 'Expert', 'Viewer')),
    salt       BLOB NOT NULL,
    public_key BLOB NOT NULL,
    kdf        TEXT NOT NULL DEFAULT 'argon2id_v1_m65536_t3_p1'
);

CREATE TABLE IF NOT EXISTS criteria (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS alternatives (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS terms (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    l    INTEGER NOT NULL,
    m    INTEGER NOT NULL,
    u    INTEGER NOT NULL,
    CHECK (1 <= l AND l <= m AND m <= u AND u <= 9)
);

CREATE TABLE IF NOT EXISTS criteria_rankings (
    user_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    a_id      INTEGER NOT NULL REFERENCES criteria(id) ON DELETE CASCADE,
    b_id      INTEGER NOT NULL REFERENCES criteria(id) ON DELETE CASCADE,
    term_id   INTEGER NOT NULL REFERENCES terms(id) ON DELETE RESTRICT,
    signature BLOB NOT NULL,
    PRIMARY KEY (user_id, a_id, b_id),
    CHECK (a_id != b_id)
);

CREATE TABLE IF NOT EXISTS alternative_rankings (
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    criterion_id INTEGER NOT NULL REFERENCES criteria(id) ON DELETE CASCADE,
    a_id         INTEGER NOT NULL REFERENCES alternatives(id) ON DELETE CASCADE,
    b_id         INTEGER NOT NULL REFERENCES alternatives(id) ON DELETE CASCADE,
    term_id      INTEGER NOT NULL REFERENCES terms(id) ON DELETE RESTRICT,
    signature    BLOB NOT NULL,
    PRIMARY KEY (user_id, criterion_id, a_id, b_id),
    CHECK (a_id != b_id)
);
"""


def _derive_argon2id_seed(password: str, salt: bytes) -> bytes:
    return hash_secret_raw(
        secret=password.encode("utf-8"),
        salt=salt,
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST_KIB,
        parallelism=ARGON2_PARALLELISM,
        hash_len=ARGON2_HASH_LENGTH,
        type=Type.ID,
    )


def derive_keypair(password: str, salt: bytes) -> tuple[Ed25519PrivateKey, bytes]:
    seed = _derive_argon2id_seed(password, salt)
    private_key = Ed25519PrivateKey.from_private_bytes(seed)
    public_key_bytes = private_key.public_key().public_bytes_raw()
    return private_key, public_key_bytes


def create_user_credentials(password: str) -> tuple[bytes, bytes, Ed25519PrivateKey]:
    salt = os.urandom(16)
    private_key, public_key_bytes = derive_keypair(password, salt)
    return salt, public_key_bytes, private_key


def has_password(salt: bytes, public_key_bytes: bytes) -> bool:
    _, empty_pub = derive_keypair("", salt)
    return not hmac.compare_digest(empty_pub, public_key_bytes)


def has_user_completed_rankings(conn: sqlite3.Connection, user_id: int) -> bool:
    n_criteria = conn.execute("SELECT COUNT(*) FROM criteria").fetchone()[0]
    n_alts = conn.execute("SELECT COUNT(*) FROM alternatives").fetchone()[0]
    if n_criteria < 2 or n_alts < 2:
        return False

    expected_c_pairs = n_criteria * (n_criteria - 1) // 2
    expected_a_pairs = n_criteria * (n_alts * (n_alts - 1) // 2)

    actual_c = conn.execute("SELECT COUNT(*) FROM criteria_rankings WHERE user_id = ?", (user_id,)).fetchone()[0]
    actual_a = conn.execute("SELECT COUNT(*) FROM alternative_rankings WHERE user_id = ?", (user_id,)).fetchone()[0]
    return actual_c == expected_c_pairs and actual_a == expected_a_pairs


def sign_criteria_ranking(private_key: Ed25519PrivateKey, user_id: int, a_id: int, b_id: int, term_id: int) -> bytes:
    payload = f"C:{user_id}:{a_id}:{b_id}:{term_id}".encode()
    return private_key.sign(payload)


def verify_criteria_ranking(
    public_key_bytes: bytes, user_id: int, a_id: int, b_id: int, term_id: int, signature: bytes
) -> bool:
    payload = f"C:{user_id}:{a_id}:{b_id}:{term_id}".encode()
    try:
        Ed25519PublicKey.from_public_bytes(public_key_bytes).verify(signature, payload)
        return True
    except InvalidSignature:
        return False


def sign_alternative_ranking(
    private_key: Ed25519PrivateKey, user_id: int, criterion_id: int, a_id: int, b_id: int, term_id: int
) -> bytes:
    payload = f"A:{user_id}:{criterion_id}:{a_id}:{b_id}:{term_id}".encode()
    return private_key.sign(payload)


def verify_alternative_ranking(
    public_key_bytes: bytes,
    user_id: int,
    criterion_id: int,
    a_id: int,
    b_id: int,
    term_id: int,
    signature: bytes,
) -> bool:
    payload = f"A:{user_id}:{criterion_id}:{a_id}:{b_id}:{term_id}".encode()
    try:
        Ed25519PublicKey.from_public_bytes(public_key_bytes).verify(signature, payload)
        return True
    except InvalidSignature:
        return False


def default_terms() -> list[tuple[str, int, int, int]]:
    return [
        (QCoreApplication.translate("Database", "is equally preferred to"), 1, 1, 1),
        (QCoreApplication.translate("Database", "is moderately more preferred than"), 2, 3, 4),
        (QCoreApplication.translate("Database", "is strongly more preferred than"), 4, 5, 6),
        (QCoreApplication.translate("Database", "is very strongly more preferred than"), 6, 7, 8),
        (QCoreApplication.translate("Database", "is extremely more preferred than"), 9, 9, 9),
    ]


def connect_db(file_path: str | Path) -> sqlite3.Connection:
    if sqlite3.sqlite_version_info < (3, 37, 0):
        raise RuntimeError("SQLite 3.37 or newer is required for STRICT tables.")

    conn = sqlite3.connect(file_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_new_database(
    file_path: str | Path, admin_username: str, admin_password: str
) -> tuple[sqlite3.Connection, dict]:
    path = Path(file_path)
    if path.exists():
        path.unlink()

    conn = connect_db(path)
    conn.executescript(SCHEMA_SQL)
    conn.execute("PRAGMA user_version = 1")

    salt, public_key, private_key = create_user_credentials(admin_password)

    with conn:
        conn.execute("INSERT INTO metadata (key, value) VALUES ('goal', '')")
        cursor = conn.execute(
            "INSERT INTO users (username, role, salt, public_key, kdf) VALUES (?, 'Admin', ?, ?, ?)",
            (admin_username, salt, public_key, ARGON2ID_KDF),
        )
        user_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO terms (name, l, m, u) VALUES (?, ?, ?, ?)",
            default_terms(),
        )

    user_session = {
        "id": user_id,
        "username": admin_username,
        "role": "Admin",
        "private_key": private_key,
    }
    return conn, user_session


def authenticate_user(conn: sqlite3.Connection, username: str, password: str) -> dict | None:
    row = conn.execute(
        "SELECT id, username, role, salt, public_key, kdf FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if not row:
        return None

    user_id, db_username, role, salt, stored_public_key, kdf = row
    if kdf != ARGON2ID_KDF:
        return None
    private_key, derived_public_key = derive_keypair(password, salt)

    if not hmac.compare_digest(derived_public_key, stored_public_key):
        return None

    return {
        "id": user_id,
        "username": db_username,
        "role": role,
        "private_key": private_key,
    }


def ensure_expert_default_rankings(conn: sqlite3.Connection, user_id: int, private_key: Ed25519PrivateKey) -> bool:
    term_row = conn.execute("SELECT id FROM terms ORDER BY m ASC, l ASC, u ASC LIMIT 1").fetchone()
    if not term_row:
        return False
    default_term_id = term_row[0]

    criteria_ids = [r[0] for r in conn.execute("SELECT id FROM criteria ORDER BY id")]
    alt_ids = [r[0] for r in conn.execute("SELECT id FROM alternatives ORDER BY id")]

    added_any = False

    for i in range(len(criteria_ids)):
        for j in range(i + 1, len(criteria_ids)):
            c1, c2 = criteria_ids[i], criteria_ids[j]
            exists = conn.execute(
                """
                SELECT 1 FROM criteria_rankings
                WHERE user_id = ? AND ((a_id = ? AND b_id = ?) OR (a_id = ? AND b_id = ?))
                """,
                (user_id, c1, c2, c2, c1),
            ).fetchone()
            if not exists:
                sig = sign_criteria_ranking(private_key, user_id, c1, c2, default_term_id)
                conn.execute(
                    """
                    INSERT INTO criteria_rankings (user_id, a_id, b_id, term_id, signature)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (user_id, c1, c2, default_term_id, sig),
                )
                added_any = True

    for crit_id in criteria_ids:
        for i in range(len(alt_ids)):
            for j in range(i + 1, len(alt_ids)):
                a1, a2 = alt_ids[i], alt_ids[j]
                exists = conn.execute(
                    """
                    SELECT 1 FROM alternative_rankings
                    WHERE user_id = ? AND criterion_id = ?
                      AND ((a_id = ? AND b_id = ?) OR (a_id = ? AND b_id = ?))
                    """,
                    (user_id, crit_id, a1, a2, a2, a1),
                ).fetchone()
                if not exists:
                    sig = sign_alternative_ranking(private_key, user_id, crit_id, a1, a2, default_term_id)
                    conn.execute(
                        """
                        INSERT INTO alternative_rankings (user_id, criterion_id, a_id, b_id, term_id, signature)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (user_id, crit_id, a1, a2, default_term_id, sig),
                    )
                    added_any = True

    return added_any


def upsert_criteria_ranking(
    conn: sqlite3.Connection,
    user_id: int,
    private_key: Ed25519PrivateKey,
    a_id: int,
    b_id: int,
    term_id: int,
) -> None:
    conn.execute(
        """
        DELETE FROM criteria_rankings
        WHERE user_id = ? AND ((a_id = ? AND b_id = ?) OR (a_id = ? AND b_id = ?))
        """,
        (user_id, a_id, b_id, b_id, a_id),
    )
    sig = sign_criteria_ranking(private_key, user_id, a_id, b_id, term_id)
    conn.execute(
        """
        INSERT INTO criteria_rankings (user_id, a_id, b_id, term_id, signature)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, a_id, b_id, term_id, sig),
    )


def upsert_alternative_ranking(
    conn: sqlite3.Connection,
    user_id: int,
    private_key: Ed25519PrivateKey,
    criterion_id: int,
    a_id: int,
    b_id: int,
    term_id: int,
) -> None:
    conn.execute(
        """
        DELETE FROM alternative_rankings
        WHERE user_id = ? AND criterion_id = ?
          AND ((a_id = ? AND b_id = ?) OR (a_id = ? AND b_id = ?))
        """,
        (user_id, criterion_id, a_id, b_id, b_id, a_id),
    )
    sig = sign_alternative_ranking(private_key, user_id, criterion_id, a_id, b_id, term_id)
    conn.execute(
        """
        INSERT INTO alternative_rankings (user_id, criterion_id, a_id, b_id, term_id, signature)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, criterion_id, a_id, b_id, term_id, sig),
    )


def calculate_step_consistency_ratio(conn: sqlite3.Connection, user_id: int, criterion_id: int | None) -> float:
    if criterion_id is None:
        item_ids = [r[0] for r in conn.execute("SELECT id FROM criteria ORDER BY id")]
        rows = conn.execute(
            """
            SELECT r.a_id, r.b_id, t.m
            FROM criteria_rankings r
            JOIN terms t ON r.term_id = t.id
            WHERE r.user_id = ?
            """,
            (user_id,),
        ).fetchall()
    else:
        item_ids = [r[0] for r in conn.execute("SELECT id FROM alternatives ORDER BY id")]
        rows = conn.execute(
            """
            SELECT r.a_id, r.b_id, t.m
            FROM alternative_rankings r
            JOIN terms t ON r.term_id = t.id
            WHERE r.user_id = ? AND r.criterion_id = ?
            """,
            (user_id, criterion_id),
        ).fetchall()

    n = len(item_ids)
    if n <= 2:
        return 0.0

    idx_map = {item_id: idx for idx, item_id in enumerate(item_ids)}
    matrix = np.ones((n, n), dtype=float)

    for a_id, b_id, m_val in rows:
        if a_id in idx_map and b_id in idx_map:
            i, j = idx_map[a_id], idx_map[b_id]
            matrix[i, j] = float(m_val)
            matrix[j, i] = 1.0 / float(m_val)

    eigenvalues = np.linalg.eigvals(matrix).real
    lambda_max = float(np.max(eigenvalues))
    ci = max(0.0, (lambda_max - n) / (n - 1))
    ri = RI_TABLE.get(n, 1.98 * (n - 2) / n)
    if ri <= 0.0:
        return 0.0
    return ci / ri
