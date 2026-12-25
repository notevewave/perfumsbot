import os
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB_FILE = Path(os.environ.get('PERFUME_DB_PATH', BASE / 'data' / 'perfumes.sqlite'))

SCHEMA = '''
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS sources (
  id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, title TEXT NOT NULL,
  url TEXT, license TEXT, attribution TEXT
);
CREATE TABLE IF NOT EXISTS brands (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, country TEXT,
  description TEXT, source_id INTEGER REFERENCES sources(id)
);
CREATE TABLE IF NOT EXISTS notes (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE,
  name_ru TEXT, category TEXT, category_ru TEXT, origin TEXT, smell TEXT, smell_ru TEXT, aliases TEXT, aliases_ru TEXT,
  image_url TEXT, image_author TEXT, image_license TEXT,
  source_id INTEGER REFERENCES sources(id)
);
CREATE TABLE IF NOT EXISTS perfumes (
  id INTEGER PRIMARY KEY, brand_id INTEGER NOT NULL REFERENCES brands(id),
  name TEXT NOT NULL, release_year INTEGER, concentration TEXT, source_concentration TEXT,
  family TEXT, secondary_family TEXT, description TEXT, perfumers TEXT,
  character TEXT, seasons TEXT, times_of_day TEXT,
  popularity_rank INTEGER, rating REAL, vote_count INTEGER,
  image_url TEXT, image_attribution TEXT, external_url TEXT,
  source_id INTEGER REFERENCES sources(id), source_external_id TEXT,
  gender TEXT, pulse_rank INTEGER, popularity_source TEXT, fragrantica_id TEXT,
  description_ru TEXT, description_ru_source TEXT, family_ru TEXT, secondary_family_ru TEXT,
  UNIQUE(source_id, source_external_id)
);
CREATE INDEX IF NOT EXISTS idx_perfumes_name ON perfumes(name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_perfumes_brand ON perfumes(brand_id);
CREATE INDEX IF NOT EXISTS idx_perfumes_popularity ON perfumes(popularity_rank);
CREATE INDEX IF NOT EXISTS idx_perfumes_votes ON perfumes(vote_count DESC);
CREATE TABLE IF NOT EXISTS perfume_notes (
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  note_id INTEGER NOT NULL REFERENCES notes(id),
  pyramid TEXT NOT NULL CHECK(pyramid IN ('top','heart','base','unknown')),
  position INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(perfume_id, note_id, pyramid)
);
CREATE INDEX IF NOT EXISTS idx_perfume_notes_note ON perfume_notes(note_id, perfume_id);
CREATE TABLE IF NOT EXISTS accords (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, name_ru TEXT
);
CREATE TABLE IF NOT EXISTS perfume_accords (
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  accord_id INTEGER NOT NULL REFERENCES accords(id), strength REAL,
  position INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(perfume_id, accord_id)
);
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, telegram_user_id INTEGER NOT NULL UNIQUE,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS collection (
  user_id INTEGER NOT NULL REFERENCES users(id),
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id),
  status TEXT NOT NULL CHECK(status IN ('owned','tried','wishlist')),
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(user_id, perfume_id)
);
CREATE TABLE IF NOT EXISTS favorites (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY(user_id, perfume_id)
);
CREATE TABLE IF NOT EXISTS journal_entries (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  impression TEXT NOT NULL,
  personal_rating INTEGER CHECK(personal_rating BETWEEN 1 AND 10),
  longevity INTEGER CHECK(longevity BETWEEN 1 AND 10),
  sillage INTEGER CHECK(sillage BETWEEN 1 AND 10),
  season TEXT,
  occasion TEXT,
  worn_on TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_journal_user_created ON journal_entries(user_id, created_at DESC);
CREATE TABLE IF NOT EXISTS perfume_variants (
  id INTEGER PRIMARY KEY,
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  barcode TEXT NOT NULL UNIQUE,
  volume_ml REAL,
  concentration TEXT,
  product_name TEXT,
  source_name TEXT,
  source_url TEXT
);
CREATE INDEX IF NOT EXISTS idx_perfume_variants_perfume ON perfume_variants(perfume_id);
CREATE TABLE IF NOT EXISTS perfume_images (
  id INTEGER PRIMARY KEY,
  perfume_id INTEGER NOT NULL REFERENCES perfumes(id) ON DELETE CASCADE,
  variant_id INTEGER REFERENCES perfume_variants(id),
  image_url TEXT NOT NULL,
  source_name TEXT NOT NULL,
  source_url TEXT NOT NULL,
  license TEXT NOT NULL,
  author TEXT,
  attribution TEXT,
  priority INTEGER NOT NULL DEFAULT 0,
  approved INTEGER NOT NULL DEFAULT 0 CHECK(approved IN (0,1)),
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(perfume_id,image_url)
);
CREATE INDEX IF NOT EXISTS idx_perfume_images_preferred
  ON perfume_images(perfume_id,approved,priority DESC);
CREATE TABLE IF NOT EXISTS stores (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, homepage TEXT
);
CREATE TABLE IF NOT EXISTS price_offers (
  id INTEGER PRIMARY KEY, perfume_id INTEGER NOT NULL REFERENCES perfumes(id),
  store_id INTEGER NOT NULL REFERENCES stores(id),
  volume_ml REAL, concentration TEXT, currency TEXT NOT NULL,
  price REAL NOT NULL, url TEXT NOT NULL, checked_at TEXT NOT NULL
);
'''


def connect():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_FILE, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    return con


def _ensure_column(con: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    existing = {row['name'] for row in con.execute(f'PRAGMA table_info({table})')}
    if column not in existing:
        con.execute(f'ALTER TABLE {table} ADD COLUMN {column} {definition}')


def _drop_column_if_exists(con: sqlite3.Connection, table: str, column: str) -> None:
    existing = {row['name'] for row in con.execute(f'PRAGMA table_info({table})')}
    if column in existing:
        if sqlite3.sqlite_version_info < (3, 35, 0):
            raise RuntimeError(
                f'SQLite {sqlite3.sqlite_version} does not support DROP COLUMN; '
                'upgrade Python/SQLite before applying this migration.'
            )
        con.execute(f'ALTER TABLE "{table}" DROP COLUMN "{column}"')


def _table_exists(con: sqlite3.Connection, table: str) -> bool:
    return con.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone() is not None


def _migrate_legacy_user_notes(con: sqlite3.Connection) -> None:
    if not _table_exists(con, 'user_notes'):
        return
    # Preserve any legacy entries before removing the obsolete one-note-per-perfume table.
    columns = {row['name'] for row in con.execute('PRAGMA table_info(user_notes)')}
    if {'user_id', 'perfume_id', 'impression'} <= columns:
        con.execute('''
            INSERT INTO journal_entries(
                user_id, perfume_id, impression, personal_rating, created_at, updated_at
            )
            SELECT user_id, perfume_id, impression, personal_rating, created_at, updated_at
            FROM user_notes
        ''')
    con.execute('DROP TABLE user_notes')


def init_db():
    with connect() as con:
        con.executescript(SCHEMA)
        # Beta 0.1 cleanup: perfume photos live only in perfume_images.
        _drop_column_if_exists(con, 'perfumes', 'image_url')
        # The legacy one-note-per-perfume table is replaced by journal_entries.
        _migrate_legacy_user_notes(con)
        # Safe, additive migrations for databases created by v0.1/v0.2.
        _ensure_column(con, 'perfumes', 'source_concentration', 'TEXT')
        _ensure_column(con, 'perfume_accords', 'position', 'INTEGER NOT NULL DEFAULT 0')
        _ensure_column(con, 'perfumes', 'gender', 'TEXT')
        _ensure_column(con, 'perfumes', 'pulse_rank', 'INTEGER')
        _ensure_column(con, 'perfumes', 'popularity_source', 'TEXT')
        _ensure_column(con, 'perfumes', 'fragrantica_id', 'TEXT')
        _ensure_column(con, 'perfumes', 'description_ru', 'TEXT')
        _ensure_column(con, 'perfumes', 'description_ru_source', 'TEXT')
        _ensure_column(con, 'perfumes', 'family_ru', 'TEXT')
        _ensure_column(con, 'perfumes', 'secondary_family_ru', 'TEXT')
        _ensure_column(con, 'notes', 'image_source_url', 'TEXT')
        _ensure_column(con, 'notes', 'image_source_name', 'TEXT')
        _ensure_column(con, 'notes', 'category_ru', 'TEXT')
        _ensure_column(con, 'notes', 'smell_ru', 'TEXT')
        _ensure_column(con, 'notes', 'aliases_ru', 'TEXT')
        _ensure_column(con, 'accords', 'name_ru', 'TEXT')
        _ensure_column(con, 'collection', 'created_at', 'TEXT')
        con.execute('CREATE INDEX IF NOT EXISTS idx_perfumes_pulse_rank ON perfumes(pulse_rank)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_perfumes_fragrantica_id ON perfumes(fragrantica_id)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_perfumes_family_ru ON perfumes(family_ru)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_notes_name_ru ON notes(name_ru COLLATE NOCASE)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_journal_perfume_created ON journal_entries(perfume_id,created_at DESC)')
