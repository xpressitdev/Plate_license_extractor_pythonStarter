# Common car brands and their models for better matching
VEHICLE_BRANDS = {
    'toyota': [
        'avanza', 'innova', 'fortuner', 'rush', 'alphard', 'calya', 'agya',
        'yaris', 'vios', 'camry', 'corolla', 'altis', 'estima', 'harrier',
        'veloz', 'sienta', 'all new avanza', 'great new avanza', 'all new innova',
        'kijang innova', 'innova reborn', 'fortuner vrz', 'fortuner grx',
        'grand innova', 'kijang', 'new avanza', 'avanza veloz'  # Added common variations
    ],
    'honda': [
        'jazz', 'brio', 'civic', 'accord', 'cr-v', 'hrv', 'hr-v', 'br-v', 'mobilio',
        'city', 'freed', 'stream', 'odyssey', 'crv', 'all new jazz', 'jazz rs',
        'new civic', 'civic turbo', 'all new brv', 'new hrv', 'hrv turbo',
        'rs turbo', 'new brio', 'brio rs', 'crv prestige'  # Added common variations
    ],
    'daihatsu': [
        'xenia', 'terios', 'ayla', 'sigra', 'gran max', 'granmax', 'luxio', 'sirion',
        'rocky', 'all new xenia', 'great new xenia', 'great xenia', 'new terios',
        'all new terios', 'ayla x', 'sigra r', 'gran max blind van',
        'grand xenia', 'xenia r', 'new ayla'  # Added common variations
    ],
    'bmw': [
        '320i', '520i', '530i', 'x1', 'x3', 'x5', 'x7', '318i', '330i',
        'x4', 'x6', '325i', '523i', '528i', '730i', '740i', '320d', '520d',
        'x1 sdrive', 'x3 xdrive', '330i m', '320i sport', '520i luxury',
        '3-series', 'series3', '5-series', '7-series',  # Common series variations
        'm3', 'm4', 'm5', 'gran coupe', 'x5m'  # Added M variants
    ],
    'suzuki': [
        'ertiga', 'swift', 'ignis', 'baleno', 'sx4', 'apv', 'carry',
        'xl7', 'jimny', 'all new ertiga', 'ertiga gl', 'new swift', 'swift sport',
        'new baleno', 'all new carry', 'new carry'
    ],
    'mitsubishi': [
        'xpander', 'pajero', 'outlander', 'mirage', 'triton', 'hvac',
        'delica', 'eclipse', 'cross', 'all new xpander', 'xpander cross',
        'pajero sport', 'new pajero', 'outlander phev'
    ],
    'nissan': [
        'grand livina', 'livina', 'x-trail', 'xtrail', 'serena', 'terra', 'kicks', 'mirano',
        'juke', 'teana', 'all new livina', 'new xtrail', 'serena highway star',
        'all new serena', 'kicks e-power'
    ],
    'mercedes': [
        'a-class', 'c-class', 'e-class', 's-class', 'gla', 'glc', 'gle',
        'c200', 'c300', 'e200', 'e300', 'cla', 'cls', 'c180', 'c220',
        'c250', 'e220', 'e250', 'e350', 'a200', 'a180', 'c200 amg', 'c300 amg',
        'gla200', 'glc300', 'gle400', 'c200k', 'c250 amg'
    ],
    'mini': [
        'cooper', 'cooperone', 'countryman', 'clubman', 'cabrio', 
        'paceman', 'roadster', 'cooper s', 'john cooper', 'cooper works',
        'cooper s countryman', 'cooper sd', 'john cooper works'
    ],
    'audi': [
        'a1', 'a3', 'a4', 'a5', 'a6', 'q3', 'q5', 'q7', 'tt',
        'rs3', 'rs4', 'rs6', 's3', 's4', 's5', 'sq5', 'a4 tfsi',
        'q5 sportback', 'a3 sportback', 'q3 sportback'
    ],
    'renault': [
        'scenic', 'koleos', 'duster', 'captur', 'megane', 'clio',
        'kadjar', 'talisman', 'new koleos', 'koleos signature',
        'captur iconic', 'megane rs'
    ],
    'kia': [
        'rio', 'picanto', 'seltos', 'sportage', 'carnival', 'sorento',
        'cerato', 'optima', 'all new rio', 'new picanto', 'seltos gt',
        'sportage gt', 'carnival premium'
    ],
    'mazda': [
        '2', '3', '6', 'cx-3', 'cx-5', 'cx-9', 'biante', 'cx-30',
        'mx-5', 'cx3', 'cx5', 'cx9', 'mazda2', 'mazda3', 'mazda6',
        'mazda 2 sport', 'mazda 3 sport', 'cx5 gt'
    ],
    'hyundai': [
        'tucson', 'santa fe', 'santafe', 'kona', 'palisade', 'i20', 'i30',
        'ioniq', 'creta', 'all new tucson', 'new santa fe', 'kona electric',
        'palisade signature', 'ioniq electric'
    ],
    'volkswagen': [
        'golf', 'polo', 'tiguan', 'touareg', 'passat', 'scirocco',
        'beetle', 'arteon', 'tsi', 'golf gti', 'tiguan allspace',
        'polo gti', 'golf r'
    ]
}

def normalize_brand_name(brand):
    """Normalize brand names for better matching."""
    brand = brand.lower().strip()
    brand_mapping = {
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
        'toyota/tyt': 'toyota',
        'toyota/toy': 'toyota',
        'tyt': 'toyota',
        'toy': 'toyota',
        'all new toyota': 'toyota',
        'toyota new': 'toyota',
        'honda/hda': 'honda',
        'hda': 'honda',
        'hond': 'honda',
        'all new honda': 'honda',
        'honda new': 'honda',
        'suzuki/szk': 'suzuki',
        'szk': 'suzuki',
        'suz': 'suzuki',
        'all new suzuki': 'suzuki',
        'suzuki new': 'suzuki',
        'daihatsu/dht': 'daihatsu',
        'dht': 'daihatsu',
        'daih': 'daihatsu',
        'daihat': 'daihatsu',
        'all new daihatsu': 'daihatsu',
        'daihatsu new': 'daihatsu',
        'nissan/nsn': 'nissan',
        'nsn': 'nissan',
        'niss': 'nissan',
        'all new nissan': 'nissan',
        'nissan new': 'nissan',
        'bmw/bmw': 'bmw',
        'cooperone': 'mini',
        'cooper': 'mini',
        'minicooper': 'mini',
        'mini cooper': 'mini',
        'mini-cooper': 'mini',
        'john cooper': 'mini',
        'mazda/mzd': 'mazda',
        'mzd': 'mazda',
        'maz': 'mazda',
        'all new mazda': 'mazda',
        'mazda new': 'mazda',
        'vw': 'volkswagen',
        'volkswagon': 'volkswagen',
        'volks': 'volkswagen',
        'all new vw': 'volkswagen',
        'vw new': 'volkswagen',
        'hyundai/hyu': 'hyundai',
        'hyu': 'hyundai',
        'hyun': 'hyundai',
        'all new hyundai': 'hyundai',
        'hyundai new': 'hyundai',
        'mitsubishi/mit': 'mitsubishi',
        'mit': 'mitsubishi',
        'mits': 'mitsubishi',
        'mitsu': 'mitsubishi',
        'all new mitsubishi': 'mitsubishi',
        'mitsubishi new': 'mitsubishi',
        'kia/kia': 'kia',
        'porsche': 'porsche',
        'pors': 'porsche',
        'porche': 'porsche',
        'peugeot': 'peugeot',
        'peug': 'peugeot',
        'jeep': 'jeep',
        'chevrolet': 'chevrolet',
        'chevy': 'chevrolet',
        'chev': 'chevrolet',
        'landrover': 'land rover',
        'land-rover': 'land rover',
        'range rover': 'land rover',
        'range-rover': 'land rover',
        'toyotta': 'toyota',
        'toyoda': 'toyota',
        'toyta': 'toyota',
        'toyot': 'toyota',
        'tyta': 'toyota',
        'toyt': 'toyota',
        'hondda': 'honda',
        'hondan': 'honda',
        'hoda': 'honda',
        'hnda': 'honda',
        'dhat': 'daihatsu',
        'dahatsu': 'daihatsu',
        'daihatzu': 'daihatsu',
        'daihatshu': 'daihatsu',
        'dhts': 'daihatsu',
        'daihat': 'daihatsu',
        'daihatzu': 'daihatsu',
        'daihatz': 'daihatsu',
        'dhatsu': 'daihatsu',
        'daihatso': 'daihatsu',
        'daihats': 'daihatsu',
        'merci': 'mercedes',
        'mercys': 'mercedes',
        'mercy-benz': 'mercedes',
        'mercedez': 'mercedes',
        'benz': 'mercedes',
        'mercedes-benz': 'mercedes',
        'mercy benz': 'mercedes',
        'merc': 'mercedes',
        'mercedes amg': 'mercedes',
        'mercedess': 'mercedes',
        'merceds': 'mercedes',
        'merz': 'mercedes',
        'mercedz': 'mercedes',
        'merced': 'mercedes',
        'mercedez benz': 'mercedes',
        'mitz': 'mitsubishi',
        'mitsu': 'mitsubishi',
        'mitsubisi': 'mitsubishi',
        'mitsubishhi': 'mitsubishi',
        'mitsubushi': 'mitsubishi',
        'mitsibishi': 'mitsubishi',
        'mistubishi': 'mitsubishi',
        'mitsubis': 'mitsubishi',
        'mitsubitshi': 'mitsubishi',
        'bmv': 'bmw',
        'bee-em': 'bmw',
        'beemer': 'bmw',
        'bimmer': 'bmw',
        'bmwe': 'bmw',
        'bmvv': 'bmw',
        'all new': '',
        'new': '',
        'the': '',
        'type': '',
        'series': '',
        'all': ''
    }
    return brand_mapping.get(brand, brand)

# Common patterns for license plate numbers
LICENSE_PLATE_PATTERNS = [
    r'(?:^|\s)([BK][A-Z]{1,2}\s*\d{1,4}\s*[A-Z]{0,3})(?:\s|$)',  # Format: BAK 1234 or B 1234 ABC
    r'(?:^|\s)([BK][A-Z]{1,2}\d{1,4}[A-Z]{0,3})(?:\s|$)',        # Format: BAK1234 or B1234ABC
    r'(?:^|\s)([BK][A-Z]{1,2}[-\s]\d{1,4}(?:[-\s][A-Z]{0,3})?)(?:\s|$)', # Format: B-1234 or BAK-1234
    r'(?:^|\s)([BK][A-Z]{0,2}\s*\d{1,4})(?:\s|$)',  # Format: B 1234 or KG 5678
    r'(?:^|\s)([BK]\s*\d{1,4}\s*[A-Z]{1,3})(?:\s|$)'  # Format: B 1234 ABC with optional spaces
]

def get_brand_models(brand):
    """Get list of models for a given brand."""
    brand = normalize_brand_name(brand)
    return VEHICLE_BRANDS.get(brand, [])