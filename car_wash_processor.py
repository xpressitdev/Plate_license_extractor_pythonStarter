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
    def __init__(self, brand_threshold=80, model_threshold=70):  # Lowered thresholds for better matching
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

        # Add brand aliases from normalize_brand_name mapping
        for alias, brand in {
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
        }.items():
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

        # Convert to uppercase and replace common separators
        text = text.upper().strip()

        # Replace various separators with spaces
        text = re.sub(r'[-/\.,]', ' ', text)

        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)

        # Remove common noise words
        text = re.sub(r'\b(ALL NEW|NEW|THE|TYPE|SERIES|ALL)\b', '', text, flags=re.IGNORECASE)

        # Clean up any remaining whitespace
        text = text.strip()

        return text if text else None

    def extract_license_plate(self, text):
        """Extract license plate number from text using regex patterns."""
        text = self.normalize_text(text)
        if not text:
            return None

        logger.debug(f"Searching for license plate in: '{text}'")

        # First try to identify and remove any car brands from the text
        brand, _ = self.find_best_brand_match(text)
        if brand:
            # Remove the brand name and its variations from the text
            text = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
            # Clean up any remaining whitespace
            text = re.sub(r'\s+', ' ', text).strip()

        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate = match.group(1)
                # Clean up the plate number
                plate = re.sub(r'\s+', ' ', plate).strip()
                plate = re.sub(r'^-|-$', '', plate)

                # Additional validation to ensure we don't capture brand names
                plate_parts = plate.split()
                if any(part.lower() in self.all_brand_variations for part in plate_parts):
                    continue

                # Verify it starts with B or K
                if re.match(r'^[BK]', plate):
                    logger.debug(f"Found valid license plate: {plate}")
                    return plate

        logger.debug("No valid license plate found")
        return None

    def find_best_brand_match(self, text):
        """Find the best matching brand using fuzzy string matching."""
        if pd.isna(text) or not isinstance(text, str):
            return None, -1

        # Clean the text by removing the license plate part
        for pattern in LICENSE_PLATE_PATTERNS:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        text = text.strip()
        if not text:
            return None, -1

        logger.debug(f"Processing text for brand matching: '{text}'")

        # Try exact matches first (case insensitive)
        text_lower = text.lower()
        for brand in self.all_brand_variations:
            if brand.lower() == text_lower:
                matched_brand = self.brand_mapping.get(brand, brand)
                logger.debug(f"Found exact brand match: {matched_brand}")
                return matched_brand, 100

        # Try fuzzy matching with token set ratio
        best_match = process.extractOne(
            text_lower,
            self.all_brand_variations,
            scorer=fuzz.token_set_ratio
        )
        logger.debug(f"Token set ratio match result: {best_match}")

        if best_match and best_match[1] >= self.brand_threshold:
            matched_brand = self.brand_mapping.get(best_match[0], best_match[0])
            logger.debug(f"Found fuzzy brand match: {matched_brand} with score {best_match[1]}")
            return matched_brand, best_match[1]

        # Try partial ratio for heavily misspelled brands
        partial_match = process.extractOne(
            text_lower,
            self.all_brand_variations,
            scorer=fuzz.partial_ratio
        )
        logger.debug(f"Partial ratio match result: {partial_match}")

        if partial_match and partial_match[1] >= 75:
            matched_brand = self.brand_mapping.get(partial_match[0], partial_match[0])
            logger.debug(f"Found partial brand match: {matched_brand} with score {partial_match[1]}")
            return matched_brand, partial_match[1]

        logger.debug(f"No brand match found for text: {text}")
        return None, -1

    def find_best_model_match(self, text, brand):
        """Find the best matching model using fuzzy string matching."""
        if not text or not brand:
            return None, -1

        models = get_brand_models(brand)
        if not models:
            return None, -1

        logger.debug(f"Processing text for model matching: '{text}' (Brand: {brand})")

        # Clean the input text
        text = re.sub(r'\b(19|20)\d{2}\b', '', text)  # Remove years
        text = re.sub(r'\b(new|all|series|type|model)\b', '', text.lower(), flags=re.IGNORECASE)  # Remove common words
        text = re.sub(r'[^\w\s-]', ' ', text)  # Remove special characters but keep hyphens
        text = re.sub(r'\s+', ' ', text).strip()

        logger.debug(f"Cleaned text for model matching: '{text}'")

        # Special handling for series numbers and common variants
        text = re.sub(r'series(\d)', r'\1-series', text, flags=re.IGNORECASE)
        text = re.sub(r'(\d)series', r'\1-series', text, flags=re.IGNORECASE)
        text = re.sub(r'hr-?v', 'hr-v', text, flags=re.IGNORECASE)  # Normalize HR-V variants
        text = re.sub(r'cr-?v', 'cr-v', text, flags=re.IGNORECASE)  # Normalize CR-V variants
        text = re.sub(r'br-?v', 'br-v', text, flags=re.IGNORECASE)  # Normalize BR-V variants

        logger.debug(f"Normalized text for model matching: '{text}'")

        # Special case for BMW series
        if brand.lower() == 'bmw' and re.search(r'\d', text):
            series_num = re.search(r'(\d)', text)
            if series_num:
                series = f"{series_num.group(1)}-series"
                if series in models:
                    logger.debug(f"Found exact BMW series match: {series}")
                    return series, 100

        # Find best match using multiple matching methods
        token_set_match = process.extractOne(
            text.lower(),
            models,
            scorer=fuzz.token_set_ratio
        )
        logger.debug(f"Token set ratio model match result: {token_set_match}")

        token_sort_match = process.extractOne(
            text.lower(),
            models,
            scorer=fuzz.token_sort_ratio
        )
        logger.debug(f"Token sort ratio model match result: {token_sort_match}")

        partial_ratio_match = process.extractOne(
            text.lower(),
            models,
            scorer=fuzz.partial_ratio
        )
        logger.debug(f"Partial ratio model match result: {partial_ratio_match}")

        # Use the best match among all methods
        matches = [m for m in [token_set_match, token_sort_match, partial_ratio_match] if m]
        if matches:
            best_match = max(matches, key=lambda x: x[1])
            if best_match[1] >= self.model_threshold:
                logger.debug(f"Found model match: {best_match[0]} with score {best_match[1]}")
                return best_match[0], best_match[1]

        logger.debug(f"No model match found for text: {text}")
        return None, -1

    def extract_brand_model(self, text):
        """Extract car brand and model from text using fuzzy matching."""
        if pd.isna(text) or not isinstance(text, str):
            return None, None

        text = self.normalize_text(text)
        if not text:
            return None, None

        # First try to find brand
        brand, brand_score = self.find_best_brand_match(text)
        if not brand:
            # Try splitting by whitespace and check each part
            parts = text.split()
            for part in parts:
                brand, brand_score = self.find_best_brand_match(part)
                if brand:
                    break

        if not brand:
            return None, None

        # Remove the matched brand name from text for better model matching
        text_without_brand = re.sub(r'\b' + re.escape(brand) + r'\b', '', text, flags=re.IGNORECASE)
        text_without_brand = re.sub(r'\s+', ' ', text_without_brand).strip()

        # Then look for model
        model, model_score = self.find_best_model_match(text_without_brand, brand)

        logger.debug(f"Extraction results - Brand: {brand} ({brand_score}), Model: {model} ({model_score})")
        return brand, model

    def process_notes(self):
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
            self.df['Extracted_License_Plate'] = None
            self.df['Extracted_Brand'] = None
            self.df['Extracted_Model'] = None

            total_rows = len(self.df)
            logger.info(f"Processing {total_rows} rows...")

            # Process each row
            for idx, row in self.df.iterrows():
                if idx % 1000 == 0:
                    logger.info(f"Processing row {idx}/{total_rows} ({idx/total_rows*100:.1f}%)")

                notes = row.get('Item Notes', '')

                # Extract information
                license_plate = self.extract_license_plate(notes)
                brand, model = self.extract_brand_model(notes)

                # Update DataFrame
                self.df.at[idx, 'Extracted_License_Plate'] = license_plate
                self.df.at[idx, 'Extracted_Brand'] = brand
                self.df.at[idx, 'Extracted_Model'] = model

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
        input_file = "attached_assets/Master Data Cuci Xpress Sales (4).xlsx"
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