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

        # Get the brand mapping dictionary directly from vehicle_data
        noise_words = {'all new', 'new', 'the', 'type', 'series', 'all', 'car', 
                      'store', 'dealer', 'my', 'vs', 'better', 'than', 'on', 
                      'track', 'drag', 'race', '*', '!', '.', '-'}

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
        for alias, brand in mapping_dict.items():
            if alias not in noise_words:
                self.all_brand_variations.add(alias)
                self.brand_mapping[alias] = brand

    def read_excel(self, file_path):
        """Read Excel file with simplified error handling."""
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

        # Convert to uppercase and strip
        text = text.upper().strip()

        # First preserve license plate patterns
        plate_matches = []
        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate_matches.append(match.group(0))
                text = text.replace(match.group(0), ' PLATE_HOLDER ')

        # Handle dots in brand names (e.g., B.M.W -> BMW, T.O.Y.O.T.A -> TOYOTA)
        text = re.sub(r'([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])', r'\1\2\3\4\5\6', text)
        text = re.sub(r'([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])', r'\1\2\3\4\5', text)
        text = re.sub(r'([A-Z])[.\s-]*([A-Z])[.\s-]*([A-Z])', r'\1\2\3', text)

        # Replace brand-specific patterns
        text = re.sub(r'BEE[\s-]*EM', 'BMW', text)
        text = re.sub(r'M[\s-]*BENZ', 'MERCEDES', text)

        # Handle AMG patterns for Mercedes
        text = re.sub(r'(\d{3})[\s-]*(AMG|A\.M\.G)', r'\1 AMG', text)  # Normalize AMG format

        # Replace various separators with spaces but preserve model numbers and plates
        text = re.sub(r'(?<!\d)[-/\.,](?!\d)', ' ', text)  # Don't replace separators between numbers

        # Remove special characters but preserve alphanumeric, spaces, and model numbers
        text = re.sub(r'[^A-Z0-9\s-]', '', text)

        # Remove common noise words but preserve model names
        noise_words = ['ALL NEW', 'NEW', 'THE', 'TYPE', 'SERIES', 'ALL', 'STORE', 'DEALER', 
                      'CAR', 'VS', 'DRAG', 'RACE', 'BEATING', 'ON', 'TRACK', 'MY', 'IS', 
                      'BETTER', 'THAN']

        for word in noise_words:
            text = re.sub(r'\b' + word + r'\b', '', text)

        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)

        # Restore license plates
        if plate_matches:
            for plate in plate_matches:
                text = text.replace('PLATE_HOLDER', plate, 1)

        return text.strip() if text else None

    def extract_license_plate(self, text):
        """Extract license plate number from text using regex patterns."""
        if pd.isna(text) or not isinstance(text, str):
            return "No Input"

        text = self.normalize_text(text)
        if not text:
            return "No Input"

        logger.debug(f"Searching for license plate in: '{text}'")

        # First try to identify and remove any car brands from the text
        brand, _ = self.find_best_brand_match(text)
        if brand:
            # Remove the brand name and its variations from the text
            text = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            # Clean up any remaining whitespace
            text = re.sub(r'\s+', ' ', text).strip()

        # Try each pattern and keep track of all matches
        matches = []
        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate = match.group(1)
                # Clean up the plate number
                plate = re.sub(r'\s+', '', plate).strip()  # Remove all spaces
                # Remove leading/trailing hyphens
                plate = re.sub(r'^-|-$', '', plate)

                # Additional validation
                if re.match(r'^[BK][A-Z]{1,2}\d{4}$', plate):  # Standard format validation
                    matches.append(plate)
                    continue

                # Flexible format validation
                plate_parts = re.match(r'^([BK][A-Z]{1,2})(\d{1,4})([A-Z]{0,3})$', plate)
                if plate_parts:
                    prefix, numbers, suffix = plate_parts.groups()
                    # Ensure proper formatting
                    if len(numbers) == 4:  # We want exactly 4 digits
                        formatted_plate = f"{prefix}{numbers}{suffix}" if suffix else f"{prefix}{numbers}"
                        matches.append(formatted_plate)

        if matches:
            # If we found multiple matches, prefer the one that matches our standard format
            for plate in matches:
                if re.match(r'^[BK][A-Z]{1,2}\d{4}$', plate):
                    logger.debug(f"Found valid license plate: {plate}")
                    return plate.strip()

            # If no standard format found, return the first match
            plate = matches[0]
            logger.debug(f"Found valid license plate: {plate}")
            return plate.strip()

        logger.debug("No valid license plate found")
        return "No Input"

    def find_best_brand_match(self, text):
        """Find the best matching brand using fuzzy string matching."""
        if pd.isna(text) or not isinstance(text, str):
            return None, -1

        text = self.normalize_text(text)
        if not text:
            return None, -1

        # Special handling for AMG models
        if 'AMG' in text:
            if any(model in text for model in ['C200', 'C300', 'C250']):
                return 'mercedes', 100

        # Try exact matches first (case insensitive)
        text_lower = text.lower()
        for brand in sorted(self.all_brand_variations, key=len, reverse=True):
            if brand.lower() in text_lower:
                matched_brand = self.brand_mapping.get(brand, brand)
                logger.debug(f"Found exact brand match: {matched_brand}")
                return matched_brand, 100

        # Try fuzzy matching with each word in the text
        words = text_lower.split()
        for word in words:
            if len(word) >= 3:  # Only consider words of 3 or more characters
                best_match = process.extractOne(
                    word,
                    self.all_brand_variations,
                    scorer=fuzz.token_set_ratio,
                    score_cutoff=85
                )
                if best_match:
                    matched_brand = self.brand_mapping.get(best_match[0], best_match[0])
                    logger.debug(f"Found fuzzy brand match: {matched_brand} with score {best_match[1]}")
                    return matched_brand, best_match[1]

        # Try to find brand by model if no brand found
        brand, score = self.find_brand_by_model(text)
        if brand:
            logger.debug(f"Inferred brand {brand} from model name with score {score}")
            return brand, score

        return None, -1

    def find_brand_by_model(self, text):
        """Find brand by model name."""
        if not text:
            return None, -1

        text = text.lower().strip()

        # Special handling for alphanumeric models (e.g., C200, 320i)
        alpha_num_patterns = [
            (r'c[- ]?(\d{3})', 'mercedes'),  # C200, C-200, C 200
            (r'(\d{3})i?[- ]?(m|sport)?', 'bmw'),  # 320i, 320i M, 320 Sport
            (r'x[- ]?(\d)', 'bmw')  # X5, X-5, X 5
        ]

        for pattern, brand in alpha_num_patterns:
            if re.search(pattern, text):
                return brand, 100

        # Handle unique model indicators
        unique_model_indicators = {
            'xenia': 'daihatsu',
            'avanza': 'toyota',
            'innova': 'toyota',
            'jazz': 'honda',
            'civic': 'honda',
            'c200': 'mercedes',
            'c300': 'mercedes',
            'c250': 'mercedes',
            '320i': 'bmw',
            '330i': 'bmw',
            'x5': 'bmw',
            'amg': 'mercedes'  # Added AMG as Mercedes indicator
        }

        for model, brand in unique_model_indicators.items():
            if model in text:
                return brand, 100

        return None, -1

    def find_best_model_match(self, text, brand):
        """Find the best matching model using fuzzy string matching."""
        if not text or not brand:
            return None, -1

        models = get_brand_models(brand)
        if not models:
            return None, -1

        # Clean the input text more carefully to preserve model information
        text = text.lower().strip()

        # Special handling for alphanumeric models (e.g., C200, 320i)
        alphanumeric_match = re.search(r'([a-z])[-\s]*(\d{3})', text)
        if alphanumeric_match and brand.lower() in ['mercedes', 'bmw']:
            model_text = f"{alphanumeric_match.group(1)}{alphanumeric_match.group(2)}"
            for model in models:
                if model_text in model.lower():
                    return model, 100

        # Remove years but preserve model numbers
        text = re.sub(r'\b(19|20)\d{2}\b', '', text)

        # Remove noise words but preserve model-specific terms
        noise_words = ['new', 'all', 'type', 'model', 'store', 'dealer', 'car']
        for word in noise_words:
            text = re.sub(r'\b' + word + r'\b', '', text, flags=re.IGNORECASE)

        # Clean up but preserve hyphens and numbers
        text = re.sub(r'[^\w\s-]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()

        # Don't proceed if text is too short after cleaning
        if len(text) < 2:
            return None, -1

        # Special handling for series numbers
        text = re.sub(r'series(\d)', r'\1-series', text, flags=re.IGNORECASE)
        text = re.sub(r'(\d)series', r'\1-series', text, flags=re.IGNORECASE)

        # Special case for BMW series
        if brand.lower() == 'bmw' and re.search(r'\d', text):
            series_num = re.search(r'(\d)', text)
            if series_num:
                series = f"{series_num.group(1)}-series"
                if series in models:
                    return series, 100

        # Try exact matches first
        for model in models:
            if model.lower() in text:
                return model, 100

        # Use token set ratio for fuzzy matching
        best_match = process.extractOne(
            text,
            models,
            scorer=fuzz.token_set_ratio,
            score_cutoff=self.model_threshold
        )

        if best_match:
            return best_match[0], best_match[1]

        return None, -1

    def extract_brand_model(self, text):
        """Extract car brand and model from text using fuzzy matching."""
        if pd.isna(text) or not isinstance(text, str):
            return "No Input", "No Input"

        # Check if the text contains only numbers and basic punctuation
        if re.match(r'^[\d\s.,!@#$%^&*()-_+=]*$', text):
            return "No Input", "No Input"

        original_text = text.upper().strip()
        text = self.normalize_text(text)
        if not text:
            return "No Input", "No Input"

        # Try to find brand in the first part
        brand, brand_score = self.find_best_brand_match(text)

        # If no brand found, try to find it by model
        if not brand and ' VS ' not in text and ' THAN ' not in text:
            brand, brand_score = self.find_brand_by_model(text)

        if not brand:
            return "No Input", "No Input"

        # For brand comparison cases, don't try to extract model
        if ' VS ' in text or ' THAN ' in text:
            return brand, "No Input"

        # Remove the matched brand name for better model matching
        text_without_brand = text
        for variant in self.all_brand_variations:
            if variant.lower() in text.lower():
                text_without_brand = re.sub(
                    r'\b' + re.escape(variant) + r'\b',
                    '',
                    text_without_brand,
                    flags=re.IGNORECASE
                )

        # Then look for model
        model, model_score = self.find_best_model_match(text_without_brand, brand)
        if not model:
            model = "No Input"

        return brand, model

    def process_notes(self, progress_callback=None):
        """Process the Item Notes column to extract vehicle information."""
        if self.df is None:
            logger.error("No data loaded. Please read Excel file first.")
            return False

        try:
            if 'Item Notes' not in self.df.columns:
                logger.error("Column 'Item Notes' not found in the Excel file")
                logger.info(f"Available columns: {', '.join(self.df.columns)}")
                return False

            # Create new columns for extracted data
            self.df['Extracted_License_Plate'] = "No Input"  # Initialize with default value
            self.df['Extracted_Brand'] = "No Input"         # Initialize with default value
            self.df['Extracted_Model'] = "No Input"         # Initialize with default value

            total_rows = len(self.df)
            logger.info(f"Processing {total_rows} rows...")

            # Process each row
            for idx, row in self.df.iterrows():
                if idx % 10 == 0:  # Update progress more frequently (every 10 rows)
                    logger.info(f"Processing row {idx}/{total_rows} ({idx/total_rows*100:.1f}%)")
                    if progress_callback:
                        try:
                            progress_callback(idx, total_rows)
                            logger.info(f"Progress callback called: {idx}/{total_rows}")
                        except Exception as e:
                            logger.error(f"Error in progress callback: {str(e)}")

                notes = row.get('Item Notes', '')

                # Extract information
                if pd.isna(notes) or not isinstance(notes, str):
                    continue  # Keep default "No Input" values

                license_plate = self.extract_license_plate(notes)
                brand, model = self.extract_brand_model(notes)

                # Update DataFrame
                self.df.at[idx, 'Extracted_License_Plate'] = license_plate
                self.df.at[idx, 'Extracted_Brand'] = brand
                self.df.at[idx, 'Extracted_Model'] = model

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
            logger.error(f"Error processing notes: {str(e)}")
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