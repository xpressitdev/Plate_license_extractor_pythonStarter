# Common car brands and their models for better matching
VEHICLE_BRANDS = {
    'toyota': [
        'avanza', 'innova', 'fortuner', 'rush', 'alphard', 'calya', 'agya',
        'yaris', 'vios', 'camry', 'corolla', 'altis', 'estima', 'harrier',
        'veloz', 'sienta', 'all new avanza', 'great new avanza', 'all new innova',
        'kijang innova', 'innova reborn', 'fortuner vrz', 'fortuner grx',
        'grand innova', 'kijang', 'new avanza', 'avanza veloz',
        'vellfire', 'land cruiser', 'prado', 'landcruiser prado',
        'land cruiser prado', 'prado vx', 'vellfire zg', 'alphard vellfire',
        'fortuner'  # Added standalone model
    ],
    'honda': [
        'jazz', 'brio', 'civic', 'accord', 'cr-v', 'hrv', 'hr-v', 'br-v', 'mobilio',
        'city', 'freed', 'stream', 'odyssey', 'crv', 'all new jazz', 'jazz rs',
        'new civic', 'civic turbo', 'all new brv', 'new hrv', 'hrv turbo',
        'rs turbo', 'new brio', 'brio rs', 'crv prestige'
    ],
    'daihatsu': [
        'xenia', 'terios', 'ayla', 'sigra', 'gran max', 'granmax', 'luxio', 'sirion',
        'rocky', 'all new xenia', 'great new xenia', 'great xenia', 'new terios',
        'all new terios', 'ayla x', 'sigra r', 'gran max blind van',
        'grand xenia', 'xenia r', 'new ayla'
    ],
    'bmw': [
        '320i', '520i', '530i', 'x1', 'x3', 'x5', 'x7', '318i', '330i',
        'x4', 'x6', '325i', '523i', '528i', '730i', '740i', '320d', '520d',
        'x1 sdrive', 'x3 xdrive', '330i m', '320i sport', '520i luxury',
        '3-series', 'series3', '5-series', '7-series',
        'm3', 'm4', 'm5', 'gran coupe', 'x5m'
    ],
    'subaru': [
        'impreza', 'wrx', 'sti', 'forester', 'outback', 'xv', 'brz',
        'levorg', 'legacy', 'crosstrek', 'wrx sti', 'forester xt',
        'outback premium', 'xv crosstrek'
    ],
    'mg': [
        'zs', 'hs', 'gt', '5', '3', 'zs ev', 'hs phev', 'marvel r',
        'zst', 'pilot', 'hector', 'gloster', 'astor'
    ],
    'kia': [
        'rio', 'picanto', 'seltos', 'sportage', 'carnival', 'sorento',
        'cerato', 'optima', 'all new rio', 'new picanto', 'seltos gt',
        'sportage gt', 'carnival premium', 'stinger', 'forte', 'k5',
        'telluride', 'soul', 'niro'
    ],
    'volkswagen': [
        'golf', 'polo', 'tiguan', 'touareg', 'passat', 'scirocco',
        'beetle', 'arteon', 'tsi', 'golf gti', 'tiguan allspace',
        'polo gti', 'golf r', 'id4', 'id3', 'jetta', 'atlas',
        't-roc', 't-cross', 'caddy'
    ],
    'jeep': [
        'wrangler', 'cherokee', 'grand cherokee', 'compass', 'renegade',
        'gladiator', 'wrangler unlimited', 'rubicon', 'sahara',
        'grand cherokee l', 'trackhawk'
    ],
    'proton': [
        'saga', 'persona', 'iriz', 'exora', 'x50', 'x70',
        'preve', 'suprima', 'gen2', 'waja', 'perdana',
        'saga flx', 'persona elegance'
    ],
    'lexus': [
        'rx', 'nx', 'es', 'ls', 'is', 'gs', 'ux', 'lc', 'rc',
        'rx350', 'nx300', 'es300h', 'ls500h', 'is300', 'gs350',
        'ux200', 'lc500', 'rc350', 'lx', 'gx'
    ],
    'mitsubishi': [
        'xpander', 'pajero', 'outlander', 'mirage', 'triton', 'hvac',
        'delica', 'eclipse', 'cross', 'all new xpander', 'xpander cross',
        'pajero sport', 'new pajero', 'outlander phev', 'pajero exceed',
        'montero', 'montero sport'
    ],
    'land rover': [
        'defender', 'range rover', 'discovery', 'evoque', 'velar',
        'defender 90', 'defender 110', 'range rover sport',
        'discovery sport', 'range rover evoque', 'range rover velar'
    ],
    'porsche': [
        '911', 'cayenne', 'panamera', 'macan', 'cayman', 'boxster',
        'taycan', '718', '911 carrera', '911 turbo', 'cayenne coupe',
        'panamera turbo', 'macan gts', 'cayman gt4'
    ],
    'dodge': [
        'challenger', 'charger', 'durango', 'ram', 'journey',
        'challenger srt', 'charger srt', 'durango srt', 'ram 1500',
        'challenger hellcat', 'charger hellcat'
    ],
    'citroen': [
        'c3', 'c4', 'c5', 'berlingo', 'c3 aircross', 'c5 aircross',
        'grand c4', 'ds3', 'ds4', 'ds5', 'c4 cactus', 'c5 x',
        'spacetourer', 'dispatch'
    ],
    'suzuki': [  # Added Suzuki
        'vitara', 'swift', 'ertiga', 'ignis', 'baleno', 'jimny', 'sx4',
        'grand vitara', 'escudo', 'apv', 'carry', 'xl7', 'aerio',
        'new vitara', 'vitara brezza', 'swift sport', 'new swift'
    ],
    'nissan': [  # Added Nissan
        'x-trail', 'xtrail', 'serena', 'grand livina', 'livina', 'terra',
        'kicks', 'juke', 'leaf', 'navara', 'teana', 'elgrand', 'murano',
        'patrol', 'qashqai', 'almera', 'march', 'note', 'sylphy'
    ],
    'perodua': [  # Added Perodua
        'myvi', 'axia', 'bezza', 'aruz', 'ativa', 'alza', 'viva',
        'kelisa', 'kancil', 'kenari', 'rusa', 'kembara', 'nautica',
        'new myvi', 'myvi gt', 'axia style', 'bezza premium'
    ],
    'audi': [  # Previous Audi models remain unchanged
        'a1', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'q2', 'q3',
        'q5', 'q7', 'q8', 'tt', 'r8', 'rs3', 'rs4', 'rs5', 'rs6',
        's3', 's4', 's5', 's6', 'e-tron', 'sq5', 'sq7'
    ],
    'haval': [  # Added Haval
        'h6', 'h2', 'h4', 'h7', 'h8', 'h9', 'jolion', 'big dog',
        'h6 gt', 'h6 hybrid', 'h6 ultra', 'h6 gt ultra', 'h6 lux',
        'jolion ultra', 'jolion lux', 'jolion s', 'h6 premium'
    ]
}

def normalize_brand_name(brand):
    """Normalize brand names for better matching."""
    brand = brand.lower().strip()
    brand_mapping = {
        'vw': 'volkswagen',
        'volks': 'volkswagen',
        'volkwagen': 'volkswagen',
        'volkswagon': 'volkswagen',
        'veedub': 'volkswagen',
        'landrover': 'land rover',
        'range': 'land rover',
        'rangerover': 'land rover',
        'range-rover': 'land rover',
        'landrov': 'land rover',
        'porche': 'porsche',
        'porsch': 'porsche',
        'porshe': 'porsche',
        'lexus/lex': 'lexus',
        'lex': 'lexus',
        'sub': 'subaru',
        'subi': 'subaru',
        'mgmg': 'mg',
        'mg motor': 'mg',
        'morris': 'mg',
        'kiamotor': 'kia',
        'kia motors': 'kia',
        'jeep/jp': 'jeep',
        'jp': 'jeep',
        'chrysler': 'jeep',
        'prot': 'proton',
        'protn': 'proton',
        'citr': 'citroen',
        'citron': 'citroen',
        'dodg': 'dodge',
        'ram': 'dodge',
        'challenger': 'dodge',
        'mercy': 'mercedes',
        'mercedez': 'mercedes',
        'benz': 'mercedes',
        'mercy-benz': 'mercedes',
        'merci': 'mercedes',
        'mercys': 'mercedes',
        'mercedes-benz': 'mercedes',
        'mercy benz': 'mercedes',
        'merc': 'mercedes',
        'mercedes amg': 'mercedes',
        'marcedes': 'mercedes',
        'mersedes': 'mercedes',
        'mbenz': 'mercedes',
        'merci': 'mercedes',
        'mercedez-benz': 'mercedes',
        'marcedes-bens': 'mercedes',
        'm-benz': 'mercedes',
        'mercedesbenz': 'mercedes',
        'toyota/tyt': 'toyota',
        'toyota/toy': 'toyota',
        'tyt': 'toyota',
        'toy': 'toyota',
        'all new toyota': 'toyota',
        'toyota new': 'toyota',
        'toyyta': 'toyota',
        'toyta': 'toyota',
        'toyotta': 'toyota',
        'toyoda': 'toyota',
        'toiota': 'toyota',
        'toyot': 'toyota',
        'honda/hda': 'honda',
        'hda': 'honda',
        'hond': 'honda',
        'hounda': 'honda',
        'honnda': 'honda',
        'hondah': 'honda',
        'h.o.n.d.a': 'honda',
        'all new honda': 'honda',
        'honda new': 'honda',
        'bee-em': 'bmw',
        'beemw': 'bmw',
        'b.m.w': 'bmw',
        'bmv': 'bmw',
        'bee em': 'bmw',
        'beem': 'bmw',
        'beemer': 'bmw',
        'bimmer': 'bmw',
        'bmwe': 'bmw',
        'szk': 'suzuki',
        'suz': 'suzuki',
        'suzuki/szk': 'suzuki',
        'nissan/nsn': 'nissan',
        'nsn': 'nissan',
        'nisan': 'nissan',
        'perodua/p2': 'perodua',
        'p2': 'perodua',
        'p2/perodua': 'perodua',
        'per': 'perodua',
        'prd': 'perodua',
        'audi/aud': 'audi',
        'aud': 'audi',
        'audicar': 'audi',
        'fortuner': 'toyota',
        'civic': 'honda',
        'vitara': 'suzuki',
        'swift': 'suzuki',
        'xtrail': 'nissan',
        'x-trail': 'nissan',
        'myvi': 'perodua',
        'axia': 'perodua',
        'all new': '',
        'new': '',
        'the': '',
        'type': '',
        'series': '',
        'all': '',
        'car': '',
        'store': '',
        'dealer': '',
        'my': '',
        'vs': '',
        'better': '',
        'than': '',
        'on': '',
        'track': '',
        'drag': '',
        'race': '',
        '*': '',
        '!': '',
        '.': '',
        '-': ' ',
        'havl': 'haval',
        'hval': 'haval',
        'haval/hvl': 'haval',
        'hvl': 'haval',
        'great wall': 'haval',
        'greatwall': 'haval',
        'h6': 'haval'
    }
    return brand_mapping.get(brand, brand)

def get_brand_models(brand):
    """Get list of models for a given brand."""
    brand = normalize_brand_name(brand)
    models = VEHICLE_BRANDS.get(brand, [])
    # Convert all models to lowercase for case-insensitive matching
    return [model.lower() for model in models]

# Common patterns for license plate numbers
LICENSE_PLATE_PATTERNS = [
    # Basic formats without case sensitivity
    r'(?i)(?:^|\s)([BK][A-Z]{0,2}\d{1,4})(?:\s|$)',  # Matches B123, BC8, BAC4455

    # Handle spaces and hyphens between parts
    r'(?i)(?:^|\s)([BK][-\s]*[A-Z]{0,2}[-\s]*\d{1,4})(?:\s|$)',

    # Match at end of string
    r'(?i)(?:^|\s)([BK][A-Z]{0,2}\d{1,4})$',

    # More specific patterns for common formats
    r'(?i)(?:^|\s)([BK]\d{1,4})(?:\s|$)',            # B123
    r'(?i)(?:^|\s)([BK][A-Z]\d{1,4})(?:\s|$)',       # BC8, KA9999
    r'(?i)(?:^|\s)([BK][A-Z]{2}\d{1,4})(?:\s|$)',    # BAH4480, KPC123
]