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

        # Priority 1: Check for BMW special pattern
        if re.search(r'\b(?:b[. -]*m[. -]*w|bee[- ]*em)\b', text):
            logger.info("Found BMW through special pattern")
            return "bmw", 100

        # Priority 2: Direct brand name matches with word boundaries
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

        # Priority 3: Check for partial matches with word boundaries
        for brand in sorted(self.all_brand_variations, key=len, reverse=True):
            brand_pattern = r'\b' + re.escape(brand.lower()) + r'\b'
            if re.search(brand_pattern, text):
                matched_brand = self.brand_mapping.get(brand, brand)
                logger.info(f"Found partial brand match: {matched_brand}")
                return matched_brand, 100

        # Priority 4: Fuzzy matching as last resort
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

        # Special handling for alphanumeric models (e.g., C200, 320i)
        alpha_num_patterns = [
            (r'(?<![a-z0-9])c[- ]?(\d{3})(?![0-9])', 'mercedes'),  # C200, C-200, C 200
            (r'(?<![a-z0-9])(\d{3})i?[- ]?(m|sport)(?![0-9])', 'bmw'),  # 320i, 320i M, 320 Sport
            (r'(?<![a-z0-9])x[- ]?(\d)(?![0-9])', 'bmw')  # X5, X-5, X 5
        ]

        for pattern, brand in alpha_num_patterns:
            if re.search(pattern, text):
                return brand, 100

        # Handle unique model indicators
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
            'myvi': 'perodua',
            'axia': 'perodua',
            'c200': 'mercedes',
            'c300': 'mercedes',
            'c250': 'mercedes',
            '320i': 'bmw',
            '330i': 'bmw',
            'x5': 'bmw',
            'defender': 'land rover',
            'amg': 'mercedes'
        }

        # Check each word in the text for model indicators after removing noise
        words = text.split()
        clean_words = []
        for word in words:
            # Remove common suffixes and prefixes
            word = re.sub(r'^(the|new|all|type|series|model)\s*', '', word)
            word = re.sub(r'\s*(car|type|model)$', '', word)
            if word:
                clean_words.append(word)

        for word in clean_words:
            if word in unique_model_indicators:
                return unique_model_indicators[word], 100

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
                # Handle Fortuner variants with numeric engines and packages
                (r'fortuner[\s-]*(?:vrz|grx|trd)?'  # Base model with main variants
                 r'(?:[\s-]*(?:2\.[4|8]|4x[24]|sportivo|diesel|g|v|trd[\s-]*sportivo))*',  # Extended variants
                 lambda m: 'fortuner vrz' if re.search(r'vrz', m.group(), re.IGNORECASE) else 'fortuner'),

                # Handle Innova variants including Kijang prefix
                (r'(?:kijang[\s-]*)?innova[\s-]*(?:reborn|venturer)?'  # Base model with main variants
                 r'(?:[\s-]*(?:v|g|q|venturer|diesel|bensin|2\.[0|4]|trd))*',  # Engine and trim variants
                 lambda m: 'innova reborn' if 'reborn' in m.group().lower() else 'innova'),

                # Handle Avanza variants with Great/New prefixes
                (r'(?:(?:great|all)[\s-]*)?(?:new[\s-]*)?avanza[\s-]*(?:veloz)?'  # Base with prefixes
                 r'(?:[\s-]*(?:g|e|veloz|1\.[3|5]|at|mt|cvt|tss))*',  # Transmission and engine variants
                 lambda m: 'avanza veloz' if 'veloz' in m.group().lower() else 'avanza'),

                # Handle Land Cruiser variants including Prado
                (r'land[\s-]*cruiser[\s-]*(?:prado|vx|300)?'  # Base with main variants
                 r'(?:[\s-]*(?:vx|gx|zx|prado|v6|v8))*',  # Additional trim and engine variants
                 lambda m: 'land cruiser prado' if 'prado' in m.group().lower() else 'land cruiser'),

                # Handle Alphard/Vellfire variants with engine sizes
                (r'(?:alphard|vellfire)[\s-]*(?:zg|hybrid)?'  # Base with main variants
                 r'(?:[\s-]*(?:hybrid|royal|executive|2\.[5|4]|3\.5))*',  # Engine and trim variants
                 lambda m: m.group().split()[0].lower()),  # Return first word (alphard/vellfire)

                # Handle Yaris variants including TRD
                (r'yaris[\s-]*(?:trd|s|g|e)?'  # Base with main variants
                 r'(?:[\s-]*(?:s|g|e|trd[\s-]*sportivo|heykers|1\.[5]|cvt))*',  # Extended variants
                 lambda m: 'yaris'),

                # Handle Camry variants with engine sizes
                (r'camry[\s-]*(?:hybrid|v|g)?'  # Base with main variants
                 r'(?:[\s-]*(?:hybrid|2\.5|3\.5|v6|luxury|g|v|premium))*',  # Engine and trim variants
                 lambda m: 'camry'),

                # Handle Corolla variants including Altis
                (r'corolla[\s-]*(?:altis|cross|hybrid)?'  # Base with main variants
                 r'(?:[\s-]*(?:hybrid|g|v|1\.[8|6]|2\.0|cvt))*',  # Engine and transmission variants
                 lambda m: 'corolla' if 'altis' not in m.group().lower() else 'altis')
            ]

            # Try each Toyota pattern
            for pattern, formatter in toyota_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'mercedes':
            # Mercedes-AMG model extraction with comprehensive patterns
            amg_patterns = [
                # AMG-specific models with flexible spacing and variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?([cesgls])[\s-]*(\d{2,3})(?:[\s-]*[s])?'  # Base pattern
                 r'(?:[\s-]*(?:amg|4matic[\s-]*[\+]?|coupe|e[\s-]*performance|avantgarde))*'  # Optional suffixes
                 r'(?:[\s-]*(?:amg[\s-]*line|line))?',  # Optional Line designation
                 lambda m: f"{m.group(1).lower()}{m.group(2)}"),

                # CLS-specific models with variants
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?cls[\s-]*(\d{2,3})(?:[\s-]*[s])?'  # Base CLS pattern
                 r'(?:[\s-]*(?:4matic[\s-]*[\+]?|amg|e[\s-]*performance))*'  # Optional suffixes
                 r'(?:[\s-]*(?:amg[\s-]*line|line))?',  # Optional Line designation
                 lambda m: f"cls{m.group(1)}"),

                # GT models with variants (including S variants)
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?gt[\s-]*(\d{2,3})(?:[\s-]*[s])?'  # Base GT pattern
                 r'(?:[\s-]*(?:4matic[\s-]*[\+]?|e[\s-]*performance))*',  # Optional suffixes
                 lambda m: f"gt{m.group(1)}"),

                # Special case for AMG 43/53/63/65 models
                (r'(?:mercedes[\s-]*)?(?:amg[\s-]*)?([cesgls])[\s-]*(?:43|53|63|65)'  # AMG specific numbers
                 r'(?:[\s-]*(?:s|4matic[\s-]*[\+]?|amg|coupe|e[\s-]*performance))*',  # Optional variants
                 lambda m: f"{m.group(1).lower()}{'43' if '43' in m.group(0) else '53' if '53' in m.group(0) else '63' if '63' in m.group(0) else '65'}")
            ]

            # Try each Mercedes pattern in order
            for pattern, formatter in amg_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match)
                    if model_text in models:
                        return model_text.lower(), 100

            # Try direct model number matching as fallback
            direct_model_match = re.search(r'([cesgls])[- ]?(\d{2,3})(?:[ei])?(?:[\s-]*amg)?', text, re.IGNORECASE)
            if direct_model_match:
                model_text = f"{direct_model_match.group(1).lower()}{direct_model_match.group(2)}"
                if model_text in models:
                    return model_text.lower(), 100

        elif brand.lower() == 'bmw':
            # BMW model extraction with strict priority ordering
            bmw_patterns = [
                # M Performance models with strict matching
                (r'\bm[\s-]*(\d{3})i\b'  # M Performance pattern (e.g., M340i)
                 r'(?:[\s-]*(?:x?drive|m[\s-]*sport|competition))*',  # Optional suffixes
                 lambda m: f"{m.group(1)}i"),

                # Pure M models with variants
                (r'\bm(\d)\b'  # M model pattern (e.g., M3, M4)
                 r'(?:[\s-]*(?:competition|cs|x?drive))*',  # Optional suffixes
                 lambda m: f"m{m.group(1)}"),

                # Series models with Gran Coupe and variants
                (r'\b(\d)[\s-]*series'  # Series pattern (e.g., 3-series)
                 r'(?:[\s-]*(?:gran[\s-]*coupe|coupe))?'  # Optional body style
                 r'(?:[\s-]*(?:x?drive|competition|m[\s-]*sport))*',  # Optional suffixes
                 lambda m: f"{m.group(1)}-series"),

                # Standard i models (prevent false matches with M Performance)
                (r'\b(?<!m[\s-]*)(\d{3})i\b'  # Standard i pattern with negative lookbehind for 'M'
                 r'(?:[\s-]*(?:x?drive|m[\s-]*sport|competition))*',  # Optional suffixes
                 lambda m: f"{m.group(1)}i"),

                # X models with clear distinction from xDrive
                (r'\bx(\d)\b'  # X model pattern (e.g., X3, X5)
                 r'(?:[\s-]*(?:m[\s-]*(?:sport|performance)|competition))*'  # Optional suffixes
                 r'(?:[\s-]*x?drive)?',  # Optional xDrive
                 lambda m: f"x{m.group(1)}")
            ]

            # Apply patterns in strict priority order
            for pattern, formatter in bmw_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    model_text = formatter(match).lower()
                    if model_text in [m.lower() for m in models]:
                        return model_text, 100

        elif brand.lower() == 'haval':
            # Haval H-series with variants
            h_series_pattern = re.compile(
                r'h(\d)(?:\s+(?:gt|lux|ultra|premium|hybrid))?(?:\s+(?:ultra|lux))?',
                re.IGNORECASE
            )
            match = h_series_pattern.search(text)
            if match:
                for model in sorted(models, key=len, reverse=True):
                    model_lower = model.lower()
                    if model_lower.startswith(f"h{match.group(1)}") and model_lower in text:
                        return model_lower, 100

            # Jolion variants with BH3 pattern support
            jolion_pattern = re.compile(
                r'(?:(?:bh[\s-]*3[\s-]*)?jolion|jolion(?:\s+bh[\s-]*3)?)'
                r'(?:\s+(?:ultra|lux|s|premium))?',
                re.IGNORECASE
            )
            match = jolion_pattern.search(text)
            if match:
                for model in sorted(models, key=len, reverse=True):
                    model_lower = model.lower()
                    if 'jolion' in model_lower and model_lower in text:
                        return model_lower, 100
                if 'jolion' in [m.lower() for m in models]:
                    return 'jolion', 100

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
            if variant.lower() in text_without_brand.lower():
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
        """Save processed data to anew Excel file."""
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