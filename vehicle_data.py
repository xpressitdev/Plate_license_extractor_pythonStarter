# Common car brands and their models for better matching
VEHICLE_BRANDS = {
    'toyota': [
        'avanza', 'innova', 'fortuner', 'rush', 'alphard', 'calya', 'agya',
        'yaris', 'vios', 'camry', 'corolla', 'altis'
    ],
    'honda': [
        'jazz', 'brio', 'civic', 'accord', 'cr-v', 'hr-v', 'br-v', 'mobilio',
        'city', 'freed'
    ],
    'daihatsu': [
        'xenia', 'terios', 'ayla', 'sigra', 'gran max', 'luxio'
    ],
    'suzuki': [
        'ertiga', 'swift', 'ignis', 'baleno', 'sx4', 'apv', 'carry'
    ],
    'mitsubishi': [
        'xpander', 'pajero', 'outlander', 'mirage', 'triton'
    ],
    'nissan': [
        'grand livina', 'livina', 'x-trail', 'serena', 'terra', 'kicks', 'mirano'
    ],
    'mercedes': [
        'a-class', 'c-class', 'e-class', 's-class', 'gla', 'glc', 'gle',
        'c200', 'c300', 'e200', 'e300'
    ],
    'bmw': [
        '320i', '520i', '530i', 'x1', 'x3', 'x5', 'x7'
    ]
}

# Common patterns for license plate numbers
LICENSE_PLATE_PATTERNS = [
    r'(?:^|\s)([A-Z]{1,2}\s*\d{1,4}\s*[A-Z]{1,3})(?:\s|$)',  # Format: B 1234 ABC
    r'(?:^|\s)([A-Z]{1,2}\d{1,4}[A-Z]{1,3})(?:\s|$)',        # Format: B1234ABC
    r'(?:^|\s)([A-Z]{1,2}[-\s]\d{1,4}[-\s][A-Z]{1,3})(?:\s|$)' # Format: B-1234-ABC
]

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
        'toyota/tyt': 'toyota',
        'toyota/toy': 'toyota',
        'tyt': 'toyota',
        'honda/hda': 'honda',
        'hda': 'honda',
        'suzuki/szk': 'suzuki',
        'szk': 'suzuki',
        'daihatsu/dht': 'daihatsu',
        'dht': 'daihatsu',
        'nissan/nsn': 'nissan',
        'nsn': 'nissan',
        'bmw/bmw': 'bmw'
    }
    return brand_mapping.get(brand, brand)

def get_brand_models(brand):
    """Get list of models for a given brand."""
    brand = normalize_brand_name(brand)
    return VEHICLE_BRANDS.get(brand, [])