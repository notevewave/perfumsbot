"""Search the catalogue by original names and common Russian spellings."""

from functools import lru_cache
import re
import unicodedata

from .ru_dictionary import transliterate_note


RUSSIAN_BRANDS = {
    'amouage': ('амуаж',),
    'ariana grande': ('ариана гранде',),
    'azzaro': ('аззаро', 'азаро'),
    'burberry': ('берберри', 'барберри'),
    'by kilian': ('килиан', 'бай килиан'),
    'calvin klein': ('кельвин кляйн', 'калвин кляйн'),
    'carolina herrera': ('каролина эррера', 'каролина херрера'),
    'chanel': ('шанель',),
    'chloe': ('хлое', 'хлоэ'),
    'clive christian': ('клайв кристиан',),
    'creed': ('крид',),
    'dior': ('диор',),
    'dolce and gabbana': ('дольче габбана', 'дольче и габбана'),
    'donna karan': ('донна каран',),
    'ex nihilo': ('экс нихило', 'экс нило'),
    'frederic malle editions de parfums': ('фредерик маль', 'фредерик малль'),
    'giorgio armani': ('джорджо армани',),
    'givenchy': ('живанши',),
    'gucci': ('гуччи',),
    'guerlain': ('герлен',),
    'hermes': ('эрмес', 'эрме'),
    'hugo boss': ('хьюго босс', 'хуго босс'),
    'initio parfums prives': ('иницио', 'инитио'),
    'jean paul gaultier': ('жан поль готье', 'жан поль гольтье'),
    'jo malone london': ('джо малон', 'джо малон лондон'),
    'kenzo': ('кензо',),
    'lancome': ('ланком',),
    'le labo': ('ле лабо',),
    'louis vuitton': ('луи виттон', 'луи вюиттон'),
    'maison francis kurkdjian': ('мейсон франсис куркджян', 'мезон франсис куркджян'),
    'maison margiela': ('мейсон маржела', 'мезон маржела', 'мейсон марджела'),
    'maison margiela fragrances': ('мейсон маржела', 'мезон маржела', 'мейсон марджела'),
    'maison martin margiela': ('мейсон маржела', 'мезон маржела', 'мейсон мартин маржела'),
    'marc jacobs': ('марк джейкобс', 'марк якобс'),
    'montblanc': ('монблан',),
    'mugler': ('мюглер', 'муглер'),
    'narciso rodriguez': ('нарсисо родригес',),
    'nishane': ('нишане',),
    'parfums de marly': ('парфюм де марли', 'парфюмс де марли'),
    'paco rabanne': ('пако рабан', 'пако рабанн'),
    'rabanne': ('рабан', 'рабанн'),
    'roja parfums': ('рожа парфам', 'рожа парфюмс', 'роджа парфюмс'),
    'serge lutens': ('серж лютанс', 'серж лутанс'),
    'tom ford': ('том форд',),
    'versace': ('версаче',),
    'victoria s secret': ('виктория сикрет', 'викториас сикрет'),
    'xerjoff': ('ксерджофф', 'ксерджоф'),
    'yves saint laurent': ('ив сен лоран', 'ив сент лоран', 'исл'),
}

RUSSIAN_WORDS = {
    'absolu': 'абсолю', 'baccarat': 'баккара', 'bleu': 'блю', 'blanc': 'блан',
    'blue': 'блю', 'bottle': 'ботл', 'bottled': 'ботлд',
    'chance': 'шанс', 'cherry': 'черри', 'chrome': 'хром', 'club': 'клуб',
    'cool': 'кул', 'eau': 'о', 'elle': 'эль', 'elixir': 'эликсир',
    'eros': 'эрос', 'extrait': 'экстре', 'extreme': 'экстрим', 'fabulous': 'фабьюлос',
    'fireplace': 'файрплейс', 'fleur': 'флер', 'fucking': 'факинг',
    'girl': 'герл', 'good': 'гуд', 'guerlain': 'герлен', 'habit': 'аби',
    'homme': 'ом', 'imagination': 'имаджинейшн', 'intense': 'интенс',
    'jazz': 'джаз', 'jardin': 'жарден', 'light': 'лайт', 'luna': 'луна',
    'maison': 'мейсон', 'midnight': 'миднайт', 'miss': 'мисс', 'most': 'мост',
    'night': 'найт', 'noir': 'нуар', 'oud': 'уд', 'parfum': 'парфам',
    'paradise': 'парадайз', 'poison': 'пуазон', 'pour': 'пур',
    'replica': 'реплика', 'rose': 'роз', 'rouge': 'руж', 'sauvage': 'саваж',
    'soleil': 'солей', 'sunday': 'сандей', 'terre': 'тер', 'the': 'зе',
    'tobacco': 'табако', 'toilette': 'туалет', 'vanilla': 'ваниль',
    'vanille': 'ваниль', 'velvet': 'велвет', 'wanted': 'вонтед',
    'weekend': 'уикенд', 'wood': 'вуд',
}

_CYRILLIC = re.compile(r'[а-яё]')
_DOUBLE_CYRILLIC = re.compile(r'([бвгджзклмнпрстфхцчшщ])\1+')
_RUSSIAN_WORD_VARIANTS = {'клуб': 'клаб', 'мейсон': 'мезон', 'парфам': 'парфюм'}


@lru_cache(maxsize=32768)
def normalize_search(value):
    folded = unicodedata.normalize('NFKD', (value or '').casefold())
    text = ''.join(c for c in folded if not unicodedata.combining(c))
    text = text.replace('œ', 'oe').replace('æ', 'ae').replace('&', ' and ')
    return ' '.join(re.findall(r'[^\W_]+', text))


@lru_cache(maxsize=32768)
def russian_spellings(text):
    words = [RUSSIAN_WORDS.get(word) or transliterate_note(word) for word in text.split()]
    spellings = (
        ' '.join(words),
        ' '.join(_RUSSIAN_WORD_VARIANTS.get(word, word) for word in words),
        transliterate_note(text),
    )
    return tuple(dict.fromkeys(map(normalize_search, spellings)))


def _rank_spelling(term, tokens, brand, name):
    complete = f'{brand} {name}'.strip()
    if term == complete or term == name:
        return 4
    if term == brand or complete.startswith(term):
        return 3
    compact = complete.replace(' ', '')
    return 2 if all(token in compact for token in tokens) else 0


@lru_cache(maxsize=65536)
def _loose_russian(text):
    return _DOUBLE_CYRILLIC.sub(r'\1', text).replace('ь', '').replace('ъ', '')



@lru_cache(maxsize=65536)
def _search_forms(brand, name):
    brand, name = normalize_search(brand), normalize_search(name)
    brands = tuple(dict.fromkeys((brand, *RUSSIAN_BRANDS.get(brand, ()), *russian_spellings(brand))))
    names = (name, *russian_spellings(name))
    if name.startswith('the '):
        names += russian_spellings(name[4:])
    names = tuple(dict.fromkeys(names))
    compact_brands = tuple(b.replace(' ', '') for b in brands)
    compact_names = tuple(n.replace(' ', '') for n in names)
    # Separators avoid matching tokens across unrelated spelling variants.
    combined = '\0'.join(b + n for b in compact_brands for n in compact_names)
    loose = '\0'.join(_loose_russian(form) for form in (*compact_brands, *compact_names))
    return brands, names, combined, loose, compact_brands[0] + compact_names[0]


def _make_ranker(query, russian):
    term = normalize_search(query)
    tokens = term.split()
    use_russian = russian and bool(_CYRILLIC.search(term))
    loose_tokens = [_loose_russian(token) or token for token in tokens] if use_russian else []

    def score(entry):
        if not term:
            return 0
        brand_forms, name_forms, combined, loose, compact = entry
        if not use_russian:
            if any(token not in compact for token in tokens):
                return 0
            return _rank_spelling(term, tokens, brand_forms[0], name_forms[0])
        if not all(token in combined for token in tokens):
            return int(all(token in loose for token in loose_tokens))
        translated = max(_rank_spelling(term, tokens, b, n) for b in brand_forms for n in name_forms)
        if translated:
            return translated
        if all(any(token in form.replace(' ', '') for form in (*brand_forms, *name_forms)) for token in tokens):
            return 2
        return int(all(token in loose for token in loose_tokens))

    @lru_cache(maxsize=32768)
    def rank(brand, name):
        return score(_search_forms(brand, name))

    return rank, score


def search_ranker(query, russian=False):
    return _make_ranker(query, russian)[0]


def catalog_rows(con):
    for pid, brand, name in con.execute('SELECT p.id,b.name,p.name FROM perfumes p JOIN brands b ON p.brand_id=b.id'):
        yield pid, _search_forms(brand, name)


def catalog_matches(entries, query):
    rank, score = _make_ranker(query, True)
    return {pid: value for pid, entry in entries if (value := score(entry))}, rank
