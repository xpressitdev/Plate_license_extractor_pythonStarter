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
        text = re.sub(r'[-/\.]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text if text else None

    def extract_license_plate(self, text):
        """Extract license plate number from text using regex patterns."""
        text = self.normalize_text(text)
        if not text:
            return None

        for pattern in LICENSE_PLATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                plate = match.group(1)
                plate = re.sub(r'\s+', ' ', plate).strip()
                plate = re.sub(r'^-|-$', '', plate)
                if re.match(r'^[BK]', plate):
                    return plate
        return None

    def find_best_brand_match(self, text):
        """Find the best matching brand using fuzzy string matching."""
        if not text:
            return None, -1

        # Find best match using fuzzy string matching
        best_match = process.extractOne(
            text.lower(),
            self.all_brand_variations,
            scorer=fuzz.token_sort_ratio
        )

        if best_match and best_match[1] >= self.brand_threshold:
            matched_brand = self.brand_mapping.get(best_match[0], best_match[0])
            logger.debug(f"Found brand match: {matched_brand} with score {best_match[1]}")
            return matched_brand, best_match[1]
        return None, -1

    def find_best_model_match(self, text, brand):
        """Find the best matching model using fuzzy string matching."""
        if not text or not brand:
            return None, -1

        models = get_brand_models(brand)
        if not models:
            return None, -1

        # Clean the input text
        text = re.sub(r'\b(19|20)\d{2}\b', '', text)  # Remove years
        text = re.sub(r'\s+', ' ', text).strip()

        # Find best match
        best_match = process.extractOne(
            text.lower(),
            models,
            scorer=fuzz.token_sort_ratio
        )

        if best_match and best_match[1] >= self.model_threshold:
            logger.debug(f"Found model match: {best_match[0]} with score {best_match[1]}")
            return best_match[0], best_match[1]
        return None, -1

    def extract_brand_model(self, text):
        """Extract car brand and model from text using fuzzy matching."""
        if pd.isna(text) or not isinstance(text, str):
            return None, None

        # Remove license plate patterns first
        for pattern in LICENSE_PLATE_PATTERNS:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        text = text.strip()
        if not text:
            return None, None

        # First try to find brand
        brand, brand_score = self.find_best_brand_match(text)
        if not brand:
            return None, None

        # Then look for model
        model, model_score = self.find_best_model_match(text, brand)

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