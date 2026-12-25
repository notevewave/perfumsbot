from __future__ import annotations
import json
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from collections import defaultdict
from typing import Literal
from threading import Lock

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .catalog_search import normalize_search, catalog_rows, catalog_matches, search_ranker
from .db import connect, init_db
from .similarity import compare_pyramids, hybrid_score, jaccard, load_notes
from .telegram_auth import LOCAL_IDENTITY, OptionalTelegramUser, TelegramUser, configured_bot_token




_catalog_lock = Lock()
_catalog_version = None
_catalog_entries = ()


def search_entries(con):
    # All catalogue writes go through SQLite. Invalidate after imports or a database replacement.
    global _catalog_version, _catalog_entries
    path = Path(con.execute("PRAGMA database_list").fetchone()[2])
    if not path.is_file():
        return tuple(catalog_rows(con))
    wal = path.with_name(path.name + '-wal')
    with _catalog_lock:
        try:
            wal_stamp = wal.stat().st_mtime_ns
        except FileNotFoundError:
            wal_stamp = None
        stamp = (path, path.stat().st_mtime_ns, wal_stamp)
        if stamp != _catalog_version:
            _catalog_entries = tuple(catalog_rows(con))
            _catalog_version = stamp
        return _catalog_entries


def has_table(con, name):
    return con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


@asynccontextmanager
async def lifespan(app: FastAPI):
    configured_bot_token()
    init_db()
    with connect() as con:
        search_entries(con)
    yield


app = FastAPI(title='Perfume Library API', version='0.3.0-beta.3', lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173', 'http://127.0.0.1:5173'],
    allow_credentials=False,
    allow_methods=['GET', 'POST', 'PUT', 'DELETE'],
    allow_headers=['*'],
)


class JournalEntryIn(BaseModel):
    perfume_id: int
    impression: str = Field(min_length=1, max_length=5000)
    personal_rating: int | None = Field(default=None, ge=1, le=10)
    longevity: int | None = Field(default=None, ge=1, le=10)
    sillage: int | None = Field(default=None, ge=1, le=10)
    season: str | None = Field(default=None, max_length=40)
    occasion: str | None = Field(default=None, max_length=100)
    worn_on: str | None = Field(default=None, max_length=20)


class CollectionIn(BaseModel):
    status: Literal['owned', 'tried', 'wishlist']


def catalog_user_id(con, telegram_user_id: int) -> int:
    lookup = 'SELECT id FROM users WHERE telegram_user_id=?'
    params = (telegram_user_id,)
    row = con.execute(lookup, params).fetchone()
    if row is None:
        con.execute('INSERT OR IGNORE INTO users(telegram_user_id) VALUES (?)', params)
        row = con.execute(lookup, params).fetchone()
    return int(row['id'])


def perfume_exists(con, perfume_id: int) -> bool:
    return con.execute('SELECT 1 FROM perfumes WHERE id=?', (perfume_id,)).fetchone() is not None


BOTTLE_URL_SQL = "'https://fimgs.net/mdimg/perfume-thumbs/375x500.' || p.fragrantica_id || '.jpg'"


def list_query_base(filters: list[str], joins: str = '') -> str:
    where = 'WHERE ' + ' AND '.join(filters) if filters else ''
    return f'''FROM perfumes p JOIN brands b ON b.id=p.brand_id {joins} {where}'''


def market_available(con):
    return has_table(con, 'market_observations') and any(
        r['name'] == 'fragrantica_match_status' for r in con.execute('PRAGMA table_info(perfumes)'))


def fragrantica_rating_sql(available):
    if not available:
        return "", "p.rating", "p.vote_count"
    join = """LEFT JOIN market_observations fr ON p.fragrantica_match_status='matched'
        AND fr.fragrantica_id=CAST(p.fragrantica_id AS INTEGER)
        AND NOT EXISTS (
            SELECT 1 FROM perfumes other WHERE other.fragrantica_id=p.fragrantica_id AND other.id<>p.id
        )
        AND fr.source=(
            SELECT obs.source FROM market_observations obs
            WHERE obs.fragrantica_id=fr.fragrantica_id
              AND obs.source IN ('Fragrantica', 'fragrantica', 'fragrantica_cache')
              AND obs.rating_scale=5 AND obs.rating_value BETWEEN 0 AND 5
            ORDER BY (obs.source='fragrantica_cache'), obs.checked_on DESC, obs.source
            LIMIT 1
        )"""
    return join, "fr.rating_value", "fr.rating_count"


def canonical_perfume_id(con, perfume_id):
    if has_table(con, 'catalog_merges'):
        row = con.execute('SELECT perfume_id FROM catalog_merges WHERE old_id=?', (perfume_id,)).fetchone()
        if row:
            return row['perfume_id']
    return perfume_id


def canonical_note_ids(con, ids):
    if not ids or not has_table(con, 'catalog_note_aliases'):
        return ids
    aliases = dict(con.execute('SELECT old_id,note_id FROM catalog_note_aliases'))
    return list(dict.fromkeys(aliases.get(note_id, note_id) for note_id in ids))


def parse_note_ids(raw: str | None) -> list[int]:
    if not raw:
        return []
    try:
        values = [int(x.strip()) for x in raw.split(',') if x.strip()]
    except ValueError:
        raise HTTPException(422, 'note_ids must be comma-separated integers')
    return list(dict.fromkeys(x for x in values if x > 0))[:30]


@app.get('/api/health')
def health():
    with connect() as con:
        count = con.execute('SELECT COUNT(*) FROM perfumes').fetchone()[0]
        notes = con.execute('SELECT COUNT(*) FROM notes').fetchone()[0]
        photos = con.execute('SELECT COUNT(fragrantica_id) FROM perfumes').fetchone()[0]
        journal = con.execute('SELECT COUNT(*) FROM journal_entries').fetchone()[0]
    return {'ok': True, 'version': '0.3.0-beta.3', 'perfumes': count, 'notes': notes,
            'perfumes_with_photos': photos, 'journal_entries': journal}


@app.get('/api/perfumes')
def list_perfumes(
    q: str = '', brand_id: int | None = None, note_id: int | None = None,
    note_ids: str | None = None, note_match: Literal['all', 'any'] = 'all',
    concentration: str | None = None, family: str | None = None,
    gender: str | None = None, min_ratings: int | None = Query(None, ge=1), min_goldapple_ratings: int | None = Query(None, ge=1),
    sort: Literal['popular', 'rating', 'name', 'name_desc', 'year', 'brand'] = 'popular',
    limit: int = Query(20, ge=1, le=50), offset: int = Query(0, ge=0),
):
    q = q.strip()[:120]
    selected_note_ids = parse_note_ids(note_ids)
    if note_id and note_id not in selected_note_ids:
        selected_note_ids.append(note_id)
    filters: list[str] = []
    args: list[object] = []
    if min_ratings:
        filters.append('p.vote_count >= ?')
        args.append(min_ratings)
    if gender:
        filters.append('p.gender=?')
        args.append(gender.strip())
    if brand_id:
        filters.append('p.brand_id=?')
        args.append(brand_id)
    if concentration:
        filters.append('lower(COALESCE(p.concentration,\'\'))=lower(?)')
        args.append(concentration.strip())
    if family:
        filters.append('''(lower(COALESCE(p.family_ru,''))=lower(?) OR
                           lower(COALESCE(p.secondary_family_ru,''))=lower(?) OR
                           lower(COALESCE(p.family,''))=lower(?) OR
                           lower(COALESCE(p.secondary_family,''))=lower(?))''')
        args.extend([family.strip()] * 4)

    order_map = {
        'popular': "CASE WHEN p.pulse_rank IS NULL THEN 1 ELSE 0 END, p.pulse_rank ASC, CASE WHEN p.vote_count IS NULL THEN 1 ELSE 0 END, p.vote_count DESC, p.popularity_rank ASC, rating DESC, p.name COLLATE NOCASE ASC",
        'rating': "rating DESC, vote_count DESC, p.name COLLATE NOCASE ASC",
        'name': 'p.name COLLATE NOCASE ASC, b.name COLLATE NOCASE ASC',
        'name_desc': 'p.name COLLATE NOCASE DESC, b.name COLLATE NOCASE ASC',
        'year': 'CASE WHEN p.release_year IS NULL THEN 1 ELSE 0 END, p.release_year DESC, p.name COLLATE NOCASE ASC',
        'brand': 'b.name COLLATE NOCASE ASC, p.name COLLATE NOCASE ASC',
    }
    with connect() as con:
        selected_note_ids = canonical_note_ids(con, selected_note_ids)
        if selected_note_ids:
            placeholders = ','.join('?' for _ in selected_note_ids)
            if note_match == 'all':
                filters.append(f'''p.id IN (SELECT perfume_id FROM perfume_notes
                    WHERE note_id IN ({placeholders}) GROUP BY perfume_id
                    HAVING COUNT(DISTINCT note_id)=?)''')
                args.extend(selected_note_ids)
                args.append(len(selected_note_ids))
            else:
                filters.append(f'''EXISTS(SELECT 1 FROM perfume_notes pn
                    WHERE pn.perfume_id=p.id AND pn.note_id IN ({placeholders}))''')
                args.extend(selected_note_ids)
        market = market_available(con)
        rating_join, rating_value, rating_count = fragrantica_rating_sql(market)
        market_join = ''
        if market:
            market_join = """LEFT JOIN market_observations ga ON ga.source='goldapple'
                AND p.fragrantica_match_status='matched' AND ga.fragrantica_id=p.fragrantica_id
                AND NOT EXISTS(SELECT 1 FROM perfumes other WHERE other.fragrantica_id=p.fragrantica_id AND other.id<>p.id)"""
            if sort == 'popular':
                order_map['popular'] = '(ga.rating_count IS NULL), ga.rating_count DESC, ' + order_map['popular']
        if min_goldapple_ratings:
            filters.append('ga.rating_count >= ?' if market_join else '0 >= ?')
            args.append(min_goldapple_ratings)
        order = order_map[sort] + ', p.id'
        if q:
            ranks, rank = catalog_matches(search_entries(con), q)
            variants = '''SELECT v.perfume_id,b.name,v.product_name FROM perfume_variants v
                          JOIN perfumes p ON p.id=v.perfume_id JOIN brands b ON b.id=p.brand_id'''
            if has_table(con, 'catalog_aliases'):
                variants += ' UNION ALL SELECT perfume_id,brand,name FROM catalog_aliases'
            for pid, brand, name in con.execute(variants):
                if pid not in ranks and rank(brand, name):
                    ranks[pid] = 0
            filters.append('p.id IN (SELECT value FROM json_each(?))')
            args.append(json.dumps(list(ranks)))
            con.create_function('search_rank', 1, ranks.get, deterministic=True)
            order = 'search_rank(p.id) DESC, ' + order
        total = con.execute('SELECT COUNT(*) ' + list_query_base(filters, market_join), args).fetchone()[0]
        query = list_query_base(filters, f'{market_join} {rating_join}')
        sql = f'''SELECT p.id,p.name,p.release_year,p.concentration,
                         COALESCE(p.family_ru,p.family) AS family,
                         {BOTTLE_URL_SQL} AS image_url,
                         p.popularity_rank,p.pulse_rank,{rating_value} AS rating,{rating_count} AS vote_count,b.name AS brand
                  {query}
                  ORDER BY {order}
                  LIMIT ? OFFSET ?'''
        items = [dict(row) for row in con.execute(sql, args + [limit, offset]).fetchall()]
    return {'total': total, 'items': items, 'limit': limit, 'offset': offset, 'sort': sort,
            'note_match': note_match, 'selected_note_ids': selected_note_ids}


@app.get('/api/filter-options')
def filter_options():
    # Fixed order from the lightest commonly labelled concentration to the strongest.
    # Elixir is a marketing label rather than a standardized concentration, so it is
    # placed last as a UI convention, not as a chemical-strength claim.
    concentration_order = {
        'eau-fraiche': -1,
        'eau-de-cologne': 0,
        'edc': 0,
        'eau-de-toilette': 1,
        'edt': 1,
        'eau-de-parfum': 2,
        'edp': 2,
        'parfum': 3,
        'pure-parfum': 3,
        'extrait': 4,
        'extrait-de-parfum': 4,
        'extrait parfum': 4,
        'elixir': 5,
        'perfume-oil': 6,
        'solid-perfume': 7,
        'mist-spray': 8,
    }
    with connect() as con:
        concentrations = [r['value'] for r in con.execute(
            "SELECT DISTINCT concentration AS value FROM perfumes WHERE concentration IS NOT NULL AND trim(concentration)<>''")]
        families = [r['value'] for r in con.execute(
            "SELECT DISTINCT COALESCE(family_ru,family) AS value FROM perfumes WHERE COALESCE(family_ru,family) IS NOT NULL AND trim(COALESCE(family_ru,family))<>'' ORDER BY value COLLATE NOCASE")]
    concentrations.sort(key=lambda value: (concentration_order.get(value.casefold(), 99), value.casefold()))
    return {'concentrations': concentrations, 'families': families}


@app.get('/api/perfumes/{perfume_id}')
def perfume_detail(perfume_id: int, identity: OptionalTelegramUser = None):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        market = market_available(con)
        rating_join, rating_value, rating_count = fragrantica_rating_sql(market)
        row = con.execute(f'''SELECT p.*,b.name AS brand,b.country AS brand_country,
                           {BOTTLE_URL_SQL} AS image_url,{rating_value} AS fragrantica_rating,
                           {rating_count} AS fragrantica_vote_count
                           FROM perfumes p JOIN brands b ON b.id=p.brand_id {rating_join} WHERE p.id=?''', (perfume_id,)).fetchone()
        if row is None:
            raise HTTPException(404, 'Perfume not found')
        notes = [dict(x) for x in con.execute('''SELECT n.id,n.name,n.name_ru,n.category,n.category_ru,n.smell,n.smell_ru,n.image_url,
                         pn.pyramid,pn.position FROM perfume_notes pn
                         JOIN notes n ON n.id=pn.note_id WHERE pn.perfume_id=?
                         ORDER BY CASE pn.pyramid WHEN 'top' THEN 0 WHEN 'heart' THEN 1
                         WHEN 'base' THEN 2 ELSE 3 END,pn.position''', (perfume_id,))]
        accords = [dict(x) for x in con.execute('''SELECT a.id,a.name,
                         COALESCE(a.name_ru,a.name) AS name_ru,
                         pa.strength,pa.position
                         FROM perfume_accords pa JOIN accords a ON a.id=pa.accord_id
                         WHERE pa.perfume_id=?
                         ORDER BY COALESCE(pa.position,999),COALESCE(pa.strength,0) DESC,a.name''',
                         (perfume_id,))]
        result = dict(row)
        result['rating'] = result.pop('fragrantica_rating')
        result['vote_count'] = result.pop('fragrantica_vote_count')
        result['market_observations'] = []
        if market and result.get('fragrantica_match_status') == 'matched':
            result['market_observations'] = [dict(r) for r in con.execute('''SELECT source,rating_count,
                rating_value,rating_scale,review_count,source_url,checked_on FROM market_observations
                WHERE fragrantica_id=? AND NOT EXISTS(SELECT 1 FROM perfumes
                WHERE fragrantica_id=? AND id<>?) ORDER BY source''',
                (row['fragrantica_id'], row['fragrantica_id'], perfume_id))]
        result['notes'] = notes
        result['accords'] = accords
        result['is_favorite'] = False
        result['collection_status'] = None
        if identity is not None:
            user_id = catalog_user_id(con, identity)
            result['is_favorite'] = con.execute('SELECT 1 FROM favorites WHERE user_id=? AND perfume_id=?', (user_id, perfume_id)).fetchone() is not None
            collection_row = con.execute('SELECT status FROM collection WHERE user_id=? AND perfume_id=?', (user_id, perfume_id)).fetchone()
            result['collection_status'] = collection_row['status'] if collection_row else None
        result['price_summary'] = [dict(x) for x in con.execute('''SELECT currency,MIN(price) AS min_price,MAX(price) AS max_price
            FROM price_offers WHERE perfume_id=? GROUP BY currency ORDER BY currency''', (perfume_id,))]
    return result


@app.get('/api/perfumes/{perfume_id}/similar')
def similar_perfumes(
    perfume_id: int,
    limit: int = Query(5000, ge=1, le=5000), offset: int = Query(0, ge=0),
    min_note_similarity: float = Query(0.50, ge=0, le=1),
):
    """Retain the directional note filter and rank qualified pairs by shared evidence."""
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        disputed = set()
        if has_table(con, 'catalog_data_review'):
            disputed = {r['perfume_id'] for r in con.execute(
                "SELECT perfume_id FROM catalog_data_review WHERE status='disputed'")}
        if perfume_id in disputed:
            return {'items': [], 'total': 0, 'source_perfume_id': perfume_id,
                    'min_note_similarity': round(min_note_similarity * 100, 1),
                    'message': 'Характеристики этого аромата проверяются. Подбор временно недоступен.'}
        candidates = con.execute(f"""SELECT p.id,p.name,p.release_year,p.concentration,
                    COALESCE(p.family_ru,p.family) AS family,p.popularity_rank,
                    COALESCE(p.secondary_family_ru,p.secondary_family) AS secondary_family,
                    b.name AS brand,{BOTTLE_URL_SQL} AS image_url """ + list_query_base([])).fetchall()
        levels, notes = load_notes(con)
        accords = defaultdict(set)
        for pid, accord in con.execute('SELECT perfume_id,accord_id FROM perfume_accords'):
            accords[pid].add(accord)
        note_names = {r['id']: (r['name_ru'] or r['name']) for r in con.execute('SELECT id,name,name_ru FROM notes')}

    source = next(r for r in candidates if r['id'] == perfume_id)
    left_notes = notes[perfume_id]
    def families(row):
        return {normalize_search(row[key]) for key in ('family', 'secondary_family') if row[key]}
    source_families = families(source)
    scored = []
    for candidate in candidates:
        pid = candidate['id']
        if pid == perfume_id or pid in disputed:
            continue
        right_notes = notes[pid]
        common = left_notes & right_notes
        coverage = len(common) / len(left_notes) if left_notes else 0
        if coverage < min_note_similarity:
            continue
        accord_score = jaccard(accords[perfume_id], accords[pid])
        if not common and not accord_score:
            continue
        note_score, pyramid_coverage = compare_pyramids(levels[perfume_id], levels[pid], left_notes, right_notes)
        concentrations_known = source['concentration'] and candidate['concentration']
        concentration_match = (normalize_search(source['concentration']) == normalize_search(candidate['concentration'])) if concentrations_known else None
        score, evidence = hybrid_score(note_score, pyramid_coverage, accord_score,
                                       jaccard(source_families, families(candidate)), concentration_match)
        scored.append(dict(candidate) | {
            'note_similarity': round(100 * coverage, 1),
            'candidate_note_similarity': round(100 * len(common) / len(right_notes), 1) if right_notes else 0,
            'similarity_score': round(100 * score, 1),
            'evidence_coverage': round(100 * evidence, 1),
            'matched_note_count': len(common), 'source_note_count': len(left_notes),
            'candidate_note_count': len(right_notes),
            'matched_notes': sorted(note_names[n] for n in common),
            'relation_label': 'Похожий аромат',
        })
    scored.sort(key=lambda r: (-r['similarity_score'], -r['evidence_coverage'], -r['note_similarity'],
                               r['brand'].casefold(), r['name'].casefold(), r['id']))
    return {'items': scored[offset:offset + limit], 'source_perfume_id': perfume_id, 'total': len(scored),
            'min_note_similarity': round(min_note_similarity * 100, 1),
            'similarity_method': 'hybrid_pyramid_accords_family_concentration'}


@app.get('/api/perfumes/{perfume_id}/images')
def perfume_images(perfume_id: int):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        image = con.execute(f'''SELECT p.id, {BOTTLE_URL_SQL} AS image_url,
            'Fragrantica' AS source_name, p.fragrantica_url AS source_url,
            NULL AS license, NULL AS author, 'Fragrantica' AS attribution,
            0 AS priority, NULL AS barcode, NULL AS volume_ml
            FROM perfumes p WHERE p.id=?''', (perfume_id,)).fetchone()
    return {'items': [dict(image)] if image['image_url'] else []}


@app.get('/api/notes')
def list_notes(q: str = '', limit: int = Query(100, ge=1, le=500)):
    q = q.strip()[:100]
    with connect() as con:
        conditions = []
        if q:
            con.create_function('note_match', 2, search_ranker(q))
            conditions.append('(note_match(name,name_ru)>0 OR note_match(aliases,aliases_ru)>0)')
        if has_table(con, 'catalog_note_aliases'):
            conditions.append('id NOT IN (SELECT old_id FROM catalog_note_aliases)')
            if q:
                conditions[0] = """(""" + conditions[0] + """ OR EXISTS (SELECT 1
                    FROM catalog_note_aliases a JOIN notes old ON old.id=a.old_id
                    WHERE a.note_id=notes.id AND note_match(old.name,old.name_ru)>0))"""
        where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
        rows = con.execute(f"""SELECT id,name,name_ru,category,category_ru,smell,smell_ru,image_url FROM notes
                        {where} ORDER BY COALESCE(name_ru,name) COLLATE NOCASE LIMIT ?""", (limit,)).fetchall()
    return {'items': [dict(row) for row in rows]}


@app.get('/api/notes/{note_id}')
def note_detail(note_id: int):
    with connect() as con:
        note_id = canonical_note_ids(con, [note_id])[0]
        row = con.execute('''SELECT id,name,name_ru,category,category_ru,origin,smell,smell_ru,aliases,aliases_ru,image_url
                             FROM notes WHERE id=?''', (note_id,)).fetchone()
        if row is None:
            raise HTTPException(404, 'Note not found')
        related = [dict(x) for x in con.execute(f'''SELECT DISTINCT p.id,p.name,p.concentration,
                    COALESCE(p.family_ru,p.family) AS family,b.name AS brand,
                    {BOTTLE_URL_SQL} AS image_url
                    FROM perfume_notes pn JOIN perfumes p ON p.id=pn.perfume_id
                    JOIN brands b ON b.id=p.brand_id
                    WHERE pn.note_id=? ORDER BY p.vote_count DESC,p.popularity_rank ASC LIMIT 12''', (note_id,))]
    result = dict(row)
    result['related_perfumes'] = related
    return result


@app.get('/api/brands')
def brands(q: str = '', limit: int = Query(200, ge=1, le=5000)):
    with connect() as con:
        term = q.strip()[:100]
        con.create_function('brand_search_rank', 2, search_ranker(term, russian=True), deterministic=True)
        rows = con.execute('''SELECT b.id,b.name,b.country,COUNT(p.id) AS perfume_count
                              FROM brands b LEFT JOIN perfumes p ON p.brand_id=b.id
                              WHERE (?='' OR brand_search_rank(b.name,'')>0) GROUP BY b.id
                              ORDER BY perfume_count DESC,b.name COLLATE NOCASE LIMIT ?''',
                           (term, limit)).fetchall()
    return {'items': [dict(row) for row in rows]}


@app.get('/api/profile')
def profile(identity: TelegramUser):
    with connect() as con:
        user_id = catalog_user_id(con, identity)
        favorites = con.execute('SELECT COUNT(*) FROM favorites WHERE user_id=?', (user_id,)).fetchone()[0]
        collection = con.execute('SELECT COUNT(*) FROM collection WHERE user_id=?', (user_id,)).fetchone()[0]
        journal = con.execute('SELECT COUNT(*) FROM journal_entries WHERE user_id=?', (user_id,)).fetchone()[0]
    return {'mode': 'local' if identity == LOCAL_IDENTITY else 'telegram', 'favorites_count': favorites, 'collection_count': collection, 'journal_count': journal}


@app.get('/api/favorites')
def get_favorites(identity: TelegramUser):
    with connect() as con:
        user_id = catalog_user_id(con, identity)
        rating_join, rating_value, rating_count = fragrantica_rating_sql(market_available(con))
        rows = con.execute(f'''SELECT p.id,p.name,p.release_year,p.concentration,COALESCE(p.family_ru,p.family) AS family,
                    {BOTTLE_URL_SQL} AS image_url,b.name AS brand,
                    {rating_value} AS rating,{rating_count} AS vote_count,p.popularity_rank
                    FROM favorites f JOIN perfumes p ON p.id=f.perfume_id
                    JOIN brands b ON b.id=p.brand_id
                    {rating_join} WHERE f.user_id=? ORDER BY f.created_at DESC''', (user_id,)).fetchall()
    return {'items': [dict(row) for row in rows]}


@app.put('/api/favorites/{perfume_id}')
def add_favorite(perfume_id: int, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        user_id = catalog_user_id(con, identity)
        con.execute('INSERT OR IGNORE INTO favorites(user_id,perfume_id) VALUES(?,?)', (user_id, perfume_id))
    return {'ok': True, 'favorite': True}


@app.delete('/api/favorites/{perfume_id}')
def remove_favorite(perfume_id: int, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        user_id = catalog_user_id(con, identity)
        con.execute('DELETE FROM favorites WHERE user_id=? AND perfume_id=?', (user_id, perfume_id))
    return {'ok': True, 'favorite': False}


@app.get('/api/collection')
def get_collection(identity: TelegramUser):
    with connect() as con:
        user_id = catalog_user_id(con, identity)
        rows = con.execute(f'''SELECT p.id,p.name,p.release_year,p.concentration,COALESCE(p.family_ru,p.family) AS family,
                    {BOTTLE_URL_SQL} AS image_url,b.name AS brand,
                    c.status,c.created_at
                    FROM collection c JOIN perfumes p ON p.id=c.perfume_id
                    JOIN brands b ON b.id=p.brand_id
                    WHERE c.user_id=? ORDER BY c.created_at DESC''', (user_id,)).fetchall()
    return {'items': [dict(row) for row in rows]}


@app.put('/api/collection/{perfume_id}')
def set_collection(perfume_id: int, payload: CollectionIn, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        user_id = catalog_user_id(con, identity)
        con.execute('''INSERT INTO collection(user_id,perfume_id,status) VALUES(?,?,?)
                       ON CONFLICT(user_id,perfume_id) DO UPDATE SET status=excluded.status,
                       created_at=CURRENT_TIMESTAMP''', (user_id, perfume_id, payload.status))
    return {'ok': True, 'status': payload.status}


@app.delete('/api/collection/{perfume_id}')
def clear_collection(perfume_id: int, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, perfume_id)
        user_id = catalog_user_id(con, identity)
        con.execute('DELETE FROM collection WHERE user_id=? AND perfume_id=?', (user_id, perfume_id))
    return {'ok': True}


@app.get('/api/journal')
def get_journal(identity: TelegramUser):
    with connect() as con:
        user_id = catalog_user_id(con, identity)
        rows = con.execute(f'''SELECT j.id,j.perfume_id,j.impression,j.personal_rating,j.longevity,j.sillage,
                    j.season,j.occasion,j.worn_on,j.created_at,j.updated_at,
                    p.name AS perfume_name,b.name AS brand,
                    {BOTTLE_URL_SQL} AS image_url
                    FROM journal_entries j JOIN perfumes p ON p.id=j.perfume_id
                    JOIN brands b ON b.id=p.brand_id
                    WHERE j.user_id=? ORDER BY COALESCE(j.worn_on,j.created_at) DESC,j.id DESC''', (user_id,)).fetchall()
    return {'items': [dict(row) for row in rows]}


@app.post('/api/journal')
def create_journal(payload: JournalEntryIn, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, payload.perfume_id)
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        user_id = catalog_user_id(con, identity)
        cur = con.execute('''INSERT INTO journal_entries(
                    user_id,perfume_id,impression,personal_rating,longevity,sillage,season,occasion,worn_on)
                    VALUES(?,?,?,?,?,?,?,?,?)''',
                    (user_id,perfume_id,payload.impression.strip(),payload.personal_rating,
                     payload.longevity,payload.sillage,payload.season,payload.occasion,payload.worn_on))
        entry_id = cur.lastrowid
    return {'ok': True, 'id': entry_id}


@app.put('/api/journal/{entry_id}')
def update_journal(entry_id: int, payload: JournalEntryIn, identity: TelegramUser):
    with connect() as con:
        perfume_id = canonical_perfume_id(con, payload.perfume_id)
        user_id = catalog_user_id(con, identity)
        row = con.execute('SELECT id FROM journal_entries WHERE id=? AND user_id=?', (entry_id,user_id)).fetchone()
        if row is None:
            raise HTTPException(404, 'Journal entry not found')
        if not perfume_exists(con, perfume_id):
            raise HTTPException(404, 'Perfume not found')
        con.execute('''UPDATE journal_entries SET perfume_id=?,impression=?,personal_rating=?,longevity=?,
                       sillage=?,season=?,occasion=?,worn_on=?,updated_at=CURRENT_TIMESTAMP
                       WHERE id=? AND user_id=?''',
                    (perfume_id,payload.impression.strip(),payload.personal_rating,payload.longevity,
                     payload.sillage,payload.season,payload.occasion,payload.worn_on,entry_id,user_id))
    return {'ok': True, 'id': entry_id, 'updated': True}


@app.delete('/api/journal/{entry_id}')
def delete_journal(entry_id: int, identity: TelegramUser):
    with connect() as con:
        user_id = catalog_user_id(con, identity)
        cur = con.execute('DELETE FROM journal_entries WHERE id=? AND user_id=?', (entry_id,user_id))
        if cur.rowcount == 0:
            raise HTTPException(404, 'Journal entry not found')
    return {'ok': True, 'deleted': True}


frontend = Path(__file__).resolve().parents[2] / 'frontend'
if (frontend / 'dist/index.html').is_file():
    app.mount('/', StaticFiles(directory=frontend / 'dist', html=True))
