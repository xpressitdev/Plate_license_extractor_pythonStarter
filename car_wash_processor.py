import pandas as pd
import re
from vehicle_data import (
    VEHICLE_BRANDS,
    LICENSE_PLATE_PATTERNS,
    normalize_brand_name,
    get_brand_models
)
from fuzzywuzzy import fuzz, process
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CarWashDataProcessor:
    def __init__(self, brand_threshold=85, model_threshold=75):  # Lowered model threshold
        self.df = None
        self.brand_threshold = brand_threshold
        self.model_threshold = model_threshold

        # Create a set of all possible brand names and their aliases
        self.all_brand_variations = set()
        self.brand_mapping = {}

        # Add standard brand names
        for brand in VEHICLE_BRANDS.keys():
            self.all_brand_variations.add(brand)
            self.brand_mapping[brand] = brand

        # Add brand aliases from the mapping dictionary
        mapping_dict = {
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
            'mercedez-benz': 'mercedes',
            'marcedes-bens': 'mercedes',
            'm-benz': 'mercedes',
            'mercedesbenz': 'mercedes',
            'toyota/tyt': 'toyota',
            'toyota/toy': 'toyota',
            'tyt': 'toyota',
            'toy': 'toyota',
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
            'bee-em': 'bmw',
            'beemw': 'bmw',
            'b.m.w': 'bmw',
            'bmv': 'bmw',
            'bee em': 'bmw',
            'beem': 'bmw',
            'beemer': 'bmw',
            'bimmer': 'bmw',
            'bmwe': 'bmw',
            'dhaitsu': 'daihatsu',
            'daihatsuu': 'daihatsu',
            'diahatsu': 'daihatsu',
            'dahiatsu': 'daihatsu',
            'dahatsu': 'daihatsu',
            'dhatsu': 'daihatsu',
            'daihatso': 'daihatsu',
            'daihats': 'daihatsu'
        }

        # Filter out noise words and add valid brand mappings
        noise_words = {'all new', 'new', 'the', 'series', 'all', 'car',
                      'store', 'dealer', 'my', 'vs', 'better', 'than', 'on',
                      'track', 'drag', 'race', '*', '!', '.', '-'}
        for alias, brand in mapping_dict.items():
            if alias not in noise_words:
                self.all_brand_variations.add(alias)
                self.brand_mapping[alias] = brand

    def read_excel(self, file_path):
        """Read Excel file with enhanced error handling and logging."""
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return False

            file_size = os.path.getsize(file_path)
            if file_size == 0:
                logger.error(f"File is empty: {file_path}")
                return False

            logger.info(f"Found file {file_path} with size {file_size} bytes")

            try:
                logger.info("Attempting to read with openpyxl")
                self.df = pd.read_excel(file_path, engine='openpyxl')
                logger.info("Successfully read file with openpyxl")
                return True
            except Exception as e:
                logger.warning(f"Failed to read with openpyxl: {str(e)}")

                try:
                    logger.info("Attempting to read with xlrd")
                    self.df = pd.read_excel(file_path, engine='xlrd')
                    logger.info("Successfully read file with xlrd")
                    return True
                except Exception as e:
                    logger.error(f"Failed to read with xlrd: {str(e)}")
                    return False

        except Exception as e:
            logger.error(f"Critical error reading Excel file: {str(e)}")
            return False

    def normalize_text(self, text):
        """Normalize text for better matching"""
        if pd.isna(text) or not isinstance(text, str):
            return None

        # First preserve license plate patterns
        plate_matches = []
        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate_matches.append(match.group(0))
                text = text.replace(match.group(0), ' PLATE_HOLDER ')

        # Convert to lowercase and strip
        text = text.upper().strip()

        # Handle brand-specific patterns
        text = re.sub(r'BEE[\s-]*EM', 'BMW', text)
        text = re.sub(r'M[\s-]*BENZ', 'MERCEDES', text)

        # Preserve hyphenated model numbers (e.g., X-TRAIL)
        model_numbers = re.findall(r'[A-Z]-[A-Z0-9]+', text)
        for model in model_numbers:
            text = text.replace(model, model.replace('-', 'HYPHEN'))

        # Split text into words and clean each word separately
        words = text.split()
        cleaned_words = []
        for word in words:
            # Remove digits only if they're at the end of brand names
            if any(brand.upper() in word for brand in VEHICLE_BRANDS.keys()):
                word = re.sub(r'(?<=[A-Z])\d+$', '', word)
            cleaned_words.append(word)
        text = ' '.join(cleaned_words)

        # Remove special characters but preserve alphanumeric and spaces
        text = re.sub(r'[^A-Z0-9\s-]', '', text)

        # Remove common noise words
        noise_words = ['ALL NEW', 'NEW', 'THE', 'TYPE', 'SERIES', 'ALL', 'STORE', 'DEALER',
                      'CAR', 'VS', 'DRAG', 'RACE', 'BEATING', 'ON', 'TRACK', 'MY', 'IS',
                      'BETTER', 'THAN', 'CUSTOMER', 'ID', 'PLATE']

        for word in noise_words:
            text = re.sub(r'\b' + word + r'\b', '', text)

        # Restore hyphenated models
        for model in model_numbers:
            text = text.replace(model.replace('-', 'HYPHEN'), model)

        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)

        # Restore license plates
        if plate_matches:
            for plate in plate_matches:
                text = text.replace('PLATE_HOLDER', plate, 1)

        return text.strip()

    def extract_license_plate(self, text):
        """Extract license plate number from text using regex patterns."""
        if pd.isna(text) or not isinstance(text, str) or not text.strip():
            return ""

        logger.debug(f"Searching for license plate in: '{text}'")
        text = text.upper()  # Convert all text to uppercase for consistency

        # Try each pattern and keep track of all matches
        matches = []
        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate = match.group(1)
                # Clean up the plate number (remove spaces and hyphens)
                plate = re.sub(r'[\s-]+', '', plate).strip()

                # Basic validation - should start with B or K
                if re.match(r'^[BK]', plate):
                    matches.append(plate)

        if matches:
            # Sort matches by length and take the most likely one
            matches.sort(key=len, reverse=True)

            # Additional validation for multiple matches
            if len(matches) > 1:
                # Prefer matches that follow the standard format
                for match in matches:
                    if re.match(r'^[BK][A-Z]{0,2}\d{1,4}$', match):
                        logger.debug(f"Found valid license plate: {match}")
                        return match

            # If no standard format found, return the longest match
            logger.debug(f"Found valid license plate: {matches[0]}")
            return matches[0]

        return ""  # Return empty string instead of "No Input"

    def find_best_brand_match(self, text):
        """Find the best matching brand using fuzzy string matching."""
        if pd.isna(text) or not isinstance(text, str):
            return "", -1

        # Convert to lowercase for consistent matching
        text = text.lower()
        logger.info(f"Finding brand match in: {text}")

        # First, split into words and clean each word
        words = []
        for word in text.split():
            # Remove trailing punctuation
            word = re.sub(r'[,.!?:;]$', '', word)
            # Remove trailing numbers only if they appear after letters
            word = re.sub(r'(?<=[a-z])\d+$', '', word)
            if word.strip():
                words.append(word.strip())

        logger.info(f"Cleaned words for matching: {words}")

        # Priority 1: Check for multi-word brand patterns (e.g., "Great Wall")
        text_lower = ' '.join(words)
        multi_word_brands = {
            'great wall': 'haval',
            'great wall motors': 'haval',
            'great-wall': 'haval',
            'wall motors': 'haval',
            'gwm haval': 'haval'
        }
        for pattern, brand in multi_word_brands.items():
            if pattern in text_lower:
                logger.info(f"Found multi-word brand match: {brand} from pattern: {pattern}")
                return brand, 100

        # Priority 2: Check for BMW special pattern
        if re.search(r'\b(?:b[. -]*m[. -]*w|bee[- ]*em)\b', text):
            logger.info("Found BMW through special pattern")
            return "bmw", 100

        # Priority 3: Direct brand name matches with word boundaries
        for word in words:
            # Try exact match first
            if word in self.brand_mapping:
                matched_brand = self.brand_mapping[word]
                logger.info(f"Found direct brand match: {matched_brand} from word: {word}")
                return matched_brand, 100

            # Try removing numeric suffixes for matching
            word_no_num = re.sub(r'\d+$', '', word)
            if word_no_num in self.brand_mapping:
                matched_brand = self.brand_mapping[word_no_num]
                logger.info(f"Found direct brand match after removing numbers: {matched_brand} from word: {word}")
                return matched_brand, 100

        # Priority 4: Check for partial matches with word boundaries
        for brand in sorted(self.all_brand_variations, key=len, reverse=True):
            brand_pattern = r'\b' + re.escape(brand.lower()) + r'\b'
            if re.search(brand_pattern, text):
                matched_brand = self.brand_mapping.get(brand, brand)
                logger.info(f"Found partial brand match: {matched_brand}")
                return matched_brand, 100

        # Priority 5: Fuzzy matching as last resort
        highest_score = -1
        best_match = None

        for word in words:
            if len(word) >= 2:  # Consider words of 2 or more characters
                # Remove trailing numbers for fuzzy matching
                word_no_num = re.sub(r'\d+$', '', word)
                if len(word_no_num) >= 2:
                    match = process.extractOne(
                        word_no_num,
                        self.all_brand_variations,
                        scorer=fuzz.token_set_ratio,
                        score_cutoff=self.brand_threshold
                    )
                    if match and match[1] > highest_score:
                        highest_score = match[1]
                        best_match = match[0]
                        logger.info(f"Found fuzzy match: {match[0]} with score: {match[1]} for word: {word}")

        if best_match:
            return self.brand_mapping.get(best_match, best_match), highest_score

        logger.info("No brand match found")
        return "", -1

    def find_brand_by_model(self, text):
        """Find brand by model name."""
        if not text:
            return None, -1

        text = text.lower().strip()

        # First, remove license plate patterns to avoid false matches
        for pattern in LICENSE_PLATE_PATTERNS:
            text = re.sub(pattern, '', text)

        # Update the unique_model_indicators dictionary
        unique_model_indicators = {
            'xenia': 'daihatsu',
            'avanza': 'toyota',
            'innova': 'toyota',
            'fortuner': 'toyota',
            'jazz': 'honda',
            'civic': 'honda',
            'vitara': 'suzuki',
            'swift': 'suzuki',
            'xtrail': 'nissan',
            'x-trail': 'nissan',
            'livina': 'nissan',
            'serena': 'nissan',     # Added Serena
            'terra': 'nissan',      # Added Terra
            'kicks': 'nissan',      # Added Kicks
            'note': 'nissan',       # Added Note
            'myvi': 'perodua',
            'axia': 'perodua',
            'c200': 'mercedes',
            'c300': 'mercedes',
            'c250': 'mercedes',
            '320i': 'bmw',
            '330i': 'bmw',
            'x5': 'bmw',
            'defender': 'land rover',
            'amg': 'mercedes',
            'carnival': 'kia',
            'hilux': 'toyota',
            'vellfire': 'toyota',
            'xpander': 'mitsubishi',   # Added Mitsubishi models
            'pajero': 'mitsubishi',
            'outlander': 'mitsubishi',
            'eclipse': 'mitsubishi',
            'triton': 'mitsubishi',
            'h1': 'hyundai',
            'h-1': 'hyundai',
            'starex': 'hyundai',  # H1 Starex variant
            'tucson': 'hyundai',
            'santa': 'hyundai',   # For Santa Fe
            'creta': 'hyundai',
            'palisade': 'hyundai',
            'accent': 'hyundai',
            'elantra': 'hyundai',
            'kona': 'hyundai',
            'ioniq': 'hyundai',
        }

        # Check each word in the text for model indicators
        for pattern, brand in unique_model_indicators.items():
            if pattern in text:
                return brand, 100

        return None, -1

    def find_best_model_match(self, text, brand):
        """Find the best matching model using fuzzy string matching."""
        if not text or not brand:
            return None, -1

        models = get_brand_models(brand)
        if not models:
            return None, -1

        text = text.lower().strip()
        logger.debug(f"Finding model match for brand '{brand}' in text: '{text}'")

        if brand.lower() == 'toyota':
            # Toyota model patterns with variants
            toyota_patterns = [
                # Handle Hilux variants with standardized output
                (r'hilux(?:[\s-]*(?:revo|d[\s-]*cab|double[\s-]*cabin|single[\s-]*cabin|v|g))?'  # Base with variants
                 r'(?:[\s-]*(?:2\.[4|8]|4x[24]|diesel|g|v))*',  # Extended variants
                 lambda m: ('hilux revo' if 'revo' in m.group().lower()
                          else 'hilux d-cab' if any(x in m.group().lower() for x in ['d-cab', 'double cab', 'double cabin', 'dcab'])
                          else 'hilux')),

                # Handle Vellfire variants with comprehensive pattern matching
                (r'vellfire(?:[\s-]*(?:royal[\s-]*lounge|golden[\s-]*eyes|executive[\s-]*lounge|zg))?'  # Base with variants
                 r'(?:[\s-]*(?:2\.[5|4]|3\.5|hybrid|royal|executive))*',  # Extended variants
                 lambda m: ('vellfire royal lounge' if 'royal' in m.group().lower()
                          else 'vellfire golden eyes' if 'golden' in m.group().lower()
                          else 'vellfire zg' if 'zg' in m.group().lower()
                          else 'vellfire')),

                # Existing Fortuner pattern with VRZ detection
                (r'fortuner(?:[\s-]*vrz)?'  # Base model with optional VRZ
                 r'(?:[\s-]*(?:2\.[4|8]|4x[24]|sportivo|diesel|g|v|trd[\s-]*sportivo))*',
                 lambda m: 'fortuner vrz' if re.search(r'vrz', m.group(), re.IGNORECASE) or \
                          re.search(r'vrz', text, re.IGNORECASE) else 'fortuner'),

                # Handle Innova variants including Kijang prefix
                (r'(?:kijang[\s-]*)?innova[\s-]*(?:reborn|venturer)?'  # Base model with main variants
                 r'(?:[\s-]*(?:v|g|q|venturer|diesel|bensin|2\.[0|4]|trd))*',  # Engine and trim variants
                 lambda m: 'innova reborn' if 'reborn' in m.group().lower() else 'innova'),

                # New patterns for Vios, Corolla, and Alphard
                (r'vios(?:[\s-]*(?:g|e|trd|new))?'
                 r'(?:[\s-]*(?:1\.[5|3]|cvt|mt|at|automatic|manual))*',
                 lambda m: 'vios'),

                (r'corolla(?:[\s-]*(?:altis|cross|hybrid))?'
                 r'(?:[\s-]*(?:1\.[8|6]|2\.0|hybrid|g|v|premium|luxury))*',
                 lambda m: ('corolla cross' if 'cross' in m.group().lower()
                          else 'corolla altis' if 'altis' in m.group().lower()
                          else 'corolla')),

                (r'alphard(?:[\s-]*(?:royal[\s-]*lounge|executive[\s-]*lounge|luxury|hybrid|g|x))?'
                 r'(?:[\s-]*(?:2\.[5|4]|3\.5|hybrid|royal|executive))*',
                 lambda m: ('alphard royal lounge' if 'royal' in m.group().lower()
                          else 'alphard executive lounge' if 'executive' in m.group().lower()
                          else 'alphard'))
            ]

            # Try each Toyota pattern
            for pattern, formatter in toyota_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'kia':
            # For Kia Carnival, capture variants but return standardized output
            carnival_pattern = (
                r'carnival(?:[\s-]*(?:grand[\s-]*limousine|hi[\s-]*limousine|premium|prestige|platinum|signature|executive|royale|vip))?'
                r'(?:[\s-]*(?:7[\s-]*seater|11[\s-]*seater|diesel|hybrid))*'
            )

            match = re.search(carnival_pattern, text, re.IGNORECASE)
            if match:
                return 'carnival', 100

            # Try with brand-removed text
            text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            text_without_brand = ' ' + re.sub(r'\s+', ' ', text_without_brand).strip() + ' '

            match = re.search(carnival_pattern, text_without_brand, re.IGNORECASE)
            if match:
                return 'carnival', 100

        elif brand.lower() == 'jeep':
            # Jeep model patterns with variants
            jeep_patterns = [
                # Wrangler variants with comprehensive matching
                (r'(?:jeep[\s-]*)?wrangler(?:[\s-]*(?:unlimited|rubicon|sahara|sport|moab|jk|jl))?'  # Base model with variants
                 r'(?:[\s-]*(?:unlimited|rubicon|sahara|sport|4xe|392|2[\s-]*door|4[\s-]*door))*',  # Additional variants
                 lambda m: 'wrangler'),  # Standardize to just 'wrangler'

                # Grand Cherokee variants
                (r'(?:grand[\s-]*)?cherokee(?:[\s-]*(?:l|summit|limited|trackhawk))?',
                 lambda m: 'grand cherokee' if 'grand' in m.group().lower() else 'cherokee'),

                # Gladiator variants
                (r'gladiator(?:[\s-]*(?:rubicon|sport|mojave|overland))?',
                 lambda m: 'gladiator')
            ]

            for pattern, formatter in jeep_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    logger.info(f"Matched Jeep pattern: {pattern} -> {model_text}")
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'mercedes':
            # Mercedes-AMG patterns with comprehensive variant matching
            mercedes_patterns = [
                # C-Class AMG variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?c[\s-]*(\d{2,3})(?:[\s-]*(?:amg|s|4matic|\+|e[\s-]*performance))*',
                 lambda m: f"c{m.group(1)}"),

                # E-Class AMG variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?e[\s-]*(\d{2,3})(?:[\s-]*(?:amg|s|4matic|\+|e[\s-]*performance))*',
                 lambda m: f"e{m.group(1)}"),

                # GT AMG variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?gt(?:[\s-]*(?:\d{2,3}|s|r|\+|black[\s-]*series))*',
                 lambda m: 'gt'),

                # CLS AMG variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?cls[\s-]*(\d{2,3})(?:[\s-]*(?:amg|s|4matic|\+))*',
                 lambda m: f"cls{m.group(1)}")
            ]

            # Try each Mercedes pattern
            for pattern, formatter in mercedes_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    logger.info(f"Matched Mercedes pattern: {pattern} -> {model_text}")
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'bmw':
            # BMW patterns with comprehensive variant matching
            bmw_patterns = [
                # Number series with or without 'i' suffix
                (r'(?:bmw[\s-]*)?([234578])[\s-]*series(?:[\s-]*(?:gran[\s-]*coupe|coupe|sedan|touring))*',
                 lambda m: f"{m.group(1)}-series"),

                # i Series variants (e.g., 320i, 330i)
                (r'(?:bmw[\s-]*)?(\d{3})i?(?:[\s-]*(?:m[\s-]*sport|xdrive|gran[\s-]*coupe))*',
                 lambda m: f"{m.group(1)}i"),

                # M Series variants
                (r'(?:bmw[\s-]*)?m([234578])(?:[\s-]*(?:competition|cs|csl|xdrive))*',
                 lambda m: f"m{m.group(1)}"),

                # X Series variants
                (r'(?:bmw[\s-]*)?x([1-7])(?:[\s-]*(?:m|drive|xdrive|\d{2}i|competition))*',
                 lambda m: f"x{m.group(1)}")
            ]

            # Try each BMW pattern
            for pattern, formatter in bmw_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    logger.info(f"Matched BMW pattern: {pattern} -> {model_text}")
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'nissan':
            # Nissan model patterns with simplified variant matching
            nissan_patterns = [
                # X-Trail variants with simplified pattern
                (r'\b(?:x[\s-]*trail|xtrail)\b',
                 lambda m: 'x-trail'),

                # Livina variants with simplified pattern
                (r'\b(?:grand[\s-]*)?livina\b',
                 lambda m: 'livina'),

                # Serena variants with simplified pattern
                (r'\b(?:serena)\b',
                 lambda m: 'serena'),

                # Terra variants with simplified pattern
                (r'\b(?:terra)\b',
                 lambda m: 'terra'),

                # Kicks variants with simplified pattern
                (r'\b(?:kicks)\b',
                 lambda m: 'kicks'),

                # Note/Note Aura variants with simplified pattern
                (r'\b(?:note)\b',
                 lambda m: 'note')
            ]

            # First try without the brand name
            text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            text_without_brand = re.sub(r'\s+', ' ', text_without_brand).strip()

            for pattern, formatter in nissan_patterns:
                match = re.search(pattern, text_without_brand, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    logger.info(f"Matched Nissan pattern (without brand): {pattern} -> {model_text}")
                    return model_text, 100

            # If no match found, try with the original text
            for pattern, formatter in nissan_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    logger.info(f"Matched Nissan pattern: {pattern} -> {model_text}")
                    return model_text, 100

            # Try exact matches with word boundaries
            for model in sorted(models, key=len, reverse=True):
                model_pattern = r'\b' + re.escape(model.lower()) + r'\b'
                if re.search(model_pattern, text_without_brand, re.IGNORECASE):
                    return model.lower(), 100

        elif brand.lower() == 'mitsubishi':
            # Mitsubishi model patterns with simplified variant matching
            mitsubishi_patterns = [
                # Xpander variants with simplified pattern
                (r'\b(?:xpander|all[\s-]*new[\s-]*xpander)\b',
                 lambda m: 'xpander'),

                # Pajero variants with simplified pattern
                (r'\b(?:pajero(?:[\s-]*sport)?)\b',
                 lambda m: 'pajero sport' if 'sport' in m.group().lower() else 'pajero'),

                # Outlander variants with simplified pattern
                (r'\b(?:outlander)\b',
                 lambda m: 'outlander'),

                # Eclipse Cross variants with simplified pattern
                (r'\b(?:eclipse[\s-]*cross)\b',
                 lambda m: 'eclipse cross'),

                # Triton variants with simplified pattern
                (r'\b(?:triton)\b',
                 lambda m: 'triton')
            ]

            # First try without the brand name
            text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            text_without_brand = re.sub(r'\s+', ' ', text_without_brand).strip()

            # Try each pattern on both the brand-removed text and original text
            for test_text in [text_without_brand, text]:
                for pattern, formatter in mitsubishi_patterns:
                    match = re.search(pattern, test_text, re.IGNORECASE)
                    if match:
                        model_text = formatter(match)
                        logger.info(f"Matched Mitsubishi pattern: {pattern} -> {model_text}")
                        if model_text in [m.lower() for m in models]:
                            return model_text, 100

            # Try exact matches with word boundaries
            for model in sorted(models, key=len, reverse=True):
                model_pattern = r'\b' + re.escape(model.lower()) + r'\b'
                if re.search(model_pattern, text_without_brand, re.IGNORECASE):
                    return model.lower(), 100

        elif brand.lower() == 'hyundai':
            # Hyundai model patterns with comprehensive variant matching
            hyundai_patterns = [
                # H1/Starex variants with comprehensive pattern matching
                (r'\b(?:h[\s-]*1|h[\s-]*one|h-1|starex)\b'
                 r'(?:[\s-]*(?:royale?|deluxe|crdi|cargo|passenger|van|minibus))*',
                 lambda m: 'h1'),  # Standardize all H1/Starex variants to 'h1'

                # Santa Fe variants with simplified pattern
                (r'\b(?:santa[\s-]*fe)\b'
                 r'(?:[\s-]*(?:limited|gls|sport|premium|ultimate|calligraphy))*',
                 lambda m: 'santa fe'),

                # Tucson variants with simplified pattern
                (r'\b(?:tucson)\b'
                 r'(?:[\s-]*(?:n[\s-]*line|limited|sport|ultimate|hybrid))*',
                 lambda m: 'tucson'),

                # Palisade variants with simplified pattern
                (r'\b(?:palisade)\b'
                 r'(?:[\s-]*(?:calligraphy|limited|ultimate|luxury|essential))*',
                 lambda m: 'palisade'),

                # Accent variants with simplified pattern
                (r'\b(?:accent)\b'
                 r'(?:[\s-]*(?:gls|limited|se|sel|sport))*',
                 lambda m: 'accent'),

                # Elantra variants with simplified pattern
                (r'\b(?:elantra)\b'
                 r'(?:[\s-]*(?:n[\s-]*line|limited|sport|hybrid))*',
                 lambda m: 'elantra')
            ]

            # First try without the brand name
            text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            text_without_brand = re.sub(r'\s+', ' ', text_without_brand).strip()

            # Try each pattern on both the brand-removed text and original text
            for test_text in [text_without_brand, text]:
                for pattern, formatter in hyundai_patterns:
                    match = re.search(pattern, test_text, re.IGNORECASE)
                    if match:
                        model_text = formatter(match)
                        logger.info(f"Matched Hyundai pattern: {pattern} -> {model_text}")
                        if model_text in [m.lower() for m in models]:
                            return model_text, 100

            # Try exact matches with word boundaries
            for model in sorted(models, key=len, reverse=True):
                model_pattern = r'\b' + re.escape(model.lower()) + r'\b'
                if re.search(model_pattern, text_without_brand, re.IGNORECASE):
                    return model.lower(), 100


        # Try exact matches first with word boundaries
        for model in sorted(models, key=len, reverse=True):
            model_pattern = r'\b' + re.escape(model.lower()) + r'\b'
            if re.search(model_pattern, text):
                return model.lower(), 100

        # Fuzzy matching as last resort
        best_match = process.extractOne(
            text,
            [m.lower() for m in models],
            scorer=fuzz.token_set_ratio,
            score_cutoff=self.model_threshold
        )

        if best_match:
            return best_match[0], best_match[1]

        return None, -1

    def extract_brand_model(self, text):
        """Extract car brand and model from text using fuzzy matching."""
        if pd.isna(text) or not isinstance(text, str):
            return "", ""

        original_text = text.strip()
        logger.info(f"Processing text: {original_text}")

        # First normalize text without removing brand information
        text = text.upper()

        # Remove common prefixes/labels while preserving the actual content
        text = re.sub(r'^(CUSTOMER:|CAR:|ID:|PLATE:)\s*', '', text)
                # Handle special characters between letters (preserve word structure)
        text = re.sub(r'([A-Z])[*!@#$%^&+=]([A-Z])', r'\1\2', text)
        text = re.sub(r'\s+', ' ', text).strip()

        logger.info(f"Normalized text: {text}")

        # Step 1: Try direct brand matching first
        # This ensures we catch obvious brands before any other processing
        brand, brand_score = self.find_best_brand_match(text)
        logger.info(f"Brand from direct match: {brand} with score {brand_score}")

        # Step 2: If no brand found by direct match, try model-based inference
        if not brand:
            brand, brand_score = self.find_brand_by_model(text)
            logger.info(f"Brand from model detection: {brand} with score {brand_score}")

        if not brand:
            return "", ""

        # For brand comparison cases, don't try to extract model
        if ' VS ' in text or ' THAN ' in text:
            return brand, ""

        # Remove the brand name and license plates for better model matching
        text_without_brand = text
        for pattern in LICENSE_PLATE_PATTERNS:
            text_without_brand = re.sub(pattern, '', text_without_brand)

        for variant in self.all_brand_variations:
            if variant.lower() in text.lower():
                text_without_brand = re.sub(
                    r'\b' + re.escape(variant) + r'\b',
                    '',
                    text_without_brand,
                    flags=re.IGNORECASE
                )

        # Look for model
        model, model_score = self.find_best_model_match(text_without_brand, brand)
        logger.info(f"Model detection: {model} with score {model_score}")
        logger.debug(f"Text after brand removal: '{text_without_brand}'")

        if model:
            logger.info(f"Successfully extracted - Brand: {brand}, Model: {model}")
        else:
            logger.warning(f"Could not extract model from text: '{text_without_brand}'")

        return brand, model if model else ""

    def process_notes(self, progress_callback=None):
        """Process the Item Notes column to extract vehicle information."""
        if self.df is None:
            logger.error("No data loaded. Please read Excel file first.")
            return False

        try:
            if 'Item Notes' not in self.df.columns:
                available_columns = ', '.join(self.df.columns) if hasattr(self.df, 'columns') else 'No columns found'
                error_msg = f"Column 'Item Notes' not found in the Excel file. Available columns: {available_columns}"
                logger.error(error_msg)
                return False

            # Create new columns for extracted data with empty strings as default
            self.df['Extracted_License_Plate'] = ""
            self.df['Extracted_Brand'] = ""
            self.df['Extracted_Model'] = ""

            total_rows = len(self.df)
            logger.info(f"Processing {total_rows} rows...")

            # Process each row
            for idx, row in self.df.iterrows():
                if idx % 10 == 0:  # Update progress more frequently
                    logger.info(f"Processing row {idx}/{total_rows} ({idx/total_rows*100:.1f}%)")
                    if progress_callback:
                        try:
                            progress_callback(idx, total_rows)
                            logger.info(f"Progress callback called: {idx}/{total_rows}")
                        except Exception as e:
                            logger.error(f"Error in progress callback: {str(e)}")

                notes = row.get('Item Notes', '')

                # Log the content of each row for debugging
                logger.debug(f"Processing row {idx}: notes = {notes}")

                # Extract information
                if pd.isna(notes) or not isinstance(notes, str):
                    logger.warning(f"Invalid notes in row {idx}: {notes}")
                    continue  # Keep default empty string values

                try:
                    license_plate = self.extract_license_plate(notes)
                    brand, model = self.extract_brand_model(notes)

                    # Update DataFrame
                    self.df.at[idx, 'Extracted_License_Plate'] = license_plate
                    self.df.at[idx, 'Extracted_Brand'] = brand
                    self.df.at[idx, 'Extracted_Model'] = model
                except Exception as e:
                    logger.error(f"Error processing row {idx}: {str(e)}")
                    continue

            # Final progress update
            if progress_callback:
                try:
                    progress_callback(total_rows, total_rows)
                    logger.info("Final progress callback called: 100%")
                except Exception as e:
                    logger.error(f"Error in final progress callback: {str(e)}")

            logger.info("Successfully processed notes and extracted vehicle information")
            return True

        except Exception as e:
            logger.error(f"Error processing notes: {str(e)}", exc_info=True)
            return False

    def save_processed_data(self, output_path=None):
        """Save processed data to a new Excel file."""
        if self.df is None:
            logger.error("No data to save. Please process data first.")
            return False

        try:
            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"processed_car_wash_data_{timestamp}.xlsx"

            self.df.to_excel(output_path, index=False)
            logger.info(f"Successfully saved processed data to: {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error saving processed data: {str(e)}")
            return False

def main():
    processor = CarWashDataProcessor()

    try:
        input_file = "sample_car_wash_data.xlsx"  # Changed to use our sample file
        logger.info(f"Attempting to read file: {input_file}")
        if not processor.read_excel(input_file):
            logger.error("Failed to read input file. Exiting.")
            return
        if not processor.process_notes():
            logger.error("Failed to process notes. Exiting.")
            return
        processor.save_processed_data()

    except Exception as e:
        logger.error(f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()