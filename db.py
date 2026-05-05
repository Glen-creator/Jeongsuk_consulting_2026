"""SQLite 헬퍼."""
import sqlite3
from contextlib import contextmanager
from flask import g
from config import Config


def get_conn():
    """요청 단위로 연결을 캐싱. Flask g 객체 사용."""
    if "db" not in g:
        conn = sqlite3.connect(str(Config.DB_PATH))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_conn(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """앱 시작 시 호출. 스키마 적용."""
    Config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(Config.DB_PATH))
    with open(Config.SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


@contextmanager
def standalone_conn():
    """앱 외부(스크립트 등)에서 쓸 수 있는 단발 연결."""
    conn = sqlite3.connect(str(Config.DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def query(sql, params=()):
    """SELECT 실행. 리스트(딕셔너리화 가능한 sqlite3.Row) 반환."""
    cur = get_conn().execute(sql, params)
    return cur.fetchall()


def query_one(sql, params=()):
    cur = get_conn().execute(sql, params)
    return cur.fetchone()


def execute(sql, params=()):
    """INSERT/UPDATE/DELETE. lastrowid 반환."""
    conn = get_conn()
    cur = conn.execute(sql, params)
    conn.commit()
    return cur.lastrowid
