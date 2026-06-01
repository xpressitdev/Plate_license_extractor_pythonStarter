import re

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
        'fortuner', 'hilux', 'hilux revo', 'hilux d-cab', 'hilux double cabin',
        'vellfire royal lounge', 'vellfire golden eyes', 'vellfire zg',
        'hilux single cabin', 'hilux v', 'hilux g', 'vellfire executive lounge',
        # Adding more Toyota models with their variants
        'vios', 'vios g', 'vios e', 'vios trd', 'new vios',
        'corolla', 'corolla altis', 'corolla cross', 'corolla hybrid',
        'alphard', 'alphard royal lounge', 'alphard executive lounge',
        'alphard luxury', 'alphard hybrid', 'alphard g', 'alphard x'
    ],
    'honda': [
        'jazz', 'brio', 'civic', 'accord', 'cr-v', 'hrv', 'hr-v', 'br-v', 'mobilio',
        'city', 'freed', 'stream', 'odyssey', 'crv', 'all new jazz', 'jazz rs',
        'new civic', 'civic turbo', 'all new brv', 'new hrv', 'hrv turbo',
        'rs turbo', 'new brio', 'brio rs', 'crv prestige'
    ],
    'mazda': [
        'mazda2', 'mazda3', 'mazda6', 'cx-3', 'cx-30', 'cx-5', 'cx-8', 'cx-9',
        'mx-5', 'bt-50', 'rx-8', 'cx 3', 'cx 30', 'cx 5', 'cx 8', 'cx 9',
        'mazda 2', 'mazda 3', 'mazda 6', 'mx 5', 'rx 8', 'bt 50',
        'sport', 'touring', 'grand touring', 'signature'
    ],
    'hyundai': [
        'tucson', 'santa fe', 'kona', 'palisade', 'creta', 'i20', 'i30',
        'accent', 'elantra', 'sonata', 'ioniq', 'veloster', 'stargazer',
        'venue', 'ix35', 'genesis', 'avante', 'grand i10', 'new tucson',
        'santa fe xl', 'kona electric', 'ioniq 5', 'ioniq 6'
    ],
    'mitsubishi': [
        'xpander', 'pajero', 'outlander', 'mirage', 'triton', 'hvac',
        'delica', 'eclipse', 'cross', 'all new xpander', 'xpander cross',
        'pajero sport', 'new pajero', 'outlander phev', 'pajero exceed',
        'montero', 'montero sport', 'asx', 'lancer', 'evolution',
        'eclipse cross', 'attrage', 'galant', 'grandis'
    ],
    'volkswagen': [
        'golf', 'polo', 'tiguan', 'touareg', 'passat', 'scirocco',
        'beetle', 'arteon', 'tsi', 'golf gti', 'tiguan allspace',
        'polo gti', 'golf r', 'id4', 'id3', 'jetta', 'atlas',
        't-roc', 't-cross', 'caddy', 'amarok', 'multivan',
        'teramont', 'touran', 'sharan', 'id buzz'
    ],
    'mini': [
        'cooper', 'cooper s', 'clubman', 'countryman', 'paceman',
        'john cooper works', 'convertible', 'hardtop', '3-door',
        '5-door', 'electric', 'jcw', 'cooper se', 'cooper sd',
        'one', 'roadster', 'coupe', 'cabrio'
    ],
    'kia': [
        'rio', 'picanto', 'seltos', 'sportage', 'carnival', 'sorento',
        'cerato', 'optima', 'all new rio', 'new picanto', 'seltos gt',
        'sportage gt', 'carnival premium', 'stinger', 'forte', 'k5',
        'telluride', 'soul', 'niro', 'ev6', 'k3', 'k8', 'mohave',
        'carens', 'sonet', 'carnival grand limousine', 'carnival hi-limousine',
        'carnival prestige', 'carnival platinum', 'carnival signature',
        'carnival executive', 'carnival royale', 'carnival vip'
    ],
    'ford': [
        'ranger', 'everest', 'mustang', 'focus', 'fiesta', 'ecosport',
        'expedition', 'escape', 'explorer', 'bronco', 'f-150', 'raptor',
        'territory', 'edge', 'mondeo', 'gt', 'mach-e', 'puma',
        'ranger wildtrak', 'ranger raptor', 'bronco sport'
    ],
    'suzuki': [
        'vitara', 'swift', 'ertiga', 'ignis', 'baleno', 'jimny', 'sx4',
        'grand vitara', 'escudo', 'apv', 'carry', 'xl7', 'aerio',
        'new vitara', 'vitara brezza', 'swift sport', 'new swift',
        's-cross', 'xl-7', 'apv arena', 'karimun', 'wagon r',
        'inazuma', 'katana'
    ],
    'land rover': [
        'defender', 'range rover', 'discovery', 'evoque', 'velar',
        'defender 90', 'defender 110', 'range rover sport',
        'discovery sport', 'range rover evoque', 'range rover velar',
        'range rover vogue', 'sport autobiography', 'hse', 'se',
        'first edition', 'landmark', 'svr', 'westminster'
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
    'lexus': [
        'rx', 'nx', 'es', 'ls', 'is', 'gs', 'ux', 'lc', 'rc',
        'rx350', 'nx300', 'es300h', 'ls500h', 'is300', 'gs350',
        'ux200', 'lc500', 'rc350', 'lx', 'gx'
    ],
    'jeep': [
        'wrangler', 'cherokee', 'grand cherokee', 'compass', 'renegade',
        'gladiator', 'wrangler unlimited', 'rubicon', 'sahara',
        'grand cherokee l', 'trackhawk', 'wrangler sport', 'wrangler rubicon',
        'wrangler sahara', 'wrangler unlimited sport', 'wrangler unlimited rubicon',
        'wrangler jk', 'wrangler jl', 'wrangler 2-door', 'wrangler 4-door',
        'rubicon 392', 'wrangler 4xe', 'wrangler moab'
    ],
    'proton': [
        'saga', 'persona', 'iriz', 'exora', 'x50', 'x70',
        'preve', 'suprima', 'gen2', 'waja', 'perdana',
        'saga flx', 'persona elegance'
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
    'haval': [
        'h6', 'h2', 'h4', 'h7', 'h8', 'h9', 'jolion', 'big dog',
        'h6 gt', 'h6 hybrid', 'h6 ultra', 'h6 gt ultra', 'h6 lux',
        'jolion ultra', 'jolion lux', 'jolion s', 'h6 premium',
        'h6 gt lux', 'h6 gt premium'
    ],
    'nissan': [
        'x-trail', 'xtrail', 'livina', 'grand livina', 'serena', 'terra',
        'kicks', 'note', 'note aura', 'elgrand', 'patrol', 'navara',
        'grand livina', 'serena highway star', 'serena autech', 'x-trail hybrid',
        'x-trail sport style', 'kicks e-power', 'livina xr', 'livina xv',
        'terra ve', 'terra vl', 'serena e-power', 'note e-power', 'march',
        'juke', 'teana', 'murano'
    ],
    'audi': [
        'a1', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'q2', 'q3', 'q5', 'q7', 'q8',
        'tt', 'r8', 'e-tron', 'etron', 's3', 's4', 's5', 'rs3', 'rs5', 'rs6',
        'rs7', 'sq5', 'sq7', 'a4 avant'
    ],
    'jaguar': [
        'xe', 'xf', 'xj', 'f-pace', 'e-pace', 'i-pace', 'f-type', 'fpace',
        'epace', 'ipace', 'ftype', 'xk', 'xfr'
    ],
    'skoda': [
        'octavia', 'superb', 'kodiaq', 'karoq', 'fabia', 'rapid', 'kamiq',
        'scala', 'kushaq', 'slavia', 'enyaq'
    ],
    'chevrolet': [
        'captiva', 'trax', 'spin', 'aveo', 'cruze', 'colorado', 'trailblazer',
        'spark', 'orlando', 'camaro', 'tahoe', 'corvette', 'suburban',
        'silverado', 'blazer', 'equinox'
    ],
    'volvo': [
        'xc40', 'xc60', 'xc90', 's60', 's90', 's80', 'v40', 'v60', 'v90',
        'c40', 'c30', 'xc70'
    ],
    'peugeot': [
        '2008', '3008', '5008', '208', '308', '508', '408', 'partner',
        'rifter', 'traveller', 'expert', '108', '207', '307', '407'
    ]
}

def normalize_brand_name(brand):
    """Normalize brand names for better matching."""
    brand = brand.lower().strip()

    # First check for multi-word brand names
    multi_word_brands = {
        'great wall': 'haval',
        'great wall motors': 'haval',
        'great-wall': 'haval',
        'great wall motor': 'haval',
        'gwm haval': 'haval',
        'gwm': 'haval',
        'wall motors': 'haval',
        'mini cooper': 'mini',
        'land rover': 'land rover',
        'range rover': 'land rover',
        'jeep wrangler': 'jeep',
        'jeep cherokee': 'jeep',
        'jeep gladiator': 'jeep',
        'kia motors': 'kia'
    }

    # Check for exact multi-word matches first
    for key, value in multi_word_brands.items():
        if brand == key:
            return value

    # Then try partial matches for multi-word brands
    for key, value in multi_word_brands.items():
        if key in brand:
            return value

    # Single word brand mappings
    brand_mapping = {
        'vw': 'volkswagen',
        'volks': 'volkswagen',
        'volkwagen': 'volkswagen',
        'volkswagon': 'volkswagen',
        'veedub': 'volkswagen',
        'volswagen': 'volkswagen',
        'volk': 'volkswagen',

        'minicooper': 'mini',
        'mini-cooper': 'mini',
        'cooper': 'mini',

        'mzd': 'mazda',
        'mazd': 'mazda',
        'mz': 'mazda',

        'hyunday': 'hyundai',
        'hundai': 'hyundai',
        'hunday': 'hyundai',
        'hyundae': 'hyundai',

        'mitsu': 'mitsubishi',
        'mitsubitshi': 'mitsubishi',
        'mitsubisi': 'mitsubishi',
        'mits': 'mitsubishi',

        'kiamotor': 'kia',
        'kiamotors': 'kia',
        'kya': 'kia',

        'frd': 'ford',
        'szk': 'suzuki',
        'suski': 'suzuki',

        'landrover': 'land rover',
        'landrov': 'land rover',
        'landrv': 'land rover',
        'lndrover': 'land rover',
        'lr': 'land rover',
        'rr': 'land rover',
        'rrover': 'land rover',

        'porche': 'porsche',
        'porsch': 'porsche',
        'porshe': 'porsche',

        'havl': 'haval',
        'hval': 'haval',
        'hvl': 'haval',
        'h6': 'haval',
        'bh3': 'haval',

        # Common words to remove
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
        '-': ' '
    }

    return brand_mapping.get(brand, brand)

def get_brand_models(brand):
    """Get list of models for a given brand."""
    brand = normalize_brand_name(brand)
    models = VEHICLE_BRANDS.get(brand, [])
    # Convert all models to lowercase for case-insensitive matching
    return [model.lower() for model in models]

# Additional brand aliases / common misspellings used for direct matching.
# These supplement the mapping built inside the processor.
BRAND_ALIASES = {
    'vw': 'volkswagen',
    'volks': 'volkswagen',
    'rangerover': 'land rover',
    'range rover': 'land rover',
    'landrover': 'land rover',
    'rrover': 'land rover',
    'rr': 'land rover',
    'chevy': 'chevrolet',
    'chevorlet': 'chevrolet',
    'jaguar': 'jaguar',
    'audi': 'audi',
    'skoda': 'skoda',
    'volvo': 'volvo',
    'peugeot': 'peugeot',
    'peugot': 'peugeot',
    'jimmy': 'suzuki',
    'sirocco': 'volkswagen',
    'scirocco': 'volkswagen',
    'wigo': 'toyota',
}

# Model tokens that are too generic/ambiguous to reliably imply a single brand.
# These are excluded when auto-building the model -> brand inference map.
AMBIGUOUS_MODEL_TOKENS = {
    'sport', 'touring', 'grand touring', 'signature', 'cross', 'series',
    'coupe', 'convertible', 'hardtop', 'sedan', 'luxury', 'hybrid', 'premium',
    'prestige', 'platinum', 'executive', 'vip', 'royale', 'deluxe', 'limited',
    'one', 'gt', 'se', 'hse', 'svr', 'sti', 'wrx', 'evolution', 'cross',
    'type', 'new', 'all new', 'roadster', 'cabrio', 'electric', '3-door',
    '5-door', 'first edition', 'landmark', 'westminster', 'autobiography',
    'pilot', 'note', 'march', 'spin', 'spark', 'rapid', 'soul', 'venue',
}


def build_model_to_brand_map():
    """Build a model -> brand lookup from VEHICLE_BRANDS for brand inference.

    Skips ambiguous/generic tokens and very short multi-brand tokens so a
    model-only note (e.g. "VIOS", "ALPHARD") can imply its brand. Tokens that
    map to more than one brand are dropped to avoid wrong inferences.
    """
    counts = {}
    owners = {}
    for brand, models in VEHICLE_BRANDS.items():
        seen = set()
        for model in models:
            m = model.lower().strip()
            if not m or m in AMBIGUOUS_MODEL_TOKENS:
                continue
            # Skip purely numeric model names (e.g. Peugeot 2008/3008): they
            # collide with bare plate-number fragments and cause wrong brands.
            if re.fullmatch(r'\d+', m):
                continue
            # Require enough specificity: length >= 4, or a distinctive
            # letter+digit code (e.g. q7, xc60, a4, x3, k5, h6, i20).
            if len(m) < 4 and not re.match(r'^[a-z]{1,3}-?\d{1,3}$', m):
                continue
            if m in seen:
                continue
            seen.add(m)
            counts[m] = counts.get(m, 0) + 1
            owners[m] = brand
    return {m: owners[m] for m, c in counts.items() if c == 1}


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