import os
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT_DIR.parent / 'docs' / 'schema.sql'
DEFAULT_DB_PATH = ROOT_DIR / 'data' / 'expim.sqlite'


def dbPath():
    """
    Возвращает путь к файлу SQLite.

    @returns {str}
    """
    return os.environ.get('EXPIM_DB_PATH', str(DEFAULT_DB_PATH))


def getConnection():
    """
    Открывает соединение SQLite с включёнными внешними ключами.

    @returns {sqlite3.Connection}
    """
    path = Path(dbPath())
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def initDb():
    """
    Создаёт схему БД, если таблиц ещё нет.

    @returns {None}
    """
    conn = getConnection()
    try:
        exists = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'products'",
        ).fetchone()
        if not exists:
            conn.executescript(SCHEMA_PATH.read_text(encoding='utf-8'))
            conn.commit()
    finally:
        conn.close()


def fetchAll(conn, query, params=()):
    """
    Выполняет SELECT и возвращает список словарей.

    @param {sqlite3.Connection} conn
    @param {str} query
    @param {tuple} params
    @returns {list[dict]}
    """
    return [dict(row) for row in conn.execute(query, params).fetchall()]
