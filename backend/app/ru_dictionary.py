"""Deterministic Russian labels for common perfume notes and fragrance families.
Unknown source names are preserved in English rather than mistranslated.
"""
from __future__ import annotations
import re
import unicodedata


def key(value: str | None) -> str:
    value = unicodedata.normalize('NFKD', value or '').casefold()
    value = ''.join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r'[^a-z0-9]+', ' ', value).strip()

NOTE_RU = {
    'absinthe': 'Абсент', 'aerial flower': 'Воздушные цветы', 'african marigold': 'Африканские бархатцы',
    'akigalawood': 'Акигалавуд', 'aldehydes': 'Альдегиды', 'algae': 'Водоросли', 'almond': 'Миндаль',
    'almond milk': 'Миндальное молоко', 'amaretto': 'Амаретто', 'amaryllis': 'Амариллис', 'amber': 'Амбра',
    'ambergris': 'Серая амбра', 'ambrette': 'Амбретта', 'ambroxan': 'Амброксан', 'amyris': 'Амирис',
    'angelica': 'Дягиль', 'animalic notes': 'Анималистические ноты', 'anise': 'Анис', 'apple': 'Яблоко',
    'apple blossom': 'Цвет яблони', 'apricot': 'Абрикос', 'apricot blossom': 'Цвет абрикоса',
    'aquatic accord': 'Акватический аккорд', 'aquatic flowers': 'Водные цветы', 'aromatic notes': 'Ароматические ноты',
    'artemisia': 'Полынь', 'balsam of peru': 'Перуанский бальзам', 'bamboo': 'Бамбук', 'banana': 'Банан',
    'basil': 'Базилик', 'basmati rice': 'Рис басмати', 'bay': 'Лавр', 'beech': 'Бук', 'beeswax': 'Пчелиный воск',
    'benzoin': 'Бензоин', 'bergamot': 'Бергамот', 'birch': 'Берёза', 'birch woods': 'Берёзовая древесина',
    'bitter orange': 'Горький апельсин', 'blackberry': 'Ежевика', 'blackcurrant': 'Чёрная смородина',
    'blackcurrant leaf': 'Лист чёрной смородины', 'black pepper': 'Чёрный перец', 'blood orange': 'Красный апельсин',
    'blueberry': 'Черника', 'bluebell': 'Колокольчик', 'boronia': 'Борония', 'brown sugar': 'Коричневый сахар',
    'buchu': 'Бучу', 'cactus': 'Кактус', 'cade': 'Кадовое дерево', 'calone': 'Калон', 'camphor': 'Камфора',
    'candied citrus': 'Засахаренные цитрусы', 'candied fruits': 'Засахаренные фрукты', 'cannabis': 'Каннабис',
    'caramel': 'Карамель', 'cardamom': 'Кардамон', 'carnation': 'Гвоздика (цветок)', 'carrot': 'Морковь',
    'carrot seed': 'Семена моркови', 'cashmeran': 'Кашмеран', 'cashmere wood': 'Кашемировое дерево',
    'castoreum': 'Кастореум', 'cedar': 'Кедр', 'cedarwood': 'Кедровая древесина', 'cedrat': 'Цедрат',
    'chamomile': 'Ромашка', 'champaca': 'Чампака', 'cherry': 'Вишня', 'cherry blossom': 'Цвет сакуры',
    'chestnut': 'Каштан', 'chocolate': 'Шоколад', 'cinnamon': 'Корица', 'cistus': 'Ладанник',
    'citrus': 'Цитрусы', 'clary sage': 'Шалфей мускатный', 'clove': 'Гвоздика', 'cocoa': 'Какао',
    'coconut': 'Кокос', 'coffee': 'Кофе', 'coriander': 'Кориандр', 'cotton flower': 'Хлопок',
    'cranberry': 'Клюква', 'cucumber': 'Огурец', 'cumin': 'Кумин', 'cyclamen': 'Цикламен',
    'cypress': 'Кипарис', 'davana': 'Давана', 'dill': 'Укроп', 'earth': 'Земля', 'elemi': 'Элеми',
    'eucalyptus': 'Эвкалипт', 'fig': 'Инжир', 'fir': 'Пихта', 'fir balsam': 'Пихтовый бальзам',
    'frankincense': 'Ладан', 'freesia': 'Фрезия', 'gardenia': 'Гардения', 'geranium': 'Герань',
    'ginger': 'Имбирь', 'grapefruit': 'Грейпфрут', 'guaiac wood': 'Гваяковое дерево', 'hazelnut': 'Фундук',
    'heliotrope': 'Гелиотроп', 'honey': 'Мёд', 'hyacinth': 'Гиацинт', 'incense': 'Благовония',
    'iris': 'Ирис', 'orris': 'Корень ириса', 'jasmine': 'Жасмин', 'jasmine sambac': 'Жасмин самбак',
    'juniper': 'Можжевельник', 'labdanum': 'Лабданум', 'lavender': 'Лаванда', 'leather': 'Кожа',
    'lemon': 'Лимон', 'lilac': 'Сирень', 'lily': 'Лилия', 'lily of the valley': 'Ландыш', 'lime': 'Лайм',
    'lotus': 'Лотос', 'magnolia': 'Магнолия', 'mandarin': 'Мандарин', 'mimosa': 'Мимоза', 'mint': 'Мята',
    'moss': 'Мох', 'musk': 'Мускус', 'myrrh': 'Мирра', 'neroli': 'Нероли', 'nutmeg': 'Мускатный орех',
    'oakmoss': 'Дубовый мох', 'orange': 'Апельсин', 'orange blossom': 'Цвет апельсина', 'osmanthus': 'Османтус',
    'oud': 'Уд', 'agarwood': 'Уд (агаровое дерево)', 'patchouli': 'Пачули', 'peach': 'Персик', 'pear': 'Груша',
    'peony': 'Пион', 'pepper': 'Перец', 'petitgrain': 'Петитгрейн', 'pine': 'Сосна', 'pink pepper': 'Розовый перец',
    'plum': 'Слива', 'pomegranate': 'Гранат', 'praline': 'Пралине', 'raspberry': 'Малина', 'red berries': 'Красные ягоды',
    'rose': 'Роза', 'rosewood': 'Палисандр', 'rosemary': 'Розмарин', 'rum': 'Ром', 'saffron': 'Шафран',
    'sage': 'Шалфей', 'salt': 'Соль', 'sandalwood': 'Сандал', 'sea notes': 'Морские ноты', 'smoke': 'Дым',
    'smoked tea': 'Копчёный чай', 'soil': 'Почва', 'star anise': 'Бадьян', 'suede': 'Замша', 'strawberry': 'Клубника',
    'styrax': 'Стиракс', 'sugar': 'Сахар', 'tea': 'Чай', 'thyme': 'Тимьян', 'tiare': 'Тиаре',
    'tobacco': 'Табак', 'toffee': 'Ириска', 'tonka bean': 'Бобы тонка', 'vanilla': 'Ваниль',
    'vetiver': 'Ветивер', 'violet': 'Фиалка', 'violet leaf': 'Лист фиалки', 'whisky': 'Виски',
    'white flowers': 'Белые цветы', 'white musk': 'Белый мускус', 'wisteria': 'Глициния',
    'ylang ylang': 'Иланг-иланг', 'yuzu': 'Юдзу', 'tuberose': 'Тубероза', 'tobacco leaf': 'Табачный лист',
    'pink grapefruit': 'Розовый грейпфрут', 'black tea': 'Чёрный чай', 'green tea': 'Зелёный чай',
    'vanilla absolute': 'Абсолют ванили', 'vanilla orchid': 'Ванильная орхидея', 'white peach': 'Белый персик',
    'red apple': 'Красное яблоко', 'green apple': 'Зелёное яблоко', 'black cherry': 'Чёрная вишня',
    'wild berries': 'Лесные ягоды', 'red fruits': 'Красные фрукты', 'white pepper': 'Белый перец',
    'sichuan pepper': 'Сычуаньский перец', 'pink rose': 'Розовая роза', 'damask rose': 'Дамасская роза',
    'turkish rose': 'Турецкая роза', 'rose water': 'Розовая вода', 'orange peel': 'Апельсиновая цедра',
    'lemon zest': 'Лимонная цедра', 'vanilla bean': 'Стручок ванили', 'cocoa butter': 'Масло какао',
    'almond blossom': 'Цвет миндаля', 'bitter almond': 'Горький миндаль', 'black truffle': 'Чёрный трюфель',
    'truffle': 'Трюфель', 'tarragon': 'Эстрагон', 'verbena': 'Вербена', 'violet petals': 'Лепестки фиалки',
}

CATEGORY_RU = {
    'citrus': 'Цитрусовые', 'fruit': 'Фруктовые', 'fruity': 'Фруктовые', 'floral': 'Цветочные',
    'white floral': 'Белые цветы', 'wood': 'Древесные', 'woods': 'Древесные', 'spice': 'Пряности',
    'aromatic herb': 'Ароматические травы', 'gourmand': 'Гурманские', 'amber': 'Амбровые', 'musk': 'Мускусные',
    'green': 'Зелёные', 'earth & moss': 'Землистые и мшистые', 'smoke & leather': 'Дымные и кожаные',
    'marine & mineral': 'Морские и минеральные', 'resin & incense': 'Смолы и благовония', 'powdery': 'Пудровые',
    'aquatic': 'Акватические', 'herbal': 'Травяные', 'floral & fruity': 'Цветочно-фруктовые',
}


# Additional normalized category keys (key() removes punctuation such as '&').
CATEGORY_RU.update({
    'earth moss': 'Землистые и мшистые',
    'marine mineral': 'Морские и минеральные',
    'resin incense': 'Смолы и благовония',
    'smoke leather': 'Дымные и кожаные',
    'oud': 'Удовые',
})
NOTE_RU.update({
    'creme brulee': 'Крем-брюле',
    'mate': 'Мате',
})

SMELL_RU = {
    'bergamot': 'Свежий цитрусовый запах с лёгкой горчинкой и зелёно-цветочным оттенком.',
    'vanilla': 'Тёплый сладкий, сливочный и мягкий аромат; иногда звучит дымно или бальзамически.',
    'sandalwood': 'Мягкий кремовый древесный аромат с молочными, слегка сладкими оттенками.',
    'patchouli': 'Землистый, древесный и слегка влажный аромат с характерной глубиной.',
    'vetiver': 'Сухой древесно-травяной запах с землистыми, дымными и корневыми оттенками.',
    'rose': 'Цветочный аромат розовых лепестков: от свежего и медового до насыщенного и бархатистого.',
    'jasmine': 'Насыщенный белоцветочный аромат с медовыми, фруктовыми и иногда зелёными оттенками.',
    'musk': 'Мягкий чистый или тёплый кожный аромат, который часто придаёт композиции округлость.',
    'oud': 'Глубокий древесно-смолистый профиль; может быть дымным, животным, сухим или сладковатым.',
    'amber': 'Тёплый смолисто-сладкий аккорд с мягкими ванильными и бальзамическими оттенками.',
    'ambergris': 'Солоноватый, тёплый, слегка морской и кожный профиль.',
    'leather': 'Сухой, тёплый кожаный профиль: от мягкой замши до дымной и терпкой кожи.',
    'cardamom': 'Холодноватая ароматная пряность с цитрусовым, камфорным и сладковатым оттенком.',
    'saffron': 'Сухая тёплая пряность с кожаными, металлическими и слегка медовыми нюансами.',
    'pink pepper': 'Яркий, слегка фруктовый перечный аромат с розоватым и свежим оттенком.',
    'blackcurrant': 'Кисло-сладкий ягодный аромат с зелёной терпкостью и характерной смолистой нотой.',
    'grapefruit': 'Горьковато-свежий цитрусовый аромат с сочной мякотью и терпкой цедрой.',
    'lemon': 'Яркий свежий цитрусовый запах с кисловатой цедрой.',
    'orange blossom': 'Сладкий белоцветочный аромат с медовыми и цитрусовыми оттенками.',
    'neroli': 'Свежий цветочно-цитрусовый аромат цветков горького апельсина.',
    'lavender': 'Чистый травяной цветочный аромат с прохладными и слегка камфорными нюансами.',
    'iris': 'Пудровый, прохладный и мягкий цветочный профиль с древесно-корневыми оттенками.',
    'tuberose': 'Плотный сливочный белоцветочный аромат с зелёными и иногда камфорными нюансами.',
    'tonka bean': 'Сладкий тёплый аромат с оттенками ванили, миндаля, сена и табака.',
    'tobacco': 'Сухой тёплый листовой аромат с медовыми, сенным и слегка дымным оттенками.',
    'oakmoss': 'Влажный зелёный мшистый профиль с землистой и древесной глубиной.',
    'cedarwood': 'Сухой чистый древесный запах, напоминающий стружку карандаша.',
    'cinnamon': 'Тёплый сладковато-пряный аромат с древесным оттенком.',
    'ginger': 'Свежая пряность с цитрусовой остротой и лёгким согревающим оттенком.',
    'coffee': 'Обжаренный кофейный аромат: от сухого и горького до тёплого и кремового.',
    'coconut': 'Сладкий сливочный тропический аромат с молочными оттенками.',
    'fig': 'Мягкий зелёно-фруктовый аромат с молочными и древесными нюансами.',
    'pear': 'Сочный свежий фруктовый запах с мягкой сладостью.',
    'peach': 'Мягкий бархатистый фруктовый аромат с сочной сладостью.',
    'apple': 'Свежий хрустящий фруктовый запах — от зелёной кислинки до спелой сладости.',
}


NOTE_RU.update({
    'black pepper': 'Чёрный перец', 'gaiac wood': 'Гваяковое дерево',
    'bourbon vanilla': 'Бурбонская ваниль', 'bulgarian rose': 'Болгарская роза',
    'cistus': 'Ладанник', 'elemi resin': 'Смола элеми', 'woods': 'Древесные ноты',
    'juniper berry': 'Ягоды можжевельника', 'indonesian patchouli': 'Индонезийские пачули',
    'haitian vetiver': 'Гаитянский ветивер', 'italian bergamot': 'Итальянский бергамот',
    'virginia cedar': 'Виргинский кедр', 'narcissus': 'Нарцисс', 'may rose': 'Майская роза',
    'atlas cedar': 'Атласский кедр', 'cocoa': 'Какао', 'vanilla absolute': 'Абсолют ванили',
    'white blossoms': 'Белые цветы', 'damask rose': 'Дамасская роза',
    'aniseed': 'Семена аниса', 'praline': 'Пралине', 'rose absolute': 'Абсолют розы',
    'citrus fruits': 'Цитрусовые плоды', 'star anise': 'Бадьян', 'tolu balm': 'Толуанский бальзам',
    'jasmine absolute': 'Абсолют жасмина', 'benzoin siam': 'Сиамский бензоин',
    'tonka bean absolute': 'Абсолют бобов тонка', 'orange blossom absolute': 'Абсолют флердоранжа',
    'mysore sandalwood': 'Майсурский сандал', 'citrus notes': 'Цитрусовые ноты',
    'marine notes': 'Морские ноты', 'aquatic notes': 'Акватические ноты',
    'precious woods': 'Ценные породы дерева', 'sicilian lemon': 'Сицилийский лимон',
    'fig leaf': 'Лист инжира', 'grasse jasmine': 'Жасмин из Граса', 'tangerine': 'Танжерин',
    'ambrox': 'Амброкс', 'blond woods': 'Светлая древесина',
    'italian mandarin orange': 'Итальянский мандарин', 'green apple': 'Зелёное яблоко',
    'jasmine sambac absolute': 'Абсолют жасмина самбак', 'australian sandalwood': 'Австралийский сандал',
    'bourbon vanilla absolute': 'Абсолют бурбонской ванили', 'indian sandalwood': 'Индийский сандал',
    'white amber': 'Белая амбра', 'green tea': 'Зелёный чай', 'fruity notes': 'Фруктовые ноты',
    'peppermint': 'Перечная мята', 'florentine iris': 'Флорентийский ирис',
    'orris butter': 'Ирисовое масло', 'provencal lavender': 'Прованская лаванда',
    'green mandarin orange': 'Зелёный мандарин', 'egyptian jasmine': 'Египетский жасмин',
    'tagetes': 'Бархатцы', 'eucalyptus': 'Эвкалипт', 'laurel': 'Лавр',
    'ambrette seed': 'Семена амбретты', 'nagarmotha': 'Нагармота',
    'turkish rose absolute': 'Абсолют турецкой розы', 'orris concrete': 'Конкрет ириса',
    'brazilian rosewood': 'Бразильское розовое дерево', 'orris absolute': 'Абсолют ириса',
    'italian lemon': 'Итальянский лимон', 'white peach': 'Белый персик', 'laotian oud': 'Лаосский уд',
    'white cedar': 'Белый кедр', 'ebony': 'Эбеновое дерево', 'fruits': 'Фрукты',
    'everlasting flower': 'Бессмертник', 'sicilian bergamot': 'Сицилийский бергамот',
    'mugwort': 'Полынь обыкновенная', 'vervain': 'Вербена', 'coconut milk': 'Кокосовое молоко',
    'absinth': 'Абсент', 'egyptian geranium': 'Египетская герань', 'cashmere': 'Кашемир',
    'somalian frankincense': 'Сомалийский ладан', 'bitter almond': 'Горький миндаль',
    'coriander seed': 'Семена кориандра', 'bourbon geranium': 'Бурбонская герань',
    'teakwood': 'Тиковое дерево', 'blossoms': 'Цветы', 'date': 'Финик',
    'blackcurrant bud': 'Почки чёрной смородины', 'rosa centifolia': 'Столепестковая роза',
    'chili': 'Перец чили', 'black amber': 'Чёрная амбра', 'java vetiver': 'Яванский ветивер',
    'fir': 'Пихта', 'guatemala cardamom': 'Гватемальский кардамон',
    'pink grapefruit': 'Розовый грейпфрут', 'red apple': 'Красное яблоко', 'dry woods': 'Сухая древесина',
    'grass': 'Трава', 'egyptian jasmine absolute': 'Абсолют египетского жасмина',
    'bourbon vetiver': 'Бурбонский ветивер', 'french lavender': 'Французская лаванда',
    'labdanum absolute': 'Абсолют лабданума', 'balsam': 'Бальзам', 'leathery notes': 'Кожаные ноты',
    'tunisian orange blossom': 'Тунисский флердоранж', 'tree moss': 'Древесный мох',
    'mace': 'Мускатный цвет', 'black leather': 'Чёрная кожа', 'cocoa absolute': 'Абсолют какао',
    'vanilla orchid': 'Ванильная орхидея', 'white tea': 'Белый чай',
    'calabrian lemon': 'Калабрийский лимон', 'ozonic notes': 'Озоновые ноты',
    'solar note': 'Солнечная нота', 'spearmint': 'Колосистая мята',
    'balsamic notes': 'Бальзамические ноты', 'tuberose absolute': 'Абсолют туберозы',
    'dark chocolate': 'Тёмный шоколад', 'tahitian vanilla': 'Таитянская ваниль',
})


def translate_note(name: str | None) -> str | None:
    return NOTE_RU.get(key(name)) or transliterate_note(name)


def translate_category(category: str | None) -> str | None:
    return CATEGORY_RU.get(key(category))


def smell_ru(name: str | None, category: str | None, source_smell: str | None = None) -> str:
    k = key(name)
    if k in SMELL_RU:
        return SMELL_RU[k]
    cat = translate_category(category) or 'парфюмерные'
    if source_smell:
        # Keep the source description available in English; don't invent a translation.
        return f'Нота относится к группе «{cat.lower()}». Подробное описание исходного профиля доступно в оригинальном названии и описании.'
    return f'Нота из группы «{cat.lower()}». Индивидуальное описание запаха пока не подтверждено.'


def family_ru_from_text(*values: str | None) -> str:
    rules = [
        ('Гурманский', ('gourmand','sweet','vanilla','caramel','chocolate','creamy','praline')),
        ('Древесный', ('woody','wood','sandalwood','cedar','vetiver','oud','patchouli')),
        ('Цветочный', ('floral','flower','rose','jasmine','white bloom','petal','iris','tuberose')),
        ('Амбровый', ('amber','oriental','resin','balsamic','labdanum','benzoin')),
        ('Цитрусовый', ('citrus','citrusy','bergamot','lemon','orange','grapefruit')),
        ('Пряный', ('spicy','spice','pepper','cardamom','cinnamon','saffron')),
        ('Фруктовый', ('fruity','fruit','berry','apple','pear','peach','plum')),
        ('Акватический', ('aquatic','marine','sea','watery','ozonic')),
        ('Фужерный / ароматический', ('fougere','aromatic','lavender','herbal','sage','rosemary')),
        ('Шипровый', ('chypre','moss','oakmoss')),
        ('Кожаный', ('leather','suede','smoky','tobacco','birch tar')),
        ('Зелёный', ('green','leaf','grassy','galbanum')),
        ('Пудровый', ('powdery','violet','heliotrope','orris')),
        ('Мускусный', ('musk','musky')),
    ]
    primary = (values[0] or '').casefold()
    # Prefer the source's primary accord/family when it is a recognised family label.
    for label, tokens in rules:
        if any(token in primary for token in tokens):
            return label
    text = ' '.join(v or '' for v in values).casefold()
    scores = [sum(text.count(token) for token in tokens) for _, tokens in rules]
    best = max(range(len(scores)), key=lambda i: (scores[i], -i))
    return rules[best][0] if scores[best] else 'Смешанное семейство'


CHARACTER_RU = {
    'floral':'цветочный','florals':'цветочные ноты','woody':'древесный','wood':'древесный',
    'fresh':'свежий','citrusy':'цитрусовый','citrus':'цитрусовый','creamy':'сливочный',
    'musky':'мускусный','musk':'мускусный','vanilla':'ванильный','sweet':'сладкий',
    'spicy':'пряный','amber':'амбровый','ambery':'амбровый','powdery':'пудровый',
    'green':'зелёный','fruity':'фруктовый','aromatic':'ароматический','smoky':'дымный',
    'leathery':'кожаный','aquatic':'акватический','marine':'морской','resinous':'смолистый',
    'warm':'тёплый','cool':'прохладный','dry':'сухой','clean':'чистый','soft':'мягкий',
    'bright':'яркий','balsamic':'бальзамический','earthy':'землистый','herbal':'травяной',
    'oriental':'восточный','fruity-floral':'цветочно-фруктовый','salty':'солоноватый',
}

def translate_character(value: str | None) -> str | None:
    if not value:
        return None
    parts = [x.strip() for x in re.split(r'[;,|]', value) if x.strip()]
    translated = [CHARACTER_RU.get(key(x), x) for x in parts]
    return ', '.join(translated[:6]) if translated else None


# Additional Scento material names and common Fragrantica note labels.
NOTE_RU.update({
    'almdudler':'Альмдудлер','amber lily':'Амбровая лилия','amberketal':'Амберкетал','ambermax':'Амбермакс',
    'amberwood':'Амбровая древесина','ambrettolide':'Амбреттолид','ambrocenide':'Амброценид','ambrofix':'Амброфикс',
    'alaskan wood':'Аляскинская древесина','animalic notes':'Анималистические ноты','basil verbena':'Базилик и вербена',
    'black elder':'Бузина','black grape':'Чёрный виноград','black hemlock':'Тсуга','black ink':'Чёрные чернила',
    'blackcurrant liquor':'Ликёр из чёрной смородины','blonde woods':'Светлая древесина','blue ginger':'Голубой имбирь',
    'blue wisteria':'Голубая глициния','bouquet garni':'Букет гарни','broom':'Ракитник','bubble gum':'Жевательная резинка',
    'calophyllum':'Калофиллум','calypsone':'Калипсон','campanula':'Кампанула','candied orange':'Засахаренный апельсин',
    'carambola':'Карамбола','caraway':'Тмин','celery seeds':'Семена сельдерея','cetalox':'Цеталокс',
    'cistus ambrein':'Цистус амбреин','civet':'Циветта','civettone':'Циветтон','clearwood':'Клирвуд',
    'cloudberry':'Морошка','clover':'Клевер','coal':'Уголь','coco de mer':'Коко-де-мер','cognac':'Коньяк',
    'cold spices':'Холодные специи','copaiba balm':'Копайский бальзам','cotton candy':'Сахарная вата','coumarin':'Кумарин',
    'crocus':'Крокус','crystal moss':'Кристаллический мох','creme brulee':'Крем-брюле','curry':'Карри',
    'cut grass':'Скошенная трава','cypriol':'Циприол','daffodil':'Нарцисс','daisy':'Маргаритка','dates':'Финики',
    'datura flower':'Цветок дурмана','dragon fruit':'Питахайя','dried fruits':'Сухофрукты','driftwood':'Плавник',
    'dry timberwood':'Сухая древесина','dry wood':'Сухая древесина','ebony wood':'Эбеновое дерево','embers':'Угли',
    'fennel':'Фенхель','fenugreek':'Пажитник','fern':'Папоротник','fig wood':'Инжирное дерево','flax flower':'Цвет льна',
    'floral notes':'Цветочные ноты','flouve':'Душистый колосок','frangipani':'Франжипани','fresh cotton':'Свежий хлопок',
    'fresh wind':'Свежий ветер','fruit':'Фрукты','galbanum':'Гальбанум','gentian':'Горечавка','georgywood':'Джордживуд',
    'geraniol':'Гераниол','ginger lily':'Имбирная лилия','gingerbread':'Имбирный пряник','goji berry':'Ягода годжи',
    'gourmand accord':'Гурманский аккорд','green leaves':'Зелёные листья','green pear':'Зелёная груша',
    'green watery accord':'Зелёный водный аккорд','griotte syrup':'Сироп из гриота','guava':'Гуава',
    'gunpowder':'Порох','gurjum balsam':'Бальзам гурджум','hawthorn':'Боярышник','hay':'Сено','hedione':'Гедион',
    'heliotropin':'Гелиотропин','hibiscus':'Гибискус','honeysuckle':'Жимолость','hydrangea':'Гортензия',
    'ice cream':'Мороженое','immortelle':'Бессмертник','indole':'Индол','infinium':'Инфиниум','ironwood':'Железное дерево',
    'ivy':'Плющ','kingwood':'Кингвуд','kulfi':'Кульфи','kumquat':'Кумкват','lactones':'Лактоны',
    'laurel leaf':'Лавровый лист','lavandin':'Лавандин','lemon sorbet':'Лимонный сорбет','lemon wood':'Лимонное дерево',
    'lemongrass':'Лемонграсс','lichen':'Лишайник','linden blossom':'Цвет липы','linen':'Лён','lingonberry':'Брусника',
    'liqueur':'Ликёр','liquor':'Алкогольный аккорд','liquorice':'Солодка','litsea':'Литсея','lorenox':'Лоренокс',
    'lovage':'Любисток','lychee':'Личи','macadamia':'Макадамия','mahogany':'Красное дерево','mahonia':'Магония',
    'mahonial':'Махониаль','mandarin leaf':'Лист мандарина','mandora':'Мандора','mango':'Манго',
    'maninka fruit':'Плод манинки','maple':'Клён','marigold':'Бархатцы','marine leather':'Морская кожа',
    'marshmallow':'Зефир','mastic':'Мастика','mate':'Мате','melon':'Дыня','meringue':'Безе',
    'mignonette':'Резеда','milk':'Молоко','milk mousse':'Молочный мусс','mineral accord':'Минеральный аккорд',
    'miracle berry':'Чудо-ягода','monoi':'Монои','mossy stones':'Замшелые камни','muscenone':'Мусценон',
    'muscone':'Мускон','mushroom':'Грибы','myrtle':'Мирт','naseberry':'Саподилла','night blooming jasmine':'Ночной жасмин',
    'olive tree':'Оливковое дерево','oolong tea':'Чай улун','opoponax':'Опопонакс','orcanox':'Орканокс','orchid':'Орхидея',
    'oregano':'Душица','palm date':'Финиковая пальма','palmarosa':'Пальмароза','palo santo':'Пало санто',
    'panna cotta':'Панна-котта','papaya':'Папайя','papaya blossom':'Цвет папайи','papyrus':'Папирус',
    'passion flower':'Пассифлора','passion fruit':'Маракуйя','peach blossom':'Цвет персика','pear blossom':'Цвет груши',
    'pepperwood':'Перечное дерево','persimmon':'Хурма','petalia':'Петалия','pimento':'Пимента','pine needle':'Сосновая хвоя',
    'pine resin':'Сосновая смола','pineapple':'Ананас','pink guava':'Розовая гуава','pittosporum':'Питтоспорум',
    'pomarose':'Помароза','popcorn':'Попкорн','poppy':'Мак','powdery notes':'Пудровые ноты','prickly pear':'Опунция',
    'pumpkin':'Тыква','queen of the night flower':'Царица ночи','quince':'Айва','rangoon creeper':'Комбретум индийский',
    'raspberry blossom':'Цвет малины','red berries':'Красные ягоды','red currant':'Красная смородина','red fruits':'Красные фрукты',
    'red pepper':'Красный перец','red seaweed':'Красные водоросли','resins':'Смолы','rhubarb':'Ревень','rhubarb wood':'Древесина ревеня',
    'rice powder':'Рисовая пудра','rosehip':'Шиповник','rosyfolia':'Розифолия','safraleine':'Сафралеин','salty vanilla':'Солёная ваниль',
    'sand':'Песок','santolina':'Сантолина','satinwood':'Сатиновое дерево','schinus molle':'Перечное дерево шинус молле',
    'sego lily':'Лилия сего','sesame':'Кунжут','shiso':'Шисо','sichuan pepper':'Сычуаньский перец',
    'silk plant blossom':'Цветок шёлкового растения','silk tree flower':'Цветок альбиции','soap bubbles':'Мыльные пузыри',
    'solar salicylate':'Солнечный салицилат','speculoos':'Спекулос','spice':'Специи','spicy notes':'Пряные ноты',
    'styrax':'Стиракс','sweet pea':'Душистый горошек','sycamore wood':'Древесина платана','sylkolide':'Силколид',
    'tanaka wood':'Древесина танака','tarragon':'Эстрагон','tea rose':'Чайная роза','teak wood':'Тиковое дерево',
    'thibetone':'Тибетон','thyme':'Тимьян','tiare':'Тиаре','tiger liana':'Тигровая лиана','tobacco flower':'Цветок табака',
    'toffee':'Ириска','tomato leaf':'Лист томата','transluzone':'Транслузон','transparent wood':'Прозрачная древесина',
    'treemoss':'Древесный мох','tropical fruits':'Тропические фрукты','turkish delight':'Рахат-лукум','turkish rose':'Турецкая роза',
    'turmeric':'Куркума','ultravanil':'Ультраваниль','vegetal accord':'Растительный аккорд','water fruits and flowers':'Водные фрукты и цветы',
    'water lily':'Водяная лилия','white currant':'Белая смородина','white flowers':'Белые цветы','white fur':'Белый мех',
    'white linen':'Белое бельё','white woods':'Светлая древесина','wild berries':'Лесные ягоды','wintergreen':'Гаультерия',
    'wolfwood':'Вулфвуд','wood':'Древесина','woody notes':'Древесные ноты','ylang ylang':'Иланг-иланг',
})

# Better family names for common source labels.
CATEGORY_RU.update({
    'white floral':'Белые цветы','earth & moss':'Землистые и мшистые','smoke & leather':'Дымные и кожаные',
    'marine & mineral':'Морские и минеральные','resin & incense':'Смолы и благовония','aromatic herb':'Ароматические травы',
})
NOTE_RU.update({
    'caviar':'Икра', 'champagne':'Шампанское', 'chantilly':'Крем шантильи', 'nectarine':'Нектарин',
    'oakwood':'Дубовая древесина', 'pistachio':'Фисташка', 'tulip':'Тюльпан', 'vodka':'Водка',
})

TRANSLIT_DIGRAPHS = {
    'shch':'щ','sch':'щ','yo':'ё','zh':'ж','kh':'х','ts':'ц','ch':'ч','sh':'ш','yu':'ю','ya':'я','ph':'ф','th':'т',
}
TRANSLIT_CHARS = {
    'a':'а','b':'б','c':'к','d':'д','e':'е','f':'ф','g':'г','h':'х','i':'и','j':'дж','k':'к','l':'л','m':'м',
    'n':'н','o':'о','p':'п','q':'к','r':'р','s':'с','t':'т','u':'у','v':'в','w':'в','x':'кс','y':'й','z':'з',
}

def transliterate_note(value: str | None) -> str | None:
    """Readable fallback for new English names absent from the curated glossary."""
    if not value:
        return None
    text = value.strip()
    result = []
    for token in re.split(r'(\s+|[-/,&])', text):
        if not token or token.isspace() or token in '-/,&':
            result.append(token)
            continue
        word = token.casefold()
        out = ''
        i = 0
        while i < len(word):
            matched = False
            for digraph, ru in TRANSLIT_DIGRAPHS.items():
                if word.startswith(digraph, i):
                    out += ru; i += len(digraph); matched = True; break
            if not matched:
                out += TRANSLIT_CHARS.get(word[i], word[i]); i += 1
        result.append(out[:1].upper() + out[1:])
    return ''.join(result)


# Russian labels for the main accord taxonomy used by Fragrantica.
ACCORD_RU = {
    'animal': 'Анималистический',
    'chypre': 'Шипровый',
    'creamy': 'Сливочный',
    'fougère': 'Фужерный',
    'fougere': 'Фужерный',
    'gourmand': 'Гурманский',
    'leathery': 'Кожаный',
    'oriental': 'Амбровый',
    'spicy': 'Пряный',
    'synthetic': 'Синтетический',
    'amber': 'Амбровый',
    'ambery': 'Амбровый',
    'animalic': 'Анималистический',
    'aquatic': 'Акватический',
    'aromatic': 'Ароматический',
    'balsamic': 'Бальзамический',
    'beeswax': 'Пчелиный воск',
    'citrus': 'Цитрусовый',
    'citrusy': 'Цитрусовый',
    'earthy': 'Землистый',
    'floral': 'Цветочный',
    'fresh': 'Свежий',
    'fresh spicy': 'Свежий пряный',
    'fruity': 'Фруктовый',
    'green': 'Зелёный',
    'herbal': 'Травяной',
    'leather': 'Кожаный',
    'marine': 'Морской',
    'metallic': 'Металлический',
    'mineral': 'Минеральный',
    'mossy': 'Мшистый',
    'musky': 'Мускусный',
    'ozonic': 'Озоновый',
    'powdery': 'Пудровый',
    'resinous': 'Смолистый',
    'rose': 'Розовый',
    'salty': 'Солёный',
    'smoky': 'Дымный',
    'soft spicy': 'Мягкий пряный',
    'soapy': 'Мыльный',
    'sweet': 'Сладкий',
    'tropical': 'Тропический',
    'vanilla': 'Ванильный',
    'warm spicy': 'Тёплый пряный',
    'white floral': 'Белые цветы',
    'woody': 'Древесный',
    'yellow floral': 'Жёлтые цветы',
    'oud': 'Удовый',
    'patchouli': 'Пачулевый',
    'lavender': 'Лавандовый',
    'vanilla': 'Ванильный',
    'powdery': 'Пудровый',
    'sweet': 'Сладкий',
}

def translate_accord(value: str | None) -> str | None:
    if not value:
        return None
    normalized = key(value)
    return ACCORD_RU.get(normalized) or translate_category(value) or transliterate_note(value)
