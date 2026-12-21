"""Penyimpanan SQLite (stdlib): akun, sesi, percakapan, umpan balik, dan log tiap pertanyaan."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt BLOB NOT NULL, hash BLOB NOT NULL, created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, user TEXT NOT NULL, expires REAL NOT NULL);
CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY, user TEXT NOT NULL, title TEXT NOT NULL, updated REAL NOT NULL);
CREATE TABLE IF NOT EXISTS messages(run_id TEXT PRIMARY KEY, conv_id TEXT NOT NULL, response TEXT NOT NULL, created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS feedback(run_id TEXT NOT NULL, user TEXT NOT NULL, value INTEGER NOT NULL, note TEXT NOT NULL,
                                    created REAL NOT NULL, PRIMARY KEY(run_id, user));
CREATE TABLE IF NOT EXISTS logs(run_id TEXT PRIMARY KEY, user TEXT NOT NULL, ts REAL NOT NULL, record TEXT NOT NULL);
"""
SESSION_DAYS = 7


def db_path() -> Path:
    return Path(os.environ.get("APP_DB", Path(__file__).resolve().parents[1] / "data" / "app.db"))


@contextmanager
def db():
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=10)
    try:
        con.executescript(SCHEMA)
        with con:
            yield con
    finally:
        con.close()


def _pw(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def add_user(name: str, password: str) -> None:
    if len(password) < 10:
        raise ValueError("Kata sandi minimal 10 karakter")
    salt = secrets.token_bytes(16)
    with db() as c:
        c.execute("INSERT OR REPLACE INTO users VALUES(?,?,?,?)", (name, salt, _pw(password, salt), time.time()))
        c.execute("DELETE FROM sessions WHERE user=?", (name,))


def _th(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def login(name: str, password: str) -> str | None:
    with db() as c:
        row = c.execute("SELECT salt, hash FROM users WHERE name=?", (name,)).fetchone()
        salt, want = row if row else (b"0" * 16, b"")  # tetap hitung hash agar waktu respons seragam
        if not hmac.compare_digest(_pw(password, salt), want):
            return None
        token = secrets.token_urlsafe(32)
        c.execute("DELETE FROM sessions WHERE expires<?", (time.time(),))
        c.execute("INSERT INTO sessions VALUES(?,?,?)", (_th(token), name, time.time() + SESSION_DAYS * 86400))
        return token


def session_user(token: str | None) -> str | None:
    if not token:
        return None
    with db() as c:
        row = c.execute("SELECT user FROM sessions WHERE token_hash=? AND expires>?", (_th(token), time.time())).fetchone()
    return row[0] if row else None


def logout(token: str | None) -> None:
    if token:
        with db() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (_th(token),))


# ---- percakapan: semua akses disaring per pemilik --------------------------

def owns(user: str, conv_id: str) -> bool:
    with db() as c:
        return c.execute("SELECT 1 FROM conversations WHERE id=? AND user=?", (conv_id, user)).fetchone() is not None


def save_turn(user: str, conv_id: str | None, response: dict) -> str:
    with db() as c:
        if not conv_id:
            conv_id = f"c-{secrets.token_hex(8)}"
            c.execute("INSERT INTO conversations VALUES(?,?,?,?)", (conv_id, user, response["question"][:90], time.time()))
        else:
            c.execute("UPDATE conversations SET updated=? WHERE id=? AND user=?", (time.time(), conv_id, user))
        c.execute("INSERT INTO messages VALUES(?,?,?,?)",
                  (response["run_id"], conv_id, json.dumps({**response, "conversation_id": conv_id}, ensure_ascii=False),
                   time.time()))
    return conv_id


def messages(user: str, conv_id: str) -> list[dict]:
    with db() as c:
        rows = c.execute("SELECT m.response FROM messages m JOIN conversations v ON v.id=m.conv_id "
                         "WHERE v.id=? AND v.user=? ORDER BY m.created, m.rowid", (conv_id, user)).fetchall()
    return [json.loads(r[0]) for r in rows]


def conversations(user: str) -> list[dict]:
    with db() as c:
        rows = c.execute("SELECT id, title, updated FROM conversations WHERE user=? ORDER BY updated DESC LIMIT 200",
                         (user,)).fetchall()
    return [dict(id=i, title=t, updated=u) for i, t, u in rows]


def delete_conversation(user: str, conv_id: str) -> bool:
    with db() as c:
        if not c.execute("DELETE FROM conversations WHERE id=? AND user=?", (conv_id, user)).rowcount:
            return False
        c.execute("DELETE FROM messages WHERE conv_id=?", (conv_id,))
    return True


def feedback(user: str, run_id: str, value: int, note: str) -> bool:
    with db() as c:
        if not c.execute("SELECT 1 FROM logs WHERE run_id=? AND user=?", (run_id, user)).fetchone():
            return False
        c.execute("INSERT OR REPLACE INTO feedback VALUES(?,?,?,?,?)", (run_id, user, value, note, time.time()))
    return True


def log_run(user: str, record: dict) -> None:
    with db() as c:
        c.execute("INSERT OR REPLACE INTO logs VALUES(?,?,?,?)",
                  (record["run_id"], user, time.time(), json.dumps(record, ensure_ascii=False)))
