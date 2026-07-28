import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "experiments.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

sqlite3.register_adapter(bool, int)
sqlite3.register_converter("boolean", lambda v: bool(int(v)))


def connect(path: str = str(DB_PATH)) -> sqlite3.Connection:
    conn = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    conn.execute("pragma foreign_keys = on")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_PATH.read_text())
    conn.commit()
