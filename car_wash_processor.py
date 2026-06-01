import pandas as pd
import re
from vehicle_data import (
    VEHICLE_BRANDS,
    LICENSE_PLATE_PATTERNS,
    BRAND_ALIASES,
    normalize_brand_name,
    get_brand_models,
    build_model_to_brand_map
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

        # Merge in shared brand aliases / common misspellings (vw, chevy, etc.)
        for alias, brand in BRAND_ALIASES.items():
            mapping_dict.setdefault(alias, brand)

        # Filter out noise words and add valid brand mappings
        noise_words = {'all new', 'new', 'the', 'series', 'all', 'car',
                      'store', 'dealer', 'my', 'vs', 'better', 'than', 'on',
                      'track', 'drag', 'race', '*', '!', '.', '-'}
        for alias, brand in mapping_dict.items():
            if alias not in noise_words:
                self.all_brand_variations.add(alias)
                self.brand_mapping[alias] = brand

        # Auto-build a model -> brand lookup so model-only notes imply a brand
        self.model_to_brand = build_model_to_brand_map()

        # Model tokens that look like plates (start with B/K and contain a digit),
        # e.g. Mazda "BT-50" -> "BT50". Used to avoid extracting them as plates.
        self.plate_like_models = set()
        for models in VEHICLE_BRANDS.values():
            for m in models:
                norm = re.sub(r'[^A-Z0-9]', '', m.upper())
                if re.match(r'^[BK]', norm) and re.search(r'\d', norm):
                    self.plate_like_models.add(norm)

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

    def get_total_rows(self):
        """Get the total number of rows in the loaded DataFrame."""
        if self.df is None:
            logger.error("No data loaded. Please load an Excel file first.")
            return 0
        return len(self.df)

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
        """Extract license plate number from text using regex patterns.

        Handles full Indonesian plates (B 1234 ABC) down to the abbreviated
        forms customers commonly write: area letter + short digits (B92, BC8,
        B4062) and, as a last resort, bare digit fragments (4195).
        """
        if pd.isna(text) or not isinstance(text, str) or not text.strip():
            return ""

        logger.debug(f"Searching for license plate in: '{text}'")
        text = text.upper()  # Convert all text to uppercase for consistency

        # Replace stray punctuation with spaces so tokens are cleanly separated,
        # but keep hyphens (used inside plate/model formats).
        text = re.sub(r'[^A-Z0-9\s-]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()

        # Ordered patterns: most complete / highest-confidence formats first.
        # Each must require a digit so brand/model words (BMW, BRIO) never match.
        ordered_patterns = [
            # Full standard: B 1234 ABC / B-1234-ABC / B1234ABC
            r'\b([BK])[\s-]*(\d{1,4})[\s-]*([A-Z]{2,3})\b',
            # Prefix letters + digits: BC 8, BAH 4480, BAC4455
            r'\b([BK][A-Z]{1,2})[\s-]*(\d{1,4})\b',
            # Area letter + digits only: B92, B4062, K9999
            r'\b([BK])[\s-]*(\d{1,4})\b',
        ]

        for pattern in ordered_patterns:
            for match in re.finditer(pattern, text):
                plate = re.sub(r'[\s-]+', '', ''.join(match.groups())).strip()
                # Reasonable length: B8 (2) is too ambiguous; cap at full plate.
                # Skip tokens that are actually model names (e.g. Mazda BT-50).
                if 3 <= len(plate) <= 9 and plate not in self.plate_like_models:
                    logger.debug(f"Found license plate: {plate}")
                    return plate

        # Fallback: a bare 3-4 digit number standing on its own is almost always
        # an abbreviated plate in this dataset (e.g. "VIOS 4195", "MG 8963").
        bare = re.search(r'(?<![A-Z0-9])(\d{3,4})(?![A-Z0-9])', text)
        if bare:
            plate = bare.group(1)
            logger.debug(f"Found bare-number license plate: {plate}")
            return plate

        return ""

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
            'serena': 'nissan',
            'terra': 'nissan',
            'kicks': 'nissan',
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
            'xpander': 'mitsubishi',
            'pajero': 'mitsubishi',
            'outlander': 'mitsubishi',
            'eclipse': 'mitsubishi',
            'triton': 'mitsubishi',
            'h1': 'hyundai',
            'h-1': 'hyundai',
            'starex': 'hyundai',
            'tucson': 'hyundai',
            'santa': 'hyundai',
            'creta': 'hyundai',
            'palisade': 'hyundai',
            'accent': 'hyundai',
            'elantra': 'hyundai',
            'kona': 'hyundai',
            'ioniq': 'hyundai',
        }

        # Check each word in the text for model indicators (whole-word only, so
        # "note"/"march" inside ordinary words don't trigger a false brand).
        for pattern, brand in unique_model_indicators.items():
            if re.search(r'\b' + re.escape(pattern) + r'\b', text):
                return brand, 100

        # Auto-generated model -> brand map (covers the full model database).
        # Match on whole-word boundaries to avoid partial false positives.
        words = set(re.findall(r'[a-z0-9-]+', text))
        for model, brand in self.model_to_brand.items():
            if model in words:
                return brand, 100
        # Also handle multi-word models (e.g. "santa fe", "grand cherokee").
        for model, brand in self.model_to_brand.items():
            if ' ' in model and re.search(r'\b' + re.escape(model) + r'\b', text):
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
            toyota_patterns = [
                (r'hilux(?:[\s-]*(?:revo|d[\s-]*cab|double[\s-]*cabin|single[\s-]*cabin|v|g))?'
                 r'(?:[\s-]*(?:2\.[4|8]|4x[24]|diesel|g|v))*',
                 lambda m: ('hilux revo' if 'revo' in m.group().lower()
                          else 'hilux d-cab' if any(x in m.group().lower() for x in ['d-cab', 'double cab', 'double cabin', 'dcab'])
                          else 'hilux')),

                (r'vellfire(?:[\s-]*(?:royal[\s-]*lounge|golden[\s-]*eyes|executive[\s-]*lounge|zg))?'
                 r'(?:[\s-]*(?:2\.[5|4]|3\.5|hybrid|royal|executive))*',
                 lambda m: ('vellfire royal lounge' if 'royal' in m.group().lower()
                          else 'vellfire golden eyes' if 'golden' in m.group().lower()
                          else 'vellfire zg' if 'zg' in m.group().lower()
                          else 'vellfire')),

                (r'fortuner(?:[\s-]*vrz)?'
                 r'(?:[\s-]*(?:2\.[4|8]|4x[24]|sportivo|diesel|g|v|trd[\s-]*sportivo))*',
                 lambda m: 'fortuner vrz' if re.search(r'vrz', m.group(), re.IGNORECASE) or \
                          re.search(r'vrz', text, re.IGNORECASE) else 'fortuner'),

                (r'(?:kijang[\s-]*)?innova[\s-]*(?:reborn|venturer)?'
                 r'(?:[\s-]*(?:v|g|q|venturer|diesel|bensin|2\.[0|4]|trd))*',
                 lambda m: 'innova reborn' if 'reborn' in m.group().lower() else 'innova'),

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
            carnival_pattern = (
                r'carnival(?:[\s-]*(?:grand[\s-]*limousine|hi[\s-]*limousine|premium|prestige|platinum|signature|executive|royale|vip))?'
                r'(?:[\s-]*(?:7[\s-]*seater|11[\s-]*seater|diesel|hybrid))*'
            )

            match = re.search(carnival_pattern, text, re.IGNORECASE)
            if match:
                return 'carnival', 100

            text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            text_without_brand = ' ' + re.sub(r'\s+', ' ', text_without_brand).strip() + ' '

            match = re.search(carnival_pattern, text_without_brand, re.IGNORECASE)
            if match:
                return 'carnival', 100

        elif brand.lower() == 'jeep':
            jeep_patterns = [
                (r'(?:jeep[\s-]*)?wrangler(?:[\s-]*(?:unlimited|rubicon|sahara|sport|moab|jk|jl))?'
                 r'(?:[\s-]*(?:unlimited|rubicon|sahara|sport|4xe|392|2[\s-]*door|4[\s-]*door))*',
                 lambda m: 'wrangler'),

                (r'(?:grand[\s-]*)?cherokee(?:[\s-]*(?:l|summit|limited|trackhawk))?',
                 lambda m: 'grand cherokee' if 'grand' in m.group().lower() else 'cherokee'),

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
            mercedes_patterns = [
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?c[\s-]*(\d{2,3})(?:[\s-]*(?:amg|s|4matic|\+|e[\s-]*performance))*',
                 lambda m: f"c{m.group(1)}"),

                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?e[\s-]*(\d{2,3})(?:[\s-]*(?:amg|s|4matic|\+|e[\s-]*performance))*',
                 lambda m: f"e{m.group(1)}"),

                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?gt(?:[\s-]*(?:\d{2,3}|s|r|\+|black[\s-]*series))*',
                 lambda m: 'gt'),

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
            bmw_patterns = [
                (r'(?:bmw[\s-]*)?([234578])[\s-]*series(?:[\s-]*(?:gran[\s-]*coupe|coupe|sedan|touring))*',
                 lambda m: f"{m.group(1)}-series"),

                (r'(?:bmw[\s-]*)?(\d{3})i?(?:[\s-]*(?:m[\s-]*sport|xdrive|gran[\s-]*coupe))*',
                 lambda m: f"{m.group(1)}i"),

                (r'(?:bmw[\s-]*)?m([234578])(?:[\s-]*(?:competition|cs|csl|xdrive))*',
                 lambda m: f"m{m.group(1)}"),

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
            nissan_patterns = [
                (r'\b(?:x[\s-]*trail|xtrail)\b',
                 lambda m: 'x-trail'),

                (r'\b(?:grand[\s-]*)?livina\b',
                 lambda m: 'livina'),

                (r'\b(?:serena)\b',
                 lambda m: 'serena'),

                (r'\b(?:terra)\b',
                 lambda m: 'terra'),

                (r'\b(?:kicks)\b',
                 lambda m: 'kicks'),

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
            mitsubishi_patterns = [
                (r'\b(?:xpander|all[\s-]*new[\s-]*xpander)\b',
                 lambda m: 'xpander'),

                (r'\b(?:pajero(?:[\s-]*sport)?)\b',
                 lambda m: 'pajero sport' if 'sport' in m.group().lower() else 'pajero'),

                (r'\b(?:outlander)\b',
                 lambda m: 'outlander'),

                (r'\b(?:eclipse[\s-]*cross)\b',
                 lambda m: 'eclipse cross'),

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
            hyundai_patterns = [
                (r'\b(?:h[\s-]*1|h[\s-]*one|h-1|starex)\b'
                 r'(?:[\s-]*(?:royale?|deluxe|crdi|cargo|passenger|van|minibus))*',
                 lambda m: 'h1'),

                (r'\b(?:santa[\s-]*fe)\b'
                 r'(?:[\s-]*(?:limited|gls|sport|premium|ultimate|calligraphy))*',
                 lambda m: 'santa fe'),

                (r'\b(?:tucson)\b'
                 r'(?:[\s-]*(?:n[\s-]*line|limited|sport|ultimate|hybrid))*',
                 lambda m: 'tucson'),

                (r'\b(?:palisade)\b'
                 r'(?:[\s-]*(?:calligraphy|limited|ultimate|luxury|essential))*',
                 lambda m: 'palisade'),

                (r'\b(?:accent)\b'
                 r'(?:[\s-]*(?:gls|limited|se|sel|sport))*',
                 lambda m: 'accent'),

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
            logger.warning("Invalid input text")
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
        brand, brand_score = self.find_best_brand_match(text)
        logger.info(f"Brand from direct match: {brand} with score {brand_score}")

        # Step 2: If no brand found by direct match, try model-based inference
        if not brand or brand_score < self.brand_threshold:
            brand, brand_score = self.find_brand_by_model(text)
            logger.info(f"Brand from model detection: {brand} with score {brand_score}")

        if not brand:
            logger.warning("No brand detected")
            return "", ""

        # For brand comparison cases, don't try to extract model
        if ' VS ' in text or ' THAN ' in text:
            logger.info("Comparison text detected, skipping model extraction")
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

        if model and model_score >= self.model_threshold:
            logger.info(f"Successfully extracted - Brand: {brand}, Model: {model}")
            return brand, model

        logger.warning(f"Could not extract model from text: '{text_without_brand}'")
        return brand, ""

    def process_notes(self, progress_callback=None):
        """Process notes and extract brand, model, and license plate information."""
        if self.df is None:
            logger.error("No data loaded. Please load an Excel file first.")
            return False

        try:
            # Check for required column with case-insensitive match
            item_notes_col = None
            for col in self.df.columns:
                if col.lower() == 'item notes':
                    item_notes_col = col
                    break

            if not item_notes_col:
                available_columns = ', '.join(self.df.columns)
                logger.error(f"Column 'Item Notes' not found. Available columns: {available_columns}")
                return False

            total_rows = len(self.df)
            logger.info(f"Processing {total_rows} rows...")

            # Initialize new columns if they don't exist
            if 'Extracted_Brand' not in self.df.columns:
                self.df['Extracted_Brand'] = ''
            if 'Extracted_Model' not in self.df.columns:
                self.df['Extracted_Model'] = ''
            if 'License_Plate' not in self.df.columns:
                self.df['License_Plate'] = ''

            # Process each row
            for index, row in self.df.iterrows():
                current_row = index + 1
                logger.info(f"Processing row {index}/{total_rows} ({(index/total_rows)*100:.1f}%)")

                if progress_callback:
                    progress_callback(current_row, total_rows)

                try:
                    # Get the notes text
                    notes = row.get(item_notes_col, '')
                    if pd.isna(notes) or not isinstance(notes, str):
                        logger.warning(f"Invalid notes in row {index}: {notes}")
                        continue

                    # First extract license plate from original text
                    plate = self.extract_license_plate(notes)
                    if plate:
                        logger.info(f"Extracted license plate: {plate}")
                        self.df.at[index, 'License_Plate'] = plate

                    # Then normalize text for brand and model extraction
                    logger.info(f"Processing text: {notes}")
                    normalized_text = self.normalize_text(notes)
                    logger.info(f"Normalized text: {normalized_text}")

                    # Extract brand and model
                    brand, model = self.extract_brand_model(normalized_text)

                    # Update the dataframe with extracted information
                    if brand:
                        self.df.at[index, 'Extracted_Brand'] = brand
                        logger.info(f"Extracted brand: {brand}")
                    if model:
                        self.df.at[index, 'Extracted_Model'] = model
                        logger.info(f"Extracted model: {model}")

                except Exception as e:
                    logger.error(f"Error processing row {index}: {str(e)}")
                    continue

            logger.info("Completed processing all rows")
            return True

        except Exception as e:
            logger.error(f"Error processing notes: {str(e)}")
            return False

    def save_processed_data(self, output_filepath):
        """Save processed data to Excel file with timestamp."""
        try:
            if not output_filepath:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_filepath = f"processed_car_wash_data_{timestamp}.xlsx"

            logger.info(f"Saving processed data to: {output_filepath}")

            if self.df is None:
                logger.error("No data available to save.")
                return False

            self.df.to_excel(output_filepath, index=False)
            logger.info(f"Successfully saved data to: {output_filepath}")
            return True

        except Exception as e:
            logger.error(f"Error saving processed data: {str(e)}")
            return False

def main():
    processor = CarWashDataProcessor()

    try:
        input_file = "sample_car_wash_data.xlsx"
        logger.info(f"Attempting to read file: {input_file}")
        if not processor.read_excel(input_file):
            logger.error("Failed to read input file. Exiting.")
            return
        if not processor.process_notes():
            logger.error("Failed to process notes. Exiting.")
            return
        output_filepath = "processed_car_wash_data.xlsx"
        if not processor.save_processed_data(output_filepath):
            logger.error("Failed to save processed data. Exiting.")
            return

    except Exception as e:
        logger.error(f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    main()