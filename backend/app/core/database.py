import sqlite3
from pathlib import Path

DB_PATH = Path("market_analysis.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS sources (
        id TEXT PRIMARY KEY, name TEXT, source_type TEXT, website_url TEXT,
        api_url TEXT, data_format TEXT, asset_class TEXT, symbol TEXT,
        timeframe TEXT, timezone TEXT DEFAULT 'UTC', unit TEXT DEFAULT 'USD',
        is_active INTEGER DEFAULT 1, status TEXT DEFAULT 'PENDING_TEST',
        last_error TEXT, last_synced_at TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS candles (
        source_id TEXT, symbol TEXT, timeframe TEXT, timestamp INTEGER,
        datetime_utc TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL,
        PRIMARY KEY (source_id, symbol, timeframe, timestamp))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS strategies (
        id TEXT PRIMARY KEY, name TEXT, version INTEGER DEFAULT 1,
        symbol TEXT, timeframe TEXT, rules_json TEXT,
        in_sample_metrics TEXT, out_of_sample_metrics TEXT,
        is_active INTEGER DEFAULT 1, created_at TEXT)''')
    conn.commit()
    conn.close()
